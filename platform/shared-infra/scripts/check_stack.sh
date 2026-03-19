#!/bin/bash
set -euo pipefail

echo "=========================================="
echo "🔍 Shared Infrastructure Status Check"
echo "=========================================="

# Check if the network exists
if docker network inspect app_network >/dev/null 2>&1 && docker network inspect data_network >/dev/null 2>&1; then
    echo "✅ Networks are present."
else
    echo "❌ Networks missing. Run 'make infra-up' from platform root."
    exit 1
fi

echo ""
echo "📦 Container Health:"
# Print the customized status of explicitly named infrastructure containers
docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep -E "NAMES|shared-" || true

echo ""
echo "Healthcheck Validation:"
for container in shared-postgres shared-mongo shared-redis shared-s3; do
    status=$(docker inspect --format='{{json .State.Health.Status}}' "$container" 2>/dev/null || echo '""')
    if [ "$status" = '"healthy"' ]; then
        echo "✅ $container is healthy"
    else
        echo "⏳ $container is not healthy or not running (status: $status)"
    fi
done

echo "=========================================="
