"""Задача 2: параметр, который не спасает - динамический ORDER BY / имя таблицы."""
import psycopg2

conn = psycopg2.connect(
    port=5437,
    host="localhost", dbname="sqli_demo", user="user", password="password")
cur = conn.cursor()

ALLOWED_SORT_COLUMNS = {"name", "price", "stock"}
ALLOWED_TABLES = {"products", "orders"}

blocked_list = {'drop', ';', '--', 'update', 'create'}


def list_products_vulnerable(sort_column):
    query = f"SELECT id, name, price, stock FROM products ORDER BY {sort_column}"
    cur.execute(query)
    return cur.fetchall()


def list_products_safe(sort_column):
    if sort_column not in ALLOWED_SORT_COLUMNS:
        raise ValueError(f"недопустимая колонка сортировки: {sort_column}")
    query = f"SELECT id, name, price, stock FROM products ORDER BY {sort_column}"
    cur.execute(query)
    return cur.fetchall()


def export_table_vulnerable(table_name):
    query = f"SELECT * FROM {table_name} LIMIT 5"
    print("SQL:")
    print(query)
    cur.execute(query)
    return cur.fetchall()


def export_table_safe(table_name):
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"недопустимая таблица: {table_name}")
    query = f"SELECT * FROM {table_name} LIMIT 5"
    cur.execute(query)
    return cur.fetchall()


print("2.1 Почему тут нельзя просто %s: identifier - не значение:")
try:
    cur.execute("SELECT id, name FROM products ORDER BY %s", ("price",))
    print(cur.fetchall())
except Exception as e:
    print(f"Ошибка: {e}")
    conn.rollback()

print("\n2.2 Обычная сортировка (имя колонки пришло от клиента):")
print(list_products_vulnerable("price"))

print("\n2.2 Атака: подзапрос вместо колонки - булева утечка:")
# Фронт не показывает поле is_admin в сортировке.
# Но колонка сортировки - это выражение, и его можно подставить вместо простого имени.
# Порядок строк зависит от того, TRUE это выражение или FALSE - то есть сам факт перестановки
# строк становится каналом утечки.
leak_query = "(CASE WHEN (SELECT is_admin FROM users WHERE username='admin') THEN price ELSE -price END)"
rows_asc = list_products_vulnerable(leak_query)
print("Порядок id:", [r[0] for r in rows_asc])
print("(дороже -> дешевле: is_admin=TRUE; дешевле -> дороже: is_admin=FALSE)")

print("\n2.3 Атака: имя таблицы для экспорта - та же проблема с другим объектом:")
print(export_table_vulnerable("orders"))
print()
rows = export_table_vulnerable("users")  # экспорт "случайно" открыли для любой таблицы схемы
print(rows)

print("\nЗащита: allow-list - единственный рабочий вариант для идентификаторов:")
for bad in (leak_query, "users; DROP TABLE orders"):
    try:
        list_products_safe(bad)
    except ValueError as e:
        print(f"Отклонено (колонка): {e}")

try:
    export_table_safe("users")
except ValueError as e:
    print(f"Отклонено (таблица): {e}")

print(export_table_safe("products"))

cur.close()
conn.close()
