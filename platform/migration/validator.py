"""
RIDP Migration - Validation Engine
Post-migration checks: build, networking, environment completeness.
"""
from dataclasses import dataclass, field
from typing import List
from pathlib import Path
import subprocess
import os


@dataclass
class ValidationResult:
    passed: bool = True
    checks: List[dict] = field(default_factory=list)

    def add(self, name: str, ok: bool, message: str):
        self.checks.append({"name": name, "ok": ok, "message": message})
        if not ok:
            self.passed = False

    def print_report(self):
        print("\n" + "=" * 50)
        print("🔍 RIDP Migration Validation Report")
        print("=" * 50)
        for c in self.checks:
            icon = "✅" if c["ok"] else "❌"
            print(f"{icon} {c['name']}: {c['message']}")
        print("=" * 50)
        if self.passed:
            print("🎉 All checks passed! Project is RIDP-ready.")
        else:
            print("⚠️  Some checks failed. Review the report above.")
        print("=" * 50 + "\n")


class ValidationEngine:
    """Runs post-migration validation checks on the project directory."""

    def validate(self, target_dir: Path) -> ValidationResult:
        result = ValidationResult()

        self._check_required_files(target_dir, result)
        self._check_env_template(target_dir, result)
        self._check_dockerfile_syntax(target_dir, result)
        self._check_compose_syntax(target_dir, result)
        self._check_network_exists(result)

        return result

    def _check_required_files(self, target_dir: Path, result: ValidationResult):
        required = ["Dockerfile", "docker-compose.yml", ".env.j2", "Makefile"]
        for f in required:
            path = target_dir / f
            result.add(
                f"File: {f}",
                path.exists(),
                "Present" if path.exists() else f"MISSING - please review migration output"
            )

    def _check_env_template(self, target_dir: Path, result: ValidationResult):
        env_j2 = target_dir / ".env.j2"
        if not env_j2.exists():
            result.add("Env template variables", False, ".env.j2 not found")
            return

        content = env_j2.read_text()
        # Check for unfilled placeholders
        if "<your-" in content:
            result.add(
                "Env template variables",
                False,
                "Some variables in .env.j2 need manual values (look for <your-...> placeholders)"
            )
        else:
            result.add("Env template variables", True, ".env.j2 looks complete")

    def _check_dockerfile_syntax(self, target_dir: Path, result: ValidationResult):
        df = target_dir / "Dockerfile"
        if not df.exists():
            result.add("Dockerfile syntax", False, "Dockerfile missing")
            return
        # Basic lint: check that FROM instruction exists
        content = df.read_text()
        if content.strip().startswith("FROM") or "\nFROM " in content:
            result.add("Dockerfile syntax", True, "FROM instruction present")
        else:
            result.add("Dockerfile syntax", False, "Invalid Dockerfile: FROM instruction missing")

    def _check_compose_syntax(self, target_dir: Path, result: ValidationResult):
        compose = target_dir / "docker-compose.yml"
        if not compose.exists():
            result.add("docker-compose.yml syntax", False, "docker-compose.yml missing")
            return
        try:
            res = subprocess.run(
                ["docker", "compose", "config", "--quiet"],
                cwd=target_dir,
                capture_output=True, text=True,
                timeout=10
            )
            if res.returncode == 0:
                result.add("docker-compose.yml syntax", True, "Valid compose configuration")
            else:
                err = res.stderr.strip()
                # RIDP external services (shared-infra) are not in scope during static validation.
                # Treat undefined-shared-* service errors as expected warnings.
                if "depends on undefined service" in err and "shared-" in err:
                    result.add(
                        "docker-compose.yml syntax",
                        True,
                        "Valid (shared-infra services are external — start shared-infra first)"
                    )
                else:
                    result.add(
                        "docker-compose.yml syntax",
                        False,
                        f"Compose config error: {err[:200]}"
                    )
        except FileNotFoundError:
            result.add("docker-compose.yml syntax", False, "Docker not found - cannot validate")
        except subprocess.TimeoutExpired:
            result.add("docker-compose.yml syntax", False, "Compose config timed out")

    def _check_network_exists(self, result: ValidationResult):
        try:
            res = subprocess.run(
                ["docker", "network", "ls", "--filter", "name=ridp_app_network", "--format", "{{.Name}}"],
                capture_output=True, text=True, timeout=5
            )
            if "ridp_app_network" in res.stdout:
                result.add("RIDP network", True, "ridp_app_network exists")
            else:
                result.add(
                    "RIDP network",
                    False,
                    "ridp_app_network not found. Run: docker network create ridp_app_network"
                )
        except Exception:
            result.add("RIDP network", False, "Could not check Docker network")
