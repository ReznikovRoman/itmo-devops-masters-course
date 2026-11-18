# Запуск окружения:

```
docker compose up -d
pip install -r requirements.txt   # локально, для тестов/линтера/бэкап-скриптов
```

Сервисы: `app` (http://localhost:8000), `payment_mock` (http://localhost:9000), `db` (localhost:5439).
