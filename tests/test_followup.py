"""Follow-up repairs must be real, consented, linked investigations."""

import json
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from core.examples import EXAMPLES
from core.followup import prepare_followup, DEFAULT_INSTRUCTION
from core.schemas import FollowUpRequest, Plan, Analysis, Fix, TestPlan as VerificationPlan, Review


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DEVPILOT_DB", str(tmp_path / "followups.db"))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    return TestClient(app)


def create_session(client):
    example = EXAMPLES["Division by zero"]
    return client.post("/api/debug", json={"code": example["code"], "problem": example["problem"]}).json()


def test_build_followup_keeps_original_requirement(client):
    parent = create_session(client)
    request, context = prepare_followup(parent, FollowUpRequest())
    assert request.code == parent["fix"]["code"]
    assert request.problem == parent["problem"]
    assert request.mode == "live" and not request.consent_cloud
    assert context["parent_id"] == parent["id"]
    assert context["instruction"] == DEFAULT_INSTRUCTION
    assert context["review_notes"] == parent["review"]["risks"]


def test_followup_requires_privacy_consent(client, monkeypatch):
    parent = create_session(client)
    monkeypatch.setenv("GROQ_API_KEY", "fake-key")
    response = client.post(f"/api/sessions/{parent['id']}/followup/stream",
                           json={"instruction": "Preserve return contract."})
    assert response.status_code == 422
    assert len(client.get("/api/sessions").json()) == 1


def test_followup_requires_key_and_known_session(client):
    parent = create_session(client)
    assert client.post(f"/api/sessions/{parent['id']}/followup/stream",
                       json={"consent_cloud": True}).status_code == 422
    assert client.post("/api/sessions/missing/followup/stream",
                       json={"consent_cloud": True}).status_code == 404


def test_followup_stream_runs_real_graph_with_review_context(client, monkeypatch):
    parent = create_session(client)
    monkeypatch.setenv("GROQ_API_KEY", "fake-key")
    received = {}
    def agent(name, output):
        def call(prompt, raw_context, schema):
            received[name] = json.loads(raw_context)
            return output
        return call
    revised = parent["fix"]["code"] + "\n# reviewed\n"
    monkeypatch.setattr("agents.planner.call_agent", agent("planner", Plan(objective="refine", steps=["review"])))
    monkeypatch.setattr("agents.analyzer.call_agent", agent("analyzer", Analysis(summary="Review previous patch", issues=[])))
    monkeypatch.setattr("agents.fixer.call_agent", agent("fixer", Fix(code=revised, explanation="Reviewed", changes=["add review comment"])))
    monkeypatch.setattr("agents.tester.call_agent", agent("tester", VerificationPlan(description="tests", code="from solution import average\nassert average([]) is None", cases=["empty input"])))
    monkeypatch.setattr("agents.reviewer.call_agent", agent("reviewer", Review(verdict="review_required", summary="Manual review", risks=[])))

    response = client.post(f"/api/sessions/{parent['id']}/followup/stream",
                           json={"instruction": "Keep None return value and avoid printing.", "consent_cloud": True})
    assert response.status_code == 200
    events = [json.loads(line) for line in response.text.splitlines()]
    assert [event["agent"] for event in events[:-1]] == ["planner", "analyzer", "fixer", "tester", "reviewer"]
    child = events[-1]["report"]
    assert child["id"] != parent["id"]
    assert child["parent_id"] == parent["id"]
    assert child["code"] == parent["fix"]["code"]
    assert child["problem"] == parent["problem"]
    assert child["fix"]["code"] == revised
    assert child["test_result"]["status"] == "skipped"
    for name, context in received.items():
        followup = context["followup"]
        assert followup["parent_id"] == parent["id"], name
        assert followup["instruction"] == "Keep None return value and avoid printing.", name
        assert followup["review_notes"], name
    assert client.get(f"/api/sessions/{parent['id']}").json() == parent
    history = client.get("/api/sessions").json()
    assert len(history) == 2
    assert next(item for item in history if item["id"] == child["id"])["parent_id"] == parent["id"]
