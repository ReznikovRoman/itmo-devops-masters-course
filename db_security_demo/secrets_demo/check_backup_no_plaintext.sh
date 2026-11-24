#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

dump_file="${1:-$(cat backups/.last_backup 2>/dev/null || true)}"
if [ -z "$dump_file" ] || [ ! -f "$dump_file" ]; then
    echo "не найден файл дампа - передайте путь аргументом или сначала запустите backup_full.sh"
    exit 1
fi

bad_rows=$(awk '
    /^COPY (public\.)?accounts /,/^\\\.$/ {
        if ($0 !~ /^COPY/ && $0 !~ /^\\\.$/) {
            split($0, cols, "\t")
            if (cols[3] !~ /^\$2[aby]\$/) print
        }
    }
' "$dump_file")

if [ -n "$bad_rows" ]; then
    echo "НАЙДЕНЫ строки accounts без bcrypt-хеша в password_hash:"
    echo "$bad_rows"
    exit 1
fi

echo "OK: в дампе $dump_file все password_hash похожи на bcrypt (\$2a/\$2b/\$2y\$...), открытого текста нет"
