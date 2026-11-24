import os

import psycopg2

from secrets_demo.hashing import hash_password

HOST = os.environ.get("PGHOST", "localhost")
PORT = os.environ.get("PGPORT", "5432")
DBNAME = os.environ.get("PGDATABASE", "db_security_demo")


def connect_as(user, password):
    return psycopg2.connect(host=HOST, port=PORT, dbname=DBNAME, user=user, password=password)


def try_as_runtime():
    conn = connect_as("app_runtime", "runtime_pw")
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute("INSERT INTO accounts (username, password_hash, email) VALUES (%s, %s, %s)",
                ("anna", hash_password("anna2023"), "anna@example.com"))
    print("app_runtime: INSERT - ok")

    cur.execute("SELECT username FROM accounts")
    print("app_runtime: SELECT - ok,", cur.fetchall())

    try:
        cur.execute("ALTER TABLE accounts ADD COLUMN phone VARCHAR(20)")
        print("app_runtime: ALTER TABLE - НЕОЖИДАННО прошло")
    except psycopg2.errors.InsufficientPrivilege as exc:
        conn.rollback()
        print("app_runtime: ALTER TABLE - заблокировано:", str(exc).strip())

    try:
        cur.execute("DROP TABLE accounts")
        print("app_runtime: DROP TABLE - НЕОЖИДАННО прошло")
    except psycopg2.errors.InsufficientPrivilege as exc:
        conn.rollback()
        print("app_runtime: DROP TABLE - заблокировано:", str(exc).strip())

    cur.close()
    conn.close()


def try_as_migrate():
    conn = connect_as("app_migrate", "migrate_pw")
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("ALTER TABLE accounts ADD COLUMN IF NOT EXISTS phone VARCHAR(20)")
    print("app_migrate: ALTER TABLE - ok (владелец таблицы)")
    cur.close()
    conn.close()


if __name__ == "__main__":
    try_as_runtime()
    try_as_migrate()
