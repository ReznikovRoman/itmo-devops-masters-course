"""Имитация внешнего API оплаты."""
import time

from fastapi import FastAPI, HTTPException

app = FastAPI()
state = {"mode": "off"}  # XXX: off | fail | slow


@app.post("/fault")
def set_fault(payload: dict):
    mode = payload.get("mode", "off")
    if mode not in ("off", "fail", "slow"):
        raise HTTPException(status_code=400, detail="mode must be off, fail or slow")
    state["mode"] = mode
    return {"mode": state["mode"]}


@app.get("/fault")
def get_fault():
    return {"mode": state["mode"]}


@app.post("/charge")
def charge(payload: dict):
    if state["mode"] == "fail":
        raise HTTPException(status_code=500, detail="payment provider down")
    if state["mode"] == "slow":
        time.sleep(3)
    return {"charged": payload.get("amount"), "status": "ok"}
