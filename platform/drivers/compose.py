import subprocess
from .base import BaseDriver

class ComposeDriver(BaseDriver):
    def validate_environment(self):
        try:
            subprocess.run(["docker", "info"], capture_output=True, check=True)
            return True
        except Exception:
            return False

    def deploy_service(self, target_dir):
        # Existing logic for compose up
        subprocess.run(["docker", "compose", "up", "-d"], cwd=target_dir, check=True)

    def get_service_status(self, app_name):
        res = subprocess.run(
            ["docker", "ps", "--filter", f"name={app_name}", "--format", "{{.Status}}"],
            capture_output=True, text=True
        )
        return res.stdout.strip()
