import json
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from core.examples import EXAMPLES


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DEVPILOT_DB", str(tmp_path / "test.db"))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    return TestClient(app)


def sample():
    ex = EXAMPLES["Off-by-one loop"]
    return {"code": ex["code"], "problem": ex["problem"]}


def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_api_workflow_and_history(client):
    response = client.post("/api/debug", json=sample())
    assert response.status_code == 200
    report = response.json()
    sid = report["id"]
    assert client.get("/api/sessions").json()[0]["id"] == sid
    assert client.get("/api/sessions/" + sid).json()["diff"] == report["diff"]
    assert client.delete("/api/sessions/" + sid).status_code == 200
    assert client.get("/api/sessions/" + sid).status_code == 404


def test_stream_events(client):
    response = client.post("/api/debug/stream", json=sample())
    assert response.status_code == 200
    events = [json.loads(line) for line in response.text.splitlines()]
    assert len(events) == 6
    assert events[-1]["type"] == "result"
    assert events[-1]["report"]["id"]


def test_no_live_without_credentials(client):
    assert client.post("/api/debug", json={**sample(), "mode": "live", "consent_cloud": True}).status_code == 422


def test_no_cloud_without_consent(client):
    assert client.post("/api/debug", json={**sample(), "mode": "live"}).status_code == 422


def test_empty_code(client):
    assert client.post("/api/debug", json={"code": "   "}).status_code == 422


def test_code_length_limit(client):
    assert client.post("/api/debug", json={"code": "x" * 12001}).status_code == 422
