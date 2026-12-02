import importlib

from fastapi.testclient import TestClient


def _fresh_app(monkeypatch, **env):
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    import app.main as main_module
    importlib.reload(main_module)
    return TestClient(main_module.app)


def test_healthz_reports_version(monkeypatch):
    client = _fresh_app(monkeypatch, VERSION="v1", FAULT_RATE="0", EXTRA_LATENCY_MS="0")
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "version": "v1"}


def test_orders_ok_without_faults(monkeypatch):
    client = _fresh_app(monkeypatch, VERSION="v1", FAULT_RATE="0", EXTRA_LATENCY_MS="0")
    resp = client.get("/api/orders")
    assert resp.status_code == 200
    assert resp.headers["X-App-Version"] == "v1"
    assert resp.json()["version"] == "v1"


def test_orders_always_fails_with_fault_rate_1(monkeypatch):
    client = _fresh_app(monkeypatch, VERSION="v2", FAULT_RATE="1", EXTRA_LATENCY_MS="0")
    resp = client.get("/api/orders")
    assert resp.status_code == 500
    assert resp.json()["version"] == "v2"
