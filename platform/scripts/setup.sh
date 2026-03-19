#!/usr/bin/env bash
set -euo pipefail

# setup.sh
# Automates complex Docker combinations and initial environment provisioning.

echo "[setup.sh] Checking dependencies..."
if ! command -v docker &> /dev/null
then
    echo "Docker could not be found. Please install Docker first."
    exit 1
fi

echo "[setup.sh] Provisioning shared infra network and initial volumes..."
docker network create app_network 2>/dev/null || true

# Call the underlying init routines
if [ -f "$(dirname "$0")/init-env.sh" ]; then
    "$(dirname "$0")/init-env.sh"
else
    echo "Warning: No init-env.sh script mapped, assuming variables are pre-filled."
fi

echo "[setup.sh] Initial environment provisioning complete."
