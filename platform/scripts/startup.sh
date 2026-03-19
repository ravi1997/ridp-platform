#!/usr/bin/env bash
set -euo pipefail

# startup.sh
# Automates Docker Combinations for local workflow orchestration.

echo "[startup.sh] Bring up shared infrastructure..."
cd "$(dirname "$0")/../shared-infra" || exit 1
docker compose up -d

# Also attempt project template if it exists
echo "[startup.sh] Starting local projects (if any attached)..."
# Typically you would call docker compose up inside specific app directories here

echo "[startup.sh] Bootstrapped orchestrator target."
