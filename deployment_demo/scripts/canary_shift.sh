#!/usr/bin/env bash
# Плавно увеличить долю канареечного трафика на v2.
# usage: canary_shift.sh <вес v2 из 10> , например "canary_shift.sh 3" даёт 70/30.
set -euo pipefail

V2_WEIGHT="${1:?usage: canary_shift.sh <вес v2, целое от 1 до 9>}"
V1_WEIGHT=$((10 - V2_WEIGHT))

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cat > "$DIR/nginx/canary.conf" <<EOF
upstream backend_canary {
    server app_v1_a:8000 weight=${V1_WEIGHT};
    server app_v2:8000 weight=${V2_WEIGHT};
}

server {
    listen 80;
    access_log /var/log/nginx/access.log sli;

    location / {
        proxy_pass http://backend_canary;
    }
}
EOF

echo "canary.conf обновлён: v1=${V1_WEIGHT} v2=${V2_WEIGHT}"

cp "$DIR/nginx/canary.conf" "$DIR/nginx/active.conf"
if docker compose -f "$DIR/docker-compose.yml" ps nginx >/dev/null 2>&1; then
    docker compose -f "$DIR/docker-compose.yml" exec nginx nginx -s reload
    echo "nginx перезагружен с новыми весами"
fi
