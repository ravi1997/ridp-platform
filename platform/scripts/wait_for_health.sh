#!/bin/bash
set -euo pipefail

URL=$1
MAX_RETRIES=${2:-60}
SLEEP_INTERVAL=${3:-1}

echo "🔍 Waiting for healthy response from $URL (timeout: $((MAX_RETRIES * SLEEP_INTERVAL))s)..."

count=0
until curl -s --fail "$URL" > /dev/null; do
    count=$((count + 1))
    if [ $count -ge "$MAX_RETRIES" ]; then
        echo "❌ Timed out waiting for $URL"
        exit 1
    fi
    echo "⏳ Still waiting... ($count/$MAX_RETRIES)"
    sleep "$SLEEP_INTERVAL"
done

echo "✅ $URL is healthy!"
