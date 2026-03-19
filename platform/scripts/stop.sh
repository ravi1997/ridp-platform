#!/usr/bin/env bash
set -euo pipefail

# stop.sh
# Disassembles the Docker compose orchestration dependencies gracefully.

echo "[stop.sh] Stopping platform infrastructure..."
cd "$(dirname "$0")/../shared-infra" || exit 1
docker compose down

echo "[stop.sh] Stack disassembled."
