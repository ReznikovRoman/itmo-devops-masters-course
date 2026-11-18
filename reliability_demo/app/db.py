import time

import psycopg2

from app.config import DATABASE_URL


def get_conn():
    return psycopg2.connect(DATABASE_URL)


def wait_for_db(retries=10, delay=1.0):
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            conn = get_conn()
            conn.close()
            return
        except psycopg2.OperationalError as exc:
            last_exc = exc
            time.sleep(delay)
    raise last_exc


def init_schema():
    wait_for_db()
    conn = get_conn()
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id SERIAL PRIMARY KEY,
            item VARCHAR(100) NOT NULL,
            amount NUMERIC(10, 2) NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'pending',
            created_at TIMESTAMP NOT NULL DEFAULT now()
        );
        """
    )
    cur.close()
    conn.close()
