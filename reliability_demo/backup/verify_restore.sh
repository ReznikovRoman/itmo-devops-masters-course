#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

: "${DATABASE_URL:?нужно задать DATABASE_URL}"
: "${RESTORE_DATABASE_URL:?нужно задать RESTORE_DATABASE_URL}"

source_count=$(psql "$DATABASE_URL" -t -c "SELECT count(*) FROM orders;" | tr -d '[:space:]')
restored_count=$(psql "$RESTORE_DATABASE_URL" -t -c "SELECT count(*) FROM orders;" | tr -d '[:space:]')

echo "строк в источнике: $source_count"
echo "строк после восстановления: $restored_count"

if [ "$source_count" = "$restored_count" ]; then
    echo "OK: восстановление проверено"
else
    echo "РАСХОЖДЕНИЕ: восстановление не доказано"
    exit 1
fi
