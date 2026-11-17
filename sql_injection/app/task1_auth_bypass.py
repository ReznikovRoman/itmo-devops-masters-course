"""Задача 1: вход без пароля - конкатенация в WHERE."""
import psycopg2

conn = psycopg2.connect(
    port=5437,
    host="localhost", dbname="sqli_demo", user="user", password="password")
cur = conn.cursor()


def login_vulnerable(username, password):
    query = f"""
        SELECT id, username, is_admin FROM users
        WHERE username = '{username}' AND password = '{password}'
    """
    print("SQL:")
    print(query.strip())
    cur.execute(query)
    return cur.fetchall()


def login_safe(username, password):
    query = "SELECT id, username, is_admin FROM users WHERE username = %s AND password = %s"
    cur.execute(query, (username, password))
    return cur.fetchall()


print("Обычный вход (valid):")
print(login_vulnerable("anna", "anna2023"))

print("\nОбычный вход (invalid):")
print(login_vulnerable("anna", "wrong"))

print("\nАтака: вход без пароля:")
rows = login_vulnerable("admin' --", "anything")
print(rows)

print("\nАтака: вытащить всех пользователей через OR:")
rows = login_vulnerable("x' OR 1=1 --", "anything")
print(rows)

print("\nТа же атака на параметризованном запросе: не срабатывает:")
rows = login_safe("x' OR 1=1 --", "anything")
print(rows)

cur.close()
conn.close()
