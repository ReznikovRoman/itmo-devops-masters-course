from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.db import get_conn, init_schema
from app.payment import PaymentError, call_payment_api

app = FastAPI()
init_schema()


class OrderIn(BaseModel):
    item: str = Field(min_length=1)
    amount: float = Field(gt=0)


@app.post("/orders")
def create_order(order: OrderIn):
    conn = get_conn()
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO orders (item, amount, status) VALUES (%s, %s, 'pending') RETURNING id",
        (order.item, order.amount),
    )
    order_id = cur.fetchone()[0]

    try:
        call_payment_api(order.amount)
    except PaymentError:
        cur.execute("UPDATE orders SET status = 'failed' WHERE id = %s", (order_id,))
        cur.close()
        conn.close()
        raise HTTPException(status_code=503, detail="payment unavailable, order marked failed")

    cur.execute("UPDATE orders SET status = 'paid' WHERE id = %s", (order_id,))
    cur.close()
    conn.close()
    return {"id": order_id, "status": "paid"}


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, item, amount, status FROM orders WHERE id = %s", (order_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="not found")
    return {"id": row[0], "item": row[1], "amount": float(row[2]), "status": row[3]}
