"""
Basic tests for the Blindfold backend. Run with: pytest test_planner.py
(requires: pip install pytest httpx)
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_plan_accepts_valid_placeholders():
    r = client.post("/api/plan", json={
        "task": "test",
        "fields": [
            {"label": "Full Name", "type": "NAME", "placeholder": "<PII:NAME:1>"},
        ],
    })
    assert r.status_code == 200
    body = r.json()
    assert body["planner_type"] == "local-rule-based"
    assert len(body["actions"]) == 2  # 1 fill + 1 submit click


def test_plan_rejects_raw_looking_value():
    r = client.post("/api/plan", json={
        "task": "test",
        "fields": [
            {"label": "Aadhaar", "type": "AADHAAR", "placeholder": "421877349011"},
        ],
    })
    assert r.status_code == 400


def test_kill_switch_blocks_further_plans():
    start = client.post("/api/session/start")
    sid = start.json()["session_id"]

    kill = client.post(f"/api/session/{sid}/kill")
    assert kill.status_code == 200
    assert kill.json()["status"] == "halted"

    r = client.post("/api/plan", json={
        "task": "test",
        "session_id": sid,
        "fields": [{"label": "Full Name", "type": "NAME", "placeholder": "<PII:NAME:1>"}],
    })
    assert r.status_code == 409
