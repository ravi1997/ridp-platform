"""
RIDP Migration - Main Orchestrator
Coordinates the full migration pipeline:
  scan → detect → analyze → extract → map → generate → validate → report
"""
from pathlib import Path
from typing import Optional
import shutil
import json
from datetime import datetime

from .scanner import ProjectScanner
from .stack import StackDetector
from .dependencies import DependencyAnalyzer
from .config import ConfigExtractor
from .mapper import InfrastructureMapper
from .generator import TemplateGenerator
from .validator import ValidationEngine


class MigrationManager:
    """
    Entry point for the RIDP migration system.
    Call MigrationManager().migrate(source_path, app_name, port) to run a migration.
    """

    def __init__(self, interactive: bool = True, skip_deploy: bool = False, overwrite: bool = False):
        self.interactive = interactive
        self.skip_deploy = skip_deploy
        self.overwrite = overwrite

        self.scanner   = ProjectScanner()
        self.detector  = StackDetector()
        self.analyzer  = DependencyAnalyzer()
        self.extractor = ConfigExtractor()
        self.mapper    = InfrastructureMapper()
        self.validator = ValidationEngine()

    def migrate(self, source_path: Path, app_name: str, port: int, target_base: Path) -> bool:
        """
        Full migration pipeline.
        Returns True on success, False on failure.
        """
        self._print_header(app_name)

        # ── 1. Validate source ─────────────────────────────────────────────
        if not source_path.exists():
            print(f"❌ Source path does not exist: {source_path}")
            return False

        target_dir = target_base / app_name
        if target_dir.exists() and not self.overwrite:
            print(f"❌ Target directory already exists: {target_dir}")
            print("   Use --overwrite to allow re-migration.")
            return False

        # ── 2. Scan ─────────────────────────────────────────────────────────
        print(f"🔎 Scanning project at {source_path}...")
        scan = self.scanner.scan(source_path)
        print(f"   Found {len(scan.files)} files.")

        # ── 3. Detect stack ─────────────────────────────────────────────────
        print("🧠 Detecting stack...")
        stack = self.detector.detect(scan)
        print(f"   Language:   {stack.language}")
        print(f"   Framework:  {stack.framework}")
        print(f"   Type:       {stack.service_type}")
        print(f"   Base image: {stack.base_image}")

        for note in stack.notes:
            print(f"   {note}")

        # ── 4. Analyze dependencies ─────────────────────────────────────────
        print("📦 Analyzing dependencies...")
        deps = self.analyzer.analyze(scan)
        detected = [
            k.replace("uses_", "")
            for k, v in vars(deps).items() if v is True
        ]
        print(f"   Services detected: {', '.join(detected) if detected else 'none'}")

        # ── 5. Extract config ───────────────────────────────────────────────
        print("🔧 Extracting configuration...")
        config = self.extractor.extract(scan)
        print(f"   Env vars found: {len(config.raw_env_vars)}")
        print(f"   Code references: {len(config.referenced_env_vars)}")

        # ── 6. Map infrastructure ───────────────────────────────────────────
        print("🗺️  Mapping to RIDP infrastructure...")
        mapping = self.mapper.map(deps, stack)
        for sm in mapping.service_mappings:
            print(f"   → {sm.ridp_container}")
        for w in mapping.warnings:
            print(f"   {w}")

        # ── 7. Copy source to apps/ ─────────────────────────────────────────
        print(f"\n📁 Copying project to apps/{app_name}...")
        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.copytree(source_path, target_dir)

        # ── 8. Generate RIDP files ──────────────────────────────────────────
        print("⚙️  Generating RIDP platform files...")
        gen = TemplateGenerator(app_name, port, target_dir)

        generated = []

        df = gen.generate_dockerfile(stack, overwrite=self.overwrite)
        if df:
            print(f"   ✅ Dockerfile")
            generated.append("Dockerfile")
        else:
            print(f"   ℹ️  Dockerfile already exists — skipped")

        dc = gen.generate_docker_compose(stack, deps, mapping, overwrite=self.overwrite)
        if dc:
            print(f"   ✅ docker-compose.yml")
            generated.append("docker-compose.yml")
        else:
            print(f"   ℹ️  docker-compose.yml already exists — skipped")

        mf = gen.generate_makefile(overwrite=self.overwrite)
        if mf:
            print(f"   ✅ Makefile")
            generated.append("Makefile")
        else:
            print(f"   ℹ️  Makefile already exists — skipped")

        bs = gen.generate_bootstrap_script(deps, overwrite=self.overwrite)
        if bs:
            print(f"   ✅ scripts/bootstrap_resources.py")
            generated.append("scripts/bootstrap_resources.py")

        di = gen.generate_dockerignore(stack)
        print(f"   ✅ .dockerignore")
        generated.append(".dockerignore")

        # Write env template
        env_template = self.extractor.generate_env_template(config, app_name, port)
        env_j2_path = target_dir / ".env.j2"
        env_j2_path.write_text(env_template)
        print(f"   ✅ .env.j2")
        generated.append(".env.j2")

        # ── 9. Write migration report ───────────────────────────────────────
        report_path = self._write_report(
            target_dir, app_name, source_path, stack, deps, mapping, config, generated
        )
        print(f"   ✅ MIGRATION_REPORT.md")

        # ── 10. Validate ────────────────────────────────────────────────────
        print("\n🔍 Running validation...")
        validation = self.validator.validate(target_dir)
        validation.print_report()

        # ── 11. Summary ─────────────────────────────────────────────────────
        self._print_success(app_name, port, stack, mapping, validation.passed)
        return validation.passed

    # ─────────────────────────────── Report ────────────────────────────────

    def _write_report(self, target_dir, app_name, source, stack, deps, mapping, config, generated) -> Path:
        detected_services = [k.replace("uses_", "") for k, v in vars(deps).items() if v is True]
        ridp_services = [sm.ridp_container for sm in mapping.service_mappings]
        warnings = [w for w in mapping.warnings]

        lines = [
            f"# RIDP Migration Report",
            f"",
            f"**App:** `{app_name}`  ",
            f"**Source:** `{source}`  ",
            f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"## Stack",
            f"| Field | Value |",
            f"|-------|-------|",
            f"| Language | {stack.language} |",
            f"| Framework | {stack.framework} |",
            f"| Service Type | {stack.service_type} |",
            f"| Base Image | `{stack.base_image}` |",
            f"| Runtime | {stack.runtime_version or 'N/A'} |",
            f"",
            f"## Detected Services",
            ", ".join(detected_services) if detected_services else "_None_",
            f"",
            f"## RIDP Infra Mapped",
        ]
        lines += [f"- `{s}`" for s in ridp_services] if ridp_services else ["- _None_"]
        lines += [
            f"",
        ]

        if warnings:
            lines += ["## ⚠️ Warnings", *warnings, ""]

        if mapping.extra_services:
            lines += [
                "## Extra Services Generated",
                *[f"- `{s['name']}` ({s['image']})" for s in mapping.extra_services],
                ""
            ]

        env_count = len(config.raw_env_vars)
        lines += [
            f"## Environment Variables",
            f"- {env_count} variables extracted from `.env` files",
            f"- {len(config.referenced_env_vars)} additional variables referenced in source code",
            f"",
            f"## Generated Files",
            *[f"- `{f}`" for f in generated],
            "",
            f"## Next Steps",
            f"```bash",
            f"cd apps/{app_name}",
            f"# 1. Render .env from template (fill in any <your-...> placeholders first)",
            f"python3 ../../platform/cli.py scaffold --framework {stack.framework} --name {app_name} --port TODO  # or manually cp .env.j2 .env",
            f"# 2. Bootstrap infrastructure (DB, S3)",
            f"make bootstrap",
            f"# 3. Start the app",
            f"make up",
            f"make logs",
            f"```",
            "",
            "_Generated by RIDP Migration System_",
        ]

        report_path = target_dir / "MIGRATION_REPORT.md"
        report_path.write_text("\n".join(lines))
        return report_path

    # ─────────────────────────────── Print helpers ─────────────────────────

    @staticmethod
    def _print_header(app_name: str):
        print("\n" + "=" * 54)
        print("  🚀 RIDP Migration Engine")
        print(f"  Migrating project as: {app_name}")
        print("=" * 54)

    @staticmethod
    def _print_success(app_name, port, stack, mapping, passed):
        status = "✅ COMPLETE" if passed else "⚠️  COMPLETE WITH WARNINGS"
        print(f"\n{'=' * 54}")
        print(f"  {status}")
        print(f"  App '{app_name}' is now in apps/{app_name}/")
        print(f"{'=' * 54}")
        print(f"  Next steps:")
        print(f"    cd apps/{app_name}")
        print(f"    make bootstrap   # provision DB/S3")
        print(f"    make up          # start containers")
        print(f"    make logs        # follow logs")
        print(f"{'=' * 54}\n")
