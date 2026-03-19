import sys
import yaml
from pathlib import Path

def lint_compose_file(file_path):
    print(f"🧐 Linting {file_path}...")
    try:
        with open(file_path, 'r') as f:
            config = yaml.safe_load(f)
        
        services = config.get('services', {})
        errors = []
        
        for name, svc in services.items():
            # Check for resource limits
            deploy = svc.get('deploy', {})
            resources = deploy.get('resources', {})
            limits = resources.get('limits', {})
            
            if not limits or 'memory' not in limits:
                errors.append(f"❌ Service '{name}' is missing memory limits (deploy.resources.limits.memory)")
            
            # Check for non-root (pseudo-check for standard images)
            # In a real impl, we'd check 'user' field
            
        if errors:
            for err in errors:
                print(err)
            return False
        
        print("✅ Governance check passed.")
        return True
    except Exception as e:
        print(f"❌ Failed to lint file: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python linter.py <path_to_compose_file>")
        sys.exit(1)
    
    success = lint_compose_file(sys.argv[1])
    sys.exit(0 if success else 1)
