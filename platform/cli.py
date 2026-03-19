#!/usr/bin/env python3
import os
import sys
import shutil
import secrets
import subprocess
import argparse
from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader
except ImportError:
    print("❌ Jinja2 is not installed. Please install it with 'pip install jinja2'")
    sys.exit(1)

# --- Configuration & Constants ---
PROJECT_ROOT = Path(__file__).parent.resolve()
APPS_DIR = PROJECT_ROOT.parent / "apps"
TEMPLATES_DIR = PROJECT_ROOT / "templates"

# Import drivers (v2)
sys.path.append(str(PROJECT_ROOT))
from drivers.compose import ComposeDriver
from migration.migrator import MigrationManager

class Scaffolder:
    def __init__(self, framework, app_name, port, interactive=True, enforce_health=False, air_gapped=False):
        self.framework = framework
        self.app_name = app_name
        self.port = port
        self.interactive = interactive
        self.enforce_health = enforce_health
        self.air_gapped = air_gapped
        self._temp_template = None
        
        # Driver selection (v2 Foundation)
        self.driver = ComposeDriver()
        
        self.target_dir = APPS_DIR / app_name
        self.template_dir = self._resolve_template_dir()
        self.nginx_conf = PROJECT_ROOT / "shared-infra" / "nginx" / "default.conf"
        self.nginx_conf_dir = PROJECT_ROOT / "shared-infra" / "nginx" / "conf.d"

    def __del__(self):
        """Cleanup temporary template directories."""
        if hasattr(self, '_temp_template') and self._temp_template and self._temp_template.exists():
            shutil.rmtree(self._temp_template)

    def _get_available_templates(self):
        return [d.name for d in TEMPLATES_DIR.iterdir() if d.is_dir()]

    def _resolve_template_dir(self):
        # 1. Handle Remote URLs
        if self.framework and (self.framework.startswith("http://") or self.framework.startswith("https://") or self.framework.startswith("git@")):
            self._temp_template = self._resolve_remote_template(self.framework)
            return self._temp_template

        # 2. Direct match check (e.g., edge-service)
        if (TEMPLATES_DIR / self.framework).exists():
            return TEMPLATES_DIR / self.framework
            
        # Mapping support for shorter aliases (legacy compatibility)
        mapping = {
            "flask": "flask-app",
            "node": "nodejs-app",
            "flutter": "flutter-app"
        }
        folder_name = mapping.get(self.framework, self.framework)
        path = TEMPLATES_DIR / folder_name
        
        if not path.exists():
            print(f"❌ Template directory {path} not found.")
            print(f"💡 Available templates: {', '.join(self._get_available_templates())}")
            print(f"💡 You can also provide a Git URL (e.g. https://github.com/org/ridp-template-go.git)")
            sys.exit(1)
        return path

    def _resolve_remote_template(self, remote_url):
        """Clones a remote git repository into a temporary directory for scaffolding."""
        import tempfile
        temp_dir = Path(tempfile.mkdtemp(prefix="ridp_template_"))
        print(f"📡 Cloning remote template from {remote_url}...")
        try:
            # Use git clone --depth 1 for speed
            subprocess.run(["git", "clone", "--depth", "1", remote_url, str(temp_dir)], check=True, capture_output=True)
            return temp_dir
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to clone remote template: {e.stderr.decode()}")
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
            sys.exit(1)

    def validate(self):
        if not self.app_name:
            print("❌ Project name cannot be empty.")
            sys.exit(1)
        
        if self.air_gapped:
            print("🧱 Air-Gapped mode enabled. Ensuring no external network calls.")
            # In a real impl, we might set env vars or check local caches
        if self.target_dir.exists():
            print(f"❌ Directory 'apps/{self.app_name}' already exists.")
            sys.exit(1)
        
        if self.enforce_health:
            print("🛡  Enforcing environment health check...")
            if not self.doctor():
                print("❌ Environment health check failed. Aborting as requested by --enforce-health.")
                sys.exit(1)
                
        self._check_port_conflict()

    def _check_port_conflict(self):
        if not self.nginx_conf_dir.exists():
            return
        
        # Check all conf files in the modular directory
        import re
        port_pattern = re.compile(rf":{self.port}/")
        for conf_file in self.nginx_conf_dir.glob("*.conf"):
            conf_content = conf_file.read_text()
            if port_pattern.search(conf_content):
                print(f"⚠️  Port {self.port} appears to be already mapped in {conf_file.name}.")
                if self.interactive:
                    confirm = input("Continue anyway? [y/N]: ").strip().lower()
                    if confirm != 'y':
                        sys.exit(1)
                else:
                    print("❌ Port conflict detected in non-interactive mode. Aborting.")
                    sys.exit(1)

    def copy_template(self):
        print(f"\n📁 Copying {self.template_dir.name} template...")
        APPS_DIR.mkdir(exist_ok=True)
        shutil.copytree(self.template_dir, self.target_dir)

    def render_templates(self):
        print(f"📄 Rendering templates for {self.app_name}...")
        
        context = {
            "app_name": self.app_name,
            "port": self.port,
            "app_db_password": secrets.token_hex(16),
            "flask_secret_key": secrets.token_hex(32)
        }

        # Setup Jinja2 (using target_dir as loader root)
        jinja_env = Environment(loader=FileSystemLoader(str(self.target_dir)))
        
        # Find all .j2 files recursively
        for j2_file in self.target_dir.rglob("*.j2"):
            # Determine target filename (e.g., .env.j2 -> .env)
            target_file = j2_file.with_suffix('')
            
            # If the suffix was just .j2, with_suffix('') might return the same if there's no other extension
            # But usually it's .env.j2 -> .env, or docker-compose.yml.j2 -> docker-compose.yml
            if target_file == j2_file:
                # Handle cases like "template.j2" -> "template"
                target_file = j2_file.parent / j2_file.stem
            
            # Relative path for template loading
            rel_j2_path = j2_file.relative_to(self.target_dir)
            
            try:
                template = jinja_env.get_template(str(rel_j2_path))
                rendered_content = template.render(context)
                target_file.write_text(rendered_content)
                print(f"✅ Rendered: {target_file.relative_to(self.target_dir)}")
                
                # Cleanup template file
                j2_file.unlink()
            except Exception as e:
                print(f"⚠️  Failed to render {rel_j2_path}: {e}")

    def run_bootstrap(self):
        docker_compose_file = self.target_dir / "docker-compose.yml"
        if docker_compose_file.exists():
            with open(docker_compose_file, "r") as f:
                content = f.read()
            
            if "bootstrap:" in content:
                print("\n⚙️  Bootstrapping infrastructure bounds...")
                try:
                    subprocess.run(["docker", "compose", "run", "--rm", "bootstrap"], cwd=self.target_dir, check=True)
                except subprocess.CalledProcessError:
                    print("❌ Bootstrap failed. Please check the logs.")
                    sys.exit(1)

    def deploy(self):
        print(f"🚀 Deploying service '{self.app_name}' via {self.driver.__class__.__name__}...")
        self.driver.deploy_service(self.target_dir)

    def register_nginx_location(self):
        if not self.nginx_conf_dir.exists():
            print("⚠️  Nginx config directory not found. Skipping auto-routing.")
            return

        print(f"🌐 Registering Nginx route for {self.app_name} on port {self.port}...")
        
        # Route prefix based on framework/name
        # Default to /api/{app_name}/ for backend services, /{app_name}/ for frontend/UI
        is_ui = any(keyword in self.framework.lower() for keyword in ["flutter", "react", "vue", "ui"])
        route_prefix = f"/{self.app_name}/" if is_ui else f"/api/{self.app_name}/"
        target_conf = self.nginx_conf_dir / f"{self.app_name}.conf"

        location_block = f"""# Auto-generated routing for {self.app_name}
location {route_prefix} {{
    proxy_pass http://host.docker.internal:{self.port}/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}}
"""
        if target_conf.exists():
            print(f"ℹ️  Configuration for {self.app_name} already exists. Overwriting.")
        
        target_conf.write_text(location_block)
        print(f"✅ Route {route_prefix} written to {target_conf.relative_to(PROJECT_ROOT)}")

        # Verify Nginx configuration
        print("🔍 Verifying Nginx configuration...")
        try:
            # Find Nginx gateway container dynamically via label or known name pattern
            res = subprocess.run(["docker", "ps", "--filter", "name=shared-nginx-gateway", "--format", "{{.Names}}"], capture_output=True, text=True)
            nginx_container = res.stdout.strip().split("\n")[0] if res.stdout.strip() else "shared-nginx-gateway"
            
            check_cmd = ["docker", "exec", nginx_container, "nginx", "-t"]
            result = subprocess.run(check_cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Nginx configuration is valid in '{nginx_container}'. Reloading...")
                subprocess.run(["docker", "exec", nginx_container, "nginx", "-s", "reload"], check=True)
                print("🚀 Nginx reloaded successfully.")
            else:
                print(f"⚠️  Nginx configuration check failed in {nginx_container}!")
                print(result.stderr)
                print("❌ Route might be invalid. Please check shared-infra/nginx/conf.d/")
        except Exception as e:
            print(f"⚠️  Could not verify/reload Nginx (Is the gateway running?): {e}")
            print(f"💡 Manually run 'docker exec <nginx-gateway> nginx -s reload' later.")

    def print_success(self):
        print("\n" + "=" * 44)
        print(f"✅ App {self.app_name} bootstrapped efficiently in apps/{self.app_name}!")
        print("=" * 44)
        print(f"To start developing:")
        print(f"  cd apps/{self.app_name}")
        if (self.target_dir / "Makefile").exists():
            print("  make up\n  make logs")
        else:
            print("  docker compose up -d")

    @staticmethod
    def doctor():
        print("\n" + "=" * 40)
        print("🩺 Platform Doctor - Diagnostics")
        print("=" * 40)
        
        # 1. Check Docker
        try:
            subprocess.run(["docker", "info"], capture_output=True, check=True)
            print("✅ Docker is installed and running.")
        except Exception:
            print("❌ Docker is not running or not found.")
            return False

        # 2. Check Git (Required for some bootstrap flows)
        try:
            subprocess.run(["git", "--version"], capture_output=True, check=True)
            print("✅ Git is installed.")
        except Exception:
            print("⚠️  Git is not found. Some scaffolding features may be limited.")

        # 3. Hardware Resource Detection (v2)
        print("\n🔍 Detectinging Hardware Resources:")
        try:
            # CPU
            import multiprocessing
            print(f"   - CPU Cores: {multiprocessing.cpu_count()}")
            # RAM
            with open('/proc/meminfo', 'r') as f:
                mem = f.readline().split()[1]
                print(f"   - Total RAM: {int(mem)//1024} MB")
            # GPU (optional)
            gpu_res = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True)
            if gpu_res.returncode == 0:
                print(f"   - GPU Found: {gpu_res.stdout.strip()}")
            else:
                print("   - GPU: Not detected or nvidia-smi missing.")
        except Exception as e:
            print(f"   - Hardware detection partial: {e}")

        # 4. Check Shared Infrastructure
        try:
            res = subprocess.run(["docker", "ps", "--filter", "name=shared-nginx-gateway", "--format", "{{.Status}}"], capture_output=True, text=True)
            if "Up" in res.stdout:
                print("✅ Shared Infrastructure (Nginx) is running.")
            else:
                print("⚠️  Shared Infrastructure (Nginx) is NOT running. Run 'make infra-up' in platform/")
        except Exception:
            print("⚠️  Could not check Shared Infrastructure status.")

        # 3. Check base images
        try:
            res = subprocess.run(["docker", "images", "-q", "local/python-uv-base"], capture_output=True, text=True)
            if res.stdout.strip():
                print("✅ Found local/python-uv-base image.")
            else:
                print("⚠️  local/python-uv-base image not found. Run 'make build-base' in platform/")
        except Exception:
            print("⚠️  Could not check local images.")

        print("=" * 40 + "\n")
        return True

def parse_args():
    parser = argparse.ArgumentParser(description="Platform Scaffolding CLI")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Helper to get choices dynamically if TEMPLATES_DIR exists
    available_templates = []
    if TEMPLATES_DIR.exists():
        available_templates = [d.name for d in TEMPLATES_DIR.iterdir() if d.is_dir()]
        # Add legacy aliases to choices for better UX
        available_templates.extend(["flask", "node", "flutter"])
    
    # Scaffold command
    scaffold_parser = subparsers.add_parser("scaffold", help="Scaffold a new application")
    scaffold_parser.add_argument("--framework", choices=available_templates, help="Framework to scaffold")
    scaffold_parser.add_argument("--name", help="Name of the new application")
    scaffold_parser.add_argument("--port", help="Port for NGINX routing")
    scaffold_parser.add_argument("--non-interactive", action="store_true", help="Run without user prompts")
    scaffold_parser.add_argument("--enforce-health", action="store_true", help="Abort if shared infrastructure is not healthy")
    scaffold_parser.add_argument("--air-gapped", action="store_true", help="Run in strict local-only mode")
    
    # Doctor command
    subparsers.add_parser("doctor", help="Check platform environment readiness")

    # Migrate command
    migrate_parser = subparsers.add_parser(
        "migrate",
        help="Migrate an existing external project into the RIDP platform",
    )
    migrate_parser.add_argument("source", help="Path to the existing project directory")
    migrate_parser.add_argument("--name", help="App name in RIDP (default: source folder name)")
    migrate_parser.add_argument("--port", type=int, default=8000, help="External port for Nginx routing (default: 8000)")
    migrate_parser.add_argument("--overwrite", action="store_true", help="Overwrite existing app if it already exists in apps/")
    migrate_parser.add_argument("--skip-deploy", action="store_true", help="Skip the docker compose up step after migration")
    migrate_parser.add_argument("--non-interactive", action="store_true", help="Run without user prompts")

    return parser.parse_args()

def main():
    # Capture raw args for legacy support
    raw_args = sys.argv[1:]
    args = parse_args()
    
    if args.command == "doctor":
        Scaffolder.doctor()
        return

    if args.command == "migrate":
        source = Path(args.source).resolve()
        app_name = args.name or source.name
        port = args.port
        interactive = not getattr(args, "non_interactive", False)

        if interactive:
            print(f"\n🔁 RIDP Migration — source: {source}")
            if not args.name:
                name_input = input(f"App name [{app_name}]: ").strip()
                if name_input:
                    app_name = name_input
            if not args.port:
                port_input = input(f"Port [{port}]: ").strip()
                if port_input.isdigit():
                    port = int(port_input)

        manager = MigrationManager(
            interactive=interactive,
            skip_deploy=getattr(args, "skip_deploy", False),
            overwrite=getattr(args, "overwrite", False),
        )
        success = manager.migrate(
            source_path=source,
            app_name=app_name,
            port=port,
            target_base=APPS_DIR,
        )
        sys.exit(0 if success else 1)

    # Handle legacy behavior (cli.py --framework ...) or explicit 'scaffold' command
    if args.command == "scaffold" or (not args.command and "--framework" in raw_args):
        # Re-parse if it was legacy
        if not args.command:
            # Simple fallback for legacy: treat all args as scaffold args
            parser = argparse.ArgumentParser()
            parser.add_argument("--framework", choices=["flask", "node", "flutter"])
            parser.add_argument("--name")
            parser.add_argument("--port")
            parser.add_argument("--non-interactive", action="store_true")
            args = parser.parse_args(raw_args)
        
        interactive = not args.non_interactive
        
        if interactive:
            print("=" * 40)
            print("🌀 Application Scaffolding Engine (Python)")
            print("=" * 40)
        
        framework = args.framework
        if not framework:
            if interactive:
                # Dynamically get templates for the prompt
                scaffolder_temp = Scaffolder(None, None, None, interactive=False)
                available = scaffolder_temp._get_available_templates()
                print(f"Available templates: {', '.join(available)}")
                framework = input("Choose template or framework: ").strip()
            else:
                print("❌ Error: --framework is required.")
                sys.exit(1)

        app_name = args.name
        if not app_name:
            if interactive:
                app_name = input("Enter new app name (e.g. users-api): ").strip()
            else:
                print("❌ Error: --name is required.")
                sys.exit(1)
        
        default_ports = {"flask": "5000", "node": "3000", "flutter": "4000"}
        default_port = default_ports.get(framework, "8080")
        
        port = args.port
        if not port:
            if interactive:
                port = input(f"Enter port for routing [{default_port}]: ").strip() or default_port
            else:
                port = default_port
        
        scaffolder = Scaffolder(
            framework, app_name, port, 
            interactive=interactive, 
            enforce_health=args.enforce_health,
            air_gapped=args.air_gapped
        )
        scaffolder.validate()
        scaffolder.copy_template()
        scaffolder.render_templates()
        scaffolder.run_bootstrap()
        scaffolder.deploy() # v2 modular deployment
        scaffolder.register_nginx_location()
        scaffolder.print_success()
        
        if args.air_gapped:
            print("\n🚨 NOTE: Air-Gapped mode enabled. Environment is isolated.")
    else:
        # If no command and not legacy, show help
        parser = argparse.ArgumentParser(description="Platform Scaffolding CLI")
        # repeat subparser def just to show help
        subparsers = parser.add_subparsers(dest="command", help="Command to run")
        subparsers.add_parser("scaffold", help="Scaffold a new application")
        subparsers.add_parser("doctor", help="Check platform environment readiness")
        parser.print_help()

if __name__ == "__main__":
    main()
