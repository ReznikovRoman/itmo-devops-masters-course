Материалы к вебинару "SQL-инъекции и параметризация запросов".

Поднять окружение:
```shell
docker compose up -d
docker exec -i postgres_sqli_demo psql -U user -d sqli_demo < init.sql
pip install -r requirements.txt
```
