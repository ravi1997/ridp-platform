"""
RIDP Migration - Stack Detection Engine
Detects language, framework, runtime version, and service type.
"""
from dataclasses import dataclass, field
from typing import Optional, List
from pathlib import Path
import re

from .scanner import ProjectScan


@dataclass
class StackInfo:
    language: str = "unknown"           # python, node, flutter, java, rust, go
    framework: str = "unknown"          # flask, fastapi, express, react, vue, next, spring, etc.
    service_type: str = "api"           # api, frontend, worker, pipeline, edge
    runtime_version: Optional[str] = None  # e.g. "3.11", "18", "1.21"
    base_image: str = "python:3.11-slim"
    start_command: str = ""
    install_command: str = ""
    build_command: str = ""
    exposed_port: int = 8000
    notes: List[str] = field(default_factory=list)


class StackDetector:
    """
    Determines the programming language, framework, service type, and runtime
    from a ProjectScan.
    """

    def detect(self, scan: ProjectScan) -> StackInfo:
        info = StackInfo()

        if scan.has_requirements_txt or scan.has_pyproject_toml or scan.has_pipfile:
            self._detect_python(scan, info)
        elif scan.has_package_json:
            self._detect_node(scan, info)
        elif scan.has_pubspec_yaml:
            self._detect_flutter(scan, info)
        elif scan.has_pom_xml or scan.has_build_gradle:
            self._detect_java(scan, info)
        elif scan.has_cargo_toml:
            self._detect_rust(scan, info)
        elif scan.has_go_mod:
            self._detect_go(scan, info)
        else:
            info.notes.append("⚠️  Could not determine stack. Manual configuration required.")

        return info

    # ─────────────────────────────── Python ────────────────────────────────

    def _detect_python(self, scan: ProjectScan, info: StackInfo):
        info.language = "python"

        deps = (scan.requirements_txt_content or "") + (scan.pyproject_toml_content or "")
        deps_lower = deps.lower()

        # Framework
        if "flask" in deps_lower:
            info.framework = "flask"
            info.start_command = "python -m flask --app app/app.py run --host=0.0.0.0 --port=5000"
            info.exposed_port = 5000
        elif "fastapi" in deps_lower:
            info.framework = "fastapi"
            info.start_command = "uvicorn app.main:app --host 0.0.0.0 --port 8000"
            info.exposed_port = 8000
        elif "django" in deps_lower:
            info.framework = "django"
            info.start_command = "python manage.py runserver 0.0.0.0:8000"
            info.exposed_port = 8000
        elif "celery" in deps_lower:
            info.framework = "celery-worker"
            info.service_type = "worker"
            info.start_command = "celery -A app.celery worker --loglevel=info"
        else:
            info.framework = "python-generic"
            info.start_command = "python main.py"
            info.exposed_port = 8000

        # Runtime version detection
        runtime_version = self._detect_python_version(scan)
        info.runtime_version = runtime_version
        info.base_image = f"python:{runtime_version}-slim"
        info.install_command = "pip install --no-cache-dir -r requirements.txt"

    def _detect_python_version(self, scan: ProjectScan) -> str:
        default = "3.11"
        # Check .python-version
        pv_file = scan.root / ".python-version"
        if pv_file.exists():
            ver = pv_file.read_text().strip()
            if re.match(r"^\d+\.\d+", ver):
                return ver

        # Check pyproject.toml
        if scan.pyproject_toml_content:
            m = re.search(r'python\s*=\s*["\'](\d+\.\d+)', scan.pyproject_toml_content)
            if m:
                return m.group(1)

        # Check runtime.txt (Heroku style)
        rt_file = scan.root / "runtime.txt"
        if rt_file.exists():
            content = rt_file.read_text().strip()
            m = re.search(r"python-(\d+\.\d+)", content)
            if m:
                return m.group(1)

        return default

    # ─────────────────────────────── Node ──────────────────────────────────

    def _detect_node(self, scan: ProjectScan, info: StackInfo):
        info.language = "node"
        pkg = scan.package_json or {}
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
        deps_lower = {k.lower(): v for k, v in deps.items()}
        scripts = pkg.get("scripts", {})

        if "react" in deps_lower or "react-dom" in deps_lower:
            if "next" in deps_lower:
                info.framework = "next"
                info.service_type = "frontend"
                info.start_command = "npm run start"
                info.build_command = "npm run build"
                info.exposed_port = 3000
            else:
                info.framework = "react"
                info.service_type = "frontend"
                info.start_command = "npm start"
                info.exposed_port = 3000
        elif "vue" in deps_lower:
            info.framework = "vue"
            info.service_type = "frontend"
            info.start_command = "npm run serve"
            info.exposed_port = 8080
        elif "express" in deps_lower:
            info.framework = "express"
            info.service_type = "api"
            start_script = scripts.get("start", "node index.js")
            info.start_command = f"npm start  # ({start_script})"
            info.exposed_port = 3000
        elif "fastify" in deps_lower:
            info.framework = "fastify"
            info.service_type = "api"
            info.start_command = "npm start"
            info.exposed_port = 3000
        else:
            info.framework = "node-generic"
            info.start_command = scripts.get("start", "node index.js")
            info.exposed_port = 3000

        # Runtime version
        engines = pkg.get("engines", {})
        node_ver = engines.get("node", "18")
        m = re.search(r"(\d+)", node_ver)
        runtime_version = m.group(1) if m else "18"
        info.runtime_version = runtime_version
        info.base_image = f"node:{runtime_version}-alpine"
        info.install_command = "npm ci --omit=dev" if not (info.service_type == "frontend") else "npm ci"

    # ─────────────────────────────── Flutter ───────────────────────────────

    def _detect_flutter(self, scan: ProjectScan, info: StackInfo):
        info.language = "flutter"
        info.framework = "flutter"
        info.service_type = "frontend"
        info.base_image = "ghcr.io/cirruslabs/flutter:stable"
        info.build_command = "flutter build web --release"
        info.start_command = "nginx -g 'daemon off;'"  # serve built artifacts via nginx
        info.exposed_port = 80
        info.install_command = "flutter pub get"
        info.runtime_version = "stable"

    # ─────────────────────────────── Java ──────────────────────────────────

    def _detect_java(self, scan: ProjectScan, info: StackInfo):
        info.language = "java"
        info.service_type = "api"
        info.runtime_version = "17"
        info.base_image = "eclipse-temurin:17-jre-alpine"
        info.exposed_port = 8080

        if scan.has_pom_xml:
            info.framework = "spring"  # Most common Maven-based framework
            info.build_command = "./mvnw package -DskipTests"
            info.start_command = "java -jar target/*.jar"
            info.install_command = "./mvnw dependency:resolve"
        else:
            info.framework = "gradle-app"
            info.build_command = "./gradlew bootJar"
            info.start_command = "java -jar build/libs/*.jar"
            info.install_command = "./gradlew dependencies"

        info.notes.append("ℹ️  Java detected. Review generated Dockerfile for correct JAR path.")

    # ─────────────────────────────── Rust ──────────────────────────────────

    def _detect_rust(self, scan: ProjectScan, info: StackInfo):
        info.language = "rust"
        info.framework = "rust-generic"
        info.service_type = "api"
        info.base_image = "rust:1.77-slim"
        info.runtime_version = "1.77"
        info.build_command = "cargo build --release"
        info.start_command = "./target/release/app"
        info.install_command = "cargo fetch"
        info.exposed_port = 8080
        info.notes.append("ℹ️  Rust detected. Multi-stage build recommended.")

    # ─────────────────────────────── Go ────────────────────────────────────

    def _detect_go(self, scan: ProjectScan, info: StackInfo):
        info.language = "go"
        info.framework = "go-generic"
        info.service_type = "api"
        info.base_image = "golang:1.22-alpine"
        info.runtime_version = "1.22"
        info.build_command = "go build -o /app/server ./..."
        info.start_command = "/app/server"
        info.install_command = "go mod download"
        info.exposed_port = 8080
