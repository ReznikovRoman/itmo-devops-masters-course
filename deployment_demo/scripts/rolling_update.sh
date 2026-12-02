#!/usr/bin/env bash
# Rolling update "вживую": по очереди переводим app_v1_a, app_v1_b, app_v1_c
# на VERSION=v2, ждём здоровья обновлённой реплики, только потом берёмся за
# следующую. nginx (rolling.conf) всё это время балансирует на все три имени
# сервисов, так что часть трафика в процессе уже идёт на v2, а часть ещё на v1.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$DIR"

healthcheck() {
    docker compose exec -T "$1" python -c \
        "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz', timeout=2)" \
        >/dev/null 2>&1
}

for SERVICE in app_v1_a app_v1_b app_v1_c; do
    echo "=== обновляем $SERVICE на v2 ==="
    cat > "envs/${SERVICE}.env" <<EOF
VERSION=v2
FAULT_RATE=0.2
EXTRA_LATENCY_MS=400
EOF
    docker compose up -d --no-deps "$SERVICE"

    OK=0
    for i in $(seq 1 15); do
        if healthcheck "$SERVICE"; then
            OK=1
            break
        fi
        sleep 1
    done

    if [ "$OK" -eq 1 ]; then
        echo "$SERVICE здоров на новой версии"
    else
        echo "$SERVICE не ответил healthz после обновления - остановитесь и разберитесь, прежде чем продолжать" >&2
        exit 1
    fi
done

echo "rolling update завершён - все три реплики на v2"
