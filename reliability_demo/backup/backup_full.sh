#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

: "${DATABASE_URL:?нужно задать DATABASE_URL}"

mkdir -p backups
ts=$(date -u +%Y%m%d%H%M%S)
out="backups/full_${ts}.sql"

pg_dump "$DATABASE_URL" -f "$out"
echo "$ts" > backups/.last_backup_ts

echo "full backup: $out"
