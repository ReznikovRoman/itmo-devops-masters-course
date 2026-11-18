#!/usr/bin/env bash
# Упрощенный пример incremental backup
# XXX: Это не настоящий WAL-инкремент Postgres -
# для него нужен continuous archiving (pg_basebackup + WAL)
set -euo pipefail
cd "$(dirname "$0")/.."

: "${DATABASE_URL:?нужно задать DATABASE_URL}"

ts_file="backups/.last_backup_ts"
since="1970-01-01 00:00:00"
if [ -f "$ts_file" ]; then
    last_ts=$(cat "$ts_file")
    since=$(date -u -d "${last_ts:0:8} ${last_ts:8:2}:${last_ts:10:2}:${last_ts:12:2}" +"%Y-%m-%d %H:%M:%S")
fi

mkdir -p backups
ts=$(date -u +%Y%m%d%H%M%S)
out="backups/incr_${ts}.csv"

psql "$DATABASE_URL" -c "\copy (SELECT * FROM orders WHERE created_at > '${since}') TO '${out}' CSV HEADER"
echo "$ts" > "$ts_file"

echo "incremental backup since ${since}: $out"
