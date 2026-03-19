"""
RIDP Migration - Template Generator
Generates RIDP-standard files: Dockerfile, docker-compose.yml, Makefile,
bootstrap scripts, health checks, and observability hooks.
"""
from pathlib import Path
from typing import Optional
import textwrap

from .stack import StackInfo
from .dependencies import DependencyReport
from .mapper import MappingReport


class TemplateGenerator:
    """
    Uses StackInfo, DependencyReport, and MappingReport to generate
    all RIDP platform files that are missing from the project.
    """

    RIDP_LABEL = "ridp.managed=true"

    def __init__(self, app_name: str, port: int, target_dir: Path):
        self.app_name = app_name
        self.port = port
        self.target_dir = target_dir

    # ──────────────────────────────── Dockerfile ─────────────────────────────

    def generate_dockerfile(self, stack: StackInfo, overwrite: bool = False) -> Optional[Path]:
        dest = self.target_dir / "Dockerfile"
        if dest.exists() and not overwrite:
            return None

        content = self._dockerfile_for_stack(stack)
        dest.write_text(content)
        return dest

    def _dockerfile_for_stack(self, stack: StackInfo) -> str:
        if stack.language == "python":
            return self._python_dockerfile(stack)
        elif stack.language == "node":
            return self._node_dockerfile(stack)
        elif stack.language == "java":
            return self._java_dockerfile(stack)
        elif stack.language == "rust":
            return self._rust_dockerfile(stack)
        elif stack.language == "go":
            return self._go_dockerfile(stack)
        else:
            return f"# Unsupported language: {stack.language}\n# Please write a Dockerfile manually.\n"

    def _python_dockerfile(self, stack: StackInfo) -> str:
        return textwrap.dedent(f"""\
            FROM {stack.base_image}

            # RIDP Standard Python Environment
            ENV PYTHONUNBUFFERED=1 \\
                PYTHONDONTWRITEBYTECODE=1 \\
                PIP_NO_CACHE_DIR=1

            WORKDIR /app

            # Install dependencies first (layer caching)
            COPY requirements.txt .
            RUN pip install --no-cache-dir -r requirements.txt

            # Copy project source
            COPY . .

            EXPOSE {stack.exposed_port}

            # RIDP health check
            HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \\
                CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:{stack.exposed_port}/health')" || exit 1

            CMD {self._as_shell_cmd(stack.start_command)}
        """)

    def _node_dockerfile(self, stack: StackInfo) -> str:
        build_stage = ""
        if stack.build_command:
            build_stage = textwrap.dedent(f"""\
                # Build stage
                FROM {stack.base_image} AS builder
                WORKDIR /app
                COPY package*.json ./
                RUN npm ci
                COPY . .
                RUN {stack.build_command}

                # Production stage
            """)
            from_line = f"FROM {stack.base_image} AS production"
            copy_line = "COPY --from=builder /app/.next ./.next\nCOPY --from=builder /app/node_modules ./node_modules\nCOPY --from=builder /app/package*.json ./"
        else:
            from_line = f"FROM {stack.base_image}"
            copy_line = "COPY package*.json ./\nRUN npm ci --omit=dev\nCOPY . ."

        return textwrap.dedent(f"""\
            {build_stage}{from_line}

            # RIDP Standard Node Environment
            ENV NODE_ENV=production \\
                PORT={stack.exposed_port}

            WORKDIR /app
            {copy_line}

            EXPOSE {stack.exposed_port}

            HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \\
                CMD wget -qO- http://localhost:{stack.exposed_port}/health || exit 1

            CMD ["npm", "start"]
        """).strip() + "\n"

    def _java_dockerfile(self, stack: StackInfo) -> str:
        build_img = "eclipse-temurin:17-jdk-alpine"
        return textwrap.dedent(f"""\
            # Build stage
            FROM {build_img} AS builder
            WORKDIR /app
            COPY . .
            RUN {stack.build_command}

            # Runtime stage
            FROM {stack.base_image}
            WORKDIR /app
            COPY --from=builder /app/target/*.jar app.jar

            EXPOSE {stack.exposed_port}

            HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \\
                CMD wget -qO- http://localhost:{stack.exposed_port}/actuator/health || exit 1

            CMD ["java", "-jar", "app.jar"]
        """)

    def _rust_dockerfile(self, stack: StackInfo) -> str:
        return textwrap.dedent(f"""\
            # Build stage
            FROM {stack.base_image} AS builder
            WORKDIR /app
            COPY Cargo.toml Cargo.lock ./
            RUN mkdir src && echo "fn main(){{}}" > src/main.rs && cargo build --release && rm -f target/release/deps/app*
            COPY . .
            RUN {stack.build_command}

            # Runtime stage (minimal)
            FROM debian:bookworm-slim
            COPY --from=builder /app/target/release/app /usr/local/bin/app
            EXPOSE {stack.exposed_port}
            CMD ["app"]
        """)

    def _go_dockerfile(self, stack: StackInfo) -> str:
        return textwrap.dedent(f"""\
            # Build stage
            FROM {stack.base_image} AS builder
            WORKDIR /app
            COPY go.* ./
            RUN go mod download
            COPY . .
            RUN CGO_ENABLED=0 GOOS=linux {stack.build_command}

            # Runtime stage (minimal)
            FROM gcr.io/distroless/base-debian12
            COPY --from=builder /app/server /app/server
            EXPOSE {stack.exposed_port}
            CMD ["/app/server"]
        """)

    @staticmethod
    def _as_shell_cmd(cmd: str) -> str:
        """Convert a string command to a JSON array form for Dockerfile CMD."""
        parts = cmd.split()
        quoted = ', '.join(f'"{p}"' for p in parts)
        return f"[{quoted}]"

    # ──────────────────────────────── docker-compose.yml ─────────────────────

    def generate_docker_compose(
        self,
        stack: StackInfo,
        deps: DependencyReport,
        mapping: MappingReport,
        overwrite: bool = False,
    ) -> Optional[Path]:
        dest = self.target_dir / "docker-compose.yml"
        if dest.exists() and not overwrite:
            return None

        content = self._build_compose(stack, deps, mapping)
        dest.write_text(content)
        return dest

    def _build_compose(self, stack: StackInfo, deps: DependencyReport, mapping: MappingReport) -> str:
        svc_name = self.app_name.replace("-", "_")
        depends = []

        for sm in mapping.service_mappings:
            # Shared infrastructure services are external and cannot be in depends_on
            if not sm.ridp_container.startswith("shared-"):
                depends.append(sm.ridp_container)

        # Build depends_on block (object form, compose schema v3.x compatible)
        if depends:
            dep_lines = "\n".join(
                f"      {d}:\n        condition: service_healthy" for d in depends
            )
            depends_block = f"\n    depends_on:\n{dep_lines}"
        else:
            depends_block = ""

        # Build extra services block
        extra_svc_lines = []
        extra_volumes = []
        for svc in mapping.extra_services:
            env_lines = "\n".join(f'      {k}: "{v}"' for k, v in svc.get("environment", {}).items())
            extra_svc_lines += [
                f"  {svc['name']}:",
                f"    image: {svc['image']}",
                "    environment:",
                env_lines,
            ]
            extra_volumes.extend(svc.get("volumes", []))
        extra_svc_block = ("\n" + "\n".join(extra_svc_lines)) if extra_svc_lines else ""

        # Bootstrap service
        bootstrap_block = ""
        if deps.uses_postgres or deps.uses_s3:
            bootstrap_block = (
                "\n  bootstrap:\n"
                "    image: local/python-uv-base\n"
                "    volumes:\n"
                "      - ./scripts/bootstrap_resources.py:/bootstrap_resources.py\n"
                "      - ./.env:/app/.env\n"
                "    env_file:\n"
                "      - .env\n"
                "    command: python /bootstrap_resources.py\n"
                "    networks:\n"
                "      - ridp_app_network\n"
            )

        volumes_block = ""
        if extra_volumes:
            vnames = "\n".join(f"  {v.split(':')[0]}:" for v in extra_volumes)
            volumes_block = f"\nvolumes:\n{vnames}\n"

        lines = [
            f"# docker-compose.yml - RIDP Auto-generated by `ridp migrate`",
            f"# App: {self.app_name}",
            "",
            "x-env: &env",
            "  env_file:",
            "    - .env",
            "  networks:",
            "    - ridp_app_network",
            "    - ridp_data_network",
            "",
            "services:",
            f"  {svc_name}:",
            "    build:",
            "      context: .",
            "      dockerfile: Dockerfile",
            f"    container_name: {self.app_name}",
            "    restart: unless-stopped",
            "    ports:",
            f'      - "${{PORT:-{self.port}}}:{stack.exposed_port}"',
            "    <<: *env",
            "    labels:",
            "      - ridp.managed=true",
            f"      - ridp.app={self.app_name}",
            depends_block,
            extra_svc_block,
            bootstrap_block,
            "",
            "networks:",
            "  ridp_app_network:",
            "    external: true",
            "    name: ridp_app_network",
            "  ridp_data_network:",
            "    external: true",
            "    name: ridp_data_network",
            volumes_block,
        ]
        return "\n".join(l for l in lines if l is not None)

    # ──────────────────────────────── Makefile ────────────────────────────────

    def generate_makefile(self, overwrite: bool = False) -> Optional[Path]:
        dest = self.target_dir / "Makefile"
        if dest.exists() and not overwrite:
            return None

        content = textwrap.dedent(f"""\
            # Makefile - RIDP Auto-generated for {self.app_name}
            APP_NAME := {self.app_name}

            .PHONY: up down logs build shell ps bootstrap

            up:
            \tdocker compose up -d

            down:
            \tdocker compose down

            logs:
            \tdocker compose logs -f {self.app_name.replace('-', '_')}

            build:
            \tdocker compose build --no-cache

            shell:
            \tdocker compose exec {self.app_name.replace('-', '_')} sh

            ps:
            \tdocker compose ps

            bootstrap:
            \t@docker compose run --rm bootstrap || docker compose run --rm {self.app_name.replace('-', '_')} python scripts/bootstrap_resources.py

            restart:
            \tdocker compose restart {self.app_name.replace('-', '_')}
        """)
        dest.write_text(content)
        return dest

    # ──────────────────────────────── Bootstrap script ───────────────────────

    def generate_bootstrap_script(
        self, deps: DependencyReport, overwrite: bool = False
    ) -> Optional[Path]:
        scripts_dir = self.target_dir / "scripts"
        scripts_dir.mkdir(exist_ok=True)
        dest = scripts_dir / "bootstrap_resources.py"
        if dest.exists() and not overwrite:
            return None

        db_block = ""
        if deps.uses_postgres:
            db_name = self.app_name.replace("-", "_") + "_db"
            db_block = textwrap.dedent(f"""\
                # PostgreSQL bootstrap
                import psycopg2, os, time
                db_host = os.getenv("DB_HOST", "shared-postgres")
                db_pass = os.getenv("DB_PASSWORD", "postgres")
                db_name = os.getenv("DB_NAME", "{db_name}")

                print(f"⏳ Waiting for {{db_host}}...")
                for _ in range(30):
                    try:
                        conn = psycopg2.connect(host=db_host, user="postgres", password=db_pass, dbname="postgres")
                        conn.autocommit = True
                        cur = conn.cursor()
                        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
                        if not cur.fetchone():
                            cur.execute(f"CREATE DATABASE {{db_name}}")
                            print(f"✅ Created database: {{db_name}}")
                        else:
                            print(f"ℹ️  Database {{db_name}} already exists.")
                        conn.close()
                        break
                    except Exception as e:
                        print(f"   Retrying... ({{e}})")
                        time.sleep(2)
            """)

        s3_block = ""
        if deps.uses_s3:
            s3_block = textwrap.dedent(f"""\
                # S3 bootstrap
                import boto3, os
                s3_endpoint = os.getenv("S3_ENDPOINT", os.getenv("AWS_ENDPOINT_URL", "http://shared-s3:3900"))
                s3_access = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
                s3_secret = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")
                s3_buckets = os.getenv("S3_BUCKETS", "{self.app_name}-uploads").split(",")

                s3 = boto3.client("s3", endpoint_url=s3_endpoint, aws_access_key_id=s3_access, aws_secret_access_key=s3_secret)
                for bucket in s3_buckets:
                    bucket = bucket.strip()
                    try:
                        s3.create_bucket(Bucket=bucket)
                        print(f"✅ Created S3 bucket: {{bucket}}")
                    except s3.exceptions.BucketAlreadyOwnedByYou:
                        print(f"ℹ️  S3 bucket {{bucket}} already exists.")
                    except Exception as e:
                        print(f"⚠️  Could not create bucket {{bucket}}: {{e}}")
            """)

        if not db_block and not s3_block:
            return None

        content = "#!/usr/bin/env python3\n# RIDP Bootstrap Script\n\n" + db_block + "\n" + s3_block
        dest.write_text(content)
        dest.chmod(0o755)
        return dest

    # ──────────────────────────────── .dockerignore ──────────────────────────

    def generate_dockerignore(self, stack: StackInfo) -> Path:
        dest = self.target_dir / ".dockerignore"
        if dest.exists():
            return dest

        ignores = [
            ".git", ".gitignore", "*.md", "*.log",
            ".env", ".env.*", "!.env.example",
            "__pycache__", "*.pyc", "*.pyo",
            "node_modules", "dist", "build",
            ".venv", "venv", "env",
            "tests", "test", "*.test.js", "*.spec.js",
        ]
        dest.write_text("\n".join(ignores) + "\n")
        return dest
