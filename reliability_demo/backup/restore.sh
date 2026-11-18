#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

: "${RESTORE_DATABASE_URL:?нужно задать RESTORE_DATABASE_URL (база для проверки восстановления)}"

full=$(ls -1 backups/full_*.sql 2>/dev/null | sort | tail -n1)
if [ -z "$full" ]; then
    echo "нет ни одного full-бэкапа в backups/"
    exit 1
fi
full_ts=$(basename "$full" | sed 's/full_//; s/\.sql//')

echo "восстанавливаю $full ..."
psql "$RESTORE_DATABASE_URL" -f "$full"

for incr in $(ls -1 backups/incr_*.csv 2>/dev/null | sort); do
    incr_ts=$(basename "$incr" | sed 's/incr_//; s/\.csv//')
    if [ "$incr_ts" -gt "$full_ts" ]; then
        echo "применяю $incr ..."
        psql "$RESTORE_DATABASE_URL" -c "\copy orders FROM '${incr}' CSV HEADER"
    fi
done

echo "восстановление завершено, запустите verify_restore.sh"
