import os
import random
import time

from fastapi import FastAPI, Response

VERSION = os.environ.get("VERSION", "v1")
FAULT_RATE = float(os.environ.get("FAULT_RATE", "0"))
EXTRA_LATENCY_MS = int(os.environ.get("EXTRA_LATENCY_MS", "0"))

app = FastAPI()


@app.get("/healthz")
def healthz():
    return {"status": "ok", "version": VERSION}


@app.get("/api/orders")
def get_orders(response: Response):
    if EXTRA_LATENCY_MS:
        time.sleep(EXTRA_LATENCY_MS / 1000)

    response.headers["X-App-Version"] = VERSION

    if random.random() < FAULT_RATE:  # nosec B311
        response.status_code = 500
        return {"error": "internal error", "version": VERSION}

    return {
        "orders": [{"id": 1, "item": "widget"}, {"id": 2, "item": "gadget"}],
        "version": VERSION,
    }
