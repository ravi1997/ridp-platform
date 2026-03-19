"""
RIDP Migration - Project Scanner
Analyzes a project directory: structure, file types, build scripts, config files.
"""
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional
import json
import re


@dataclass
class ProjectScan:
    root: Path
    files: List[Path] = field(default_factory=list)
    # Detected indicator files
    has_requirements_txt: bool = False
    has_pyproject_toml: bool = False
    has_pipfile: bool = False
    has_package_json: bool = False
    has_yarn_lock: bool = False
    has_pubspec_yaml: bool = False
    has_pom_xml: bool = False
    has_build_gradle: bool = False
    has_cargo_toml: bool = False
    has_go_mod: bool = False
    has_dockerfile: bool = False
    has_docker_compose: bool = False
    has_makefile: bool = False
    has_env_file: bool = False
    has_env_example: bool = False
    has_procfile: bool = False
    # Key file paths
    env_files: List[Path] = field(default_factory=list)
    config_files: List[Path] = field(default_factory=list)
    entrypoint_candidates: List[Path] = field(default_factory=list)
    # Raw package.json contents (if any)
    package_json: Optional[dict] = None
    pyproject_toml_content: Optional[str] = None
    requirements_txt_content: Optional[str] = None
    cargo_toml_content: Optional[str] = None


class ProjectScanner:
    """Recursively scans a project directory and produces a ProjectScan."""

    # Directories to skip
    SKIP_DIRS = {
        ".git", ".svn", ".hg", "node_modules", "__pycache__",
        ".venv", "venv", "env", ".env", "dist", "build",
        "target", ".gradle", ".mvn", "vendor", ".cargo"
    }

    # Files we specifically look for
    INDICATOR_FILES = {
        "requirements.txt",
        "pyproject.toml",
        "Pipfile",
        "package.json",
        "yarn.lock",
        "pubspec.yaml",
        "pom.xml",
        "build.gradle",
        "Cargo.toml",
        "go.mod",
        "Dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
        "Makefile",
        "makefile",
        ".env",
        ".env.example",
        ".env.sample",
        "Procfile",
    }

    ENTRYPOINT_PATTERNS = [
        "main.py", "app.py", "server.py", "run.py", "manage.py",
        "index.js", "server.js", "app.js", "main.go", "main.rs",
        "index.ts", "server.ts",
    ]

    CONFIG_PATTERNS = [
        "config.py", "config.js", "config.yaml", "config.yml",
        "settings.py", "settings.yaml", "application.yml",
    ]

    def scan(self, project_path: Path) -> ProjectScan:
        scan = ProjectScan(root=project_path)
        self._walk(project_path, scan)
        return scan

    def _walk(self, root: Path, scan: ProjectScan):
        for path in root.iterdir():
            # Skip unwanted directories
            if path.is_dir():
                if path.name in self.SKIP_DIRS:
                    continue
                self._walk(path, scan)
                continue

            scan.files.append(path)
            name = path.name.lower()
            name_exact = path.name

            # --- Indicator detection ---
            if name_exact == "requirements.txt":
                scan.has_requirements_txt = True
                scan.requirements_txt_content = self._safe_read(path)
            elif name_exact == "pyproject.toml":
                scan.has_pyproject_toml = True
                scan.pyproject_toml_content = self._safe_read(path)
            elif name_exact == "Pipfile":
                scan.has_pipfile = True
            elif name_exact == "package.json":
                scan.has_package_json = True
                try:
                    scan.package_json = json.loads(path.read_text())
                except Exception:
                    pass
            elif name_exact == "yarn.lock":
                scan.has_yarn_lock = True
            elif name_exact == "pubspec.yaml":
                scan.has_pubspec_yaml = True
            elif name_exact == "pom.xml":
                scan.has_pom_xml = True
            elif name_exact in ("build.gradle", "build.gradle.kts"):
                scan.has_build_gradle = True
            elif name_exact == "Cargo.toml":
                scan.has_cargo_toml = True
                scan.cargo_toml_content = self._safe_read(path)
            elif name_exact == "go.mod":
                scan.has_go_mod = True
            elif name_exact in ("Dockerfile", "dockerfile"):
                scan.has_dockerfile = True
            elif name in ("docker-compose.yml", "docker-compose.yaml"):
                scan.has_docker_compose = True
            elif name_exact in ("Makefile", "makefile"):
                scan.has_makefile = True
            elif name_exact == ".env":
                scan.has_env_file = True
                scan.env_files.append(path)
            elif name_exact in (".env.example", ".env.sample"):
                scan.has_env_example = True
                scan.env_files.append(path)
            elif name_exact == "Procfile":
                scan.has_procfile = True

            # --- Entrypoint detection ---
            if name_exact in self.ENTRYPOINT_PATTERNS:
                scan.entrypoint_candidates.append(path)

            # --- Config file detection ---
            if name_exact in self.CONFIG_PATTERNS:
                scan.config_files.append(path)

    @staticmethod
    def _safe_read(path: Path) -> Optional[str]:
        try:
            return path.read_text(errors="replace")
        except Exception:
            return None
