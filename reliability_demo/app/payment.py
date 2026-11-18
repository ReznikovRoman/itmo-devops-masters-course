import time

import requests

from app.config import PAYMENT_API_URL


class PaymentError(Exception):
    pass


def call_payment_api(amount, retries=3, backoff=0.3):
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            resp = requests.post(PAYMENT_API_URL, json={"amount": amount}, timeout=2)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as exc:
            last_exc = exc
            time.sleep(backoff * attempt)
    raise PaymentError(f"payment API unavailable after {retries} attempts: {last_exc}")
