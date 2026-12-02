# Как использовать на вебинаре

```
docker compose build
docker compose up -d
```

nginx слушает `localhost:8080`. Изначально активен сценарий **rolling**
(`nginx/active.conf` = копия `nginx/rolling.conf`).

Проверка, что всё поднялось:
```
curl localhost:8080/healthz
```

## Переключение сценариев

```
./scripts/set_scenario.sh rolling   # 3 реплики v1, round-robin
./scripts/set_scenario.sh blue      # активна v1 (стабильная)
./scripts/set_scenario.sh green     # активна v2 ("плохой" релиз)
./scripts/set_scenario.sh canary    # 90% v1 / 10% v2
./scripts/set_scenario.sh shadow    # ответ всегда v1, копия запроса тихо уходит в v2
```

Смотреть, кто реально ответил:
```
curl -sD - -o /dev/null localhost:8080/api/orders | grep -i x-app-version
```

или в цикле:
```
while true; do curl -sD - -o /dev/null localhost:8080/api/orders | grep -i x-app-version; sleep 0.5; done
```

## Блок: rolling update вживую

```
./scripts/rolling_update.sh     # по очереди переводит все 3 реплики на v2
./scripts/rolling_rollback.sh   # и обратно на v1
```

## Блок: канарейка пошагово

```
./scripts/canary_shift.sh 1   # 90/10
./scripts/canary_shift.sh 3   # 70/30
./scripts/canary_shift.sh 5   # 50/50
```

## Блок: метрики и бюджет ошибок

После серии запросов (на любом сценарии) собрать SLI из лога nginx:
```
docker compose exec nginx cat /var/log/nginx/access.log > /tmp/access.log
PYTHONPATH=. python3 metrics/collect_sli.py /tmp/access.log
```

Посчитать остаток бюджета ошибок и получить рекомендацию:
```
PYTHONPATH=. python3 -m metrics.error_budget \
    --slo 0.995 --window-days 30 \
    --already-consumed-minutes 50 \
    --new-error-rate 0.2 --new-window-minutes 60
```

Выведет `continue` / `pause` / `rollback` в зависимости от остатка бюджета
