#!/usr/bin/env bash
set -euo pipefail

SCENARIO="${1:?usage: set_scenario.sh <rolling|blue|green|canary|shadow>}"
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

case "$SCENARIO" in
  rolling) SRC="$DIR/nginx/rolling.conf" ;;
  blue)    SRC="$DIR/nginx/blue_green_blue.conf" ;;
  green)   SRC="$DIR/nginx/blue_green_green.conf" ;;
  canary)  SRC="$DIR/nginx/canary.conf" ;;
  shadow)  SRC="$DIR/nginx/shadow.conf" ;;
  *) echo "неизвестный сценарий: $SCENARIO" >&2; exit 1 ;;
esac

cp "$SRC" "$DIR/nginx/active.conf"
echo "nginx/active.conf <- $SRC"

if docker compose -f "$DIR/docker-compose.yml" ps nginx >/dev/null 2>&1; then
    docker compose -f "$DIR/docker-compose.yml" exec nginx nginx -s reload
    echo "nginx перезагружен, активный сценарий: $SCENARIO"
else
    echo "nginx ещё не запущен - active.conf подготовлен, запусти docker compose up -d"
fi
