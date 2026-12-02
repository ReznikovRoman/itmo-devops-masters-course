#!/usr/bin/env bash
# Откат rolling update: возвращает все три реплики обратно на v1.
# Используется, если на полпути обновления метрики показывают, что пора остановиться, а не продолжать выкладку.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$DIR"

for SERVICE in app_v1_a app_v1_b app_v1_c; do
    echo "=== откатываем $SERVICE на v1 ==="
    cat > "envs/${SERVICE}.env" <<EOF
VERSION=v1
FAULT_RATE=0
EXTRA_LATENCY_MS=0
EOF
    docker compose up -d --no-deps "$SERVICE"
done

echo "откат завершён - все реплики снова на v1"
