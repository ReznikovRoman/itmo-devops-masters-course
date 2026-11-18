import pydantic
import pytest
from fastapi.testclient import TestClient

from app import main
from app.payment import PaymentError


def test_rejects_non_positive_amount():
    with pytest.raises(pydantic.ValidationError):
        main.OrderIn(item="Кофемолка", amount=0)


def test_rejects_empty_item():
    with pytest.raises(pydantic.ValidationError):
        main.OrderIn(item="", amount=10)


def test_create_order_success(monkeypatch):
    monkeypatch.setattr(main, "call_payment_api", lambda amount: {"status": "ok"})
    client = TestClient(main.app)
    resp = client.post("/orders", json={"item": "Темпер 58мм", "amount": 2290})
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "paid"

    check = client.get(f"/orders/{body['id']}")
    assert check.status_code == 200
    assert check.json()["status"] == "paid"


def test_create_order_marks_failed_when_payment_down(monkeypatch):
    def always_fails(amount):
        raise PaymentError("provider down")

    monkeypatch.setattr(main, "call_payment_api", always_fails)
    client = TestClient(main.app)
    resp = client.post("/orders", json={"item": "Турка", "amount": 1490})
    assert resp.status_code == 503
    assert resp.json()["detail"] == "payment unavailable, order marked failed"
