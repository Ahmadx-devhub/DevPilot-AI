import pytest
from core.examples import EXAMPLES
from core.schemas import DebugRequest, TestResult as VerificationResult, Plan, Analysis, Fix, TestPlan as VerificationPlan, Review
from graph.workflow import run_debug
from graph.edges import next_step


@pytest.mark.parametrize("example", EXAMPLES.values())
def test_demo_repair(example):
    events = list(run_debug(DebugRequest(code=example["code"], problem=example["problem"])))
    progress = [e["agent"] for e in events if e["type"] == "progress"]
    assert progress == ["planner", "analyzer", "fixer", "tester", "reviewer"]
    report = events[-1]["report"]
    assert report["fix"]["code"] == example["fixed"]
    assert report["test_result"]["status"] == "skipped"
    assert report["review"]["verdict"] == "review_required"
    assert report["diff"]


def test_arbitrary_offline_code():
    r = list(run_debug(DebugRequest(code="x=1")))[-1]["report"]
    assert r["fix"]["code"] == "x=1" and not r["diff"]
    assert r["review"]["verdict"] == "review_required"


def test_changed_requirement_does_not_canned_fix():
    example = EXAMPLES["Division by zero"]
    r = list(run_debug(DebugRequest(code=example["code"], problem="Return 0 for empty input instead")))[-1]["report"]
    assert not r["diff"]


def test_live_requires_consent():
    with pytest.raises(ValueError, match="Confirm"):
        list(run_debug(DebugRequest(code="x=1", mode="live")))


def test_retry_routing():
    state = {"mode": "live", "attempt": 1, "review": {"verdict": "needs_revision"}}
    assert next_step(state) == "fixer"
    state["attempt"] = 2
    assert next_step(state) == "end"


def test_live_workflow_retries_once_reuses_tests(monkeypatch):
    monkeypatch.setattr("agents.planner.call_agent", lambda *a: Plan(objective="fix", steps=["inspect"]))
    monkeypatch.setattr("agents.analyzer.call_agent", lambda *a: Analysis(summary="issue", issues=[]))
    fixes = iter([Fix(code="x=2", explanation="repair 1", changes=["x"]), Fix(code="x=3", explanation="repair 2", changes=["x"])])
    monkeypatch.setattr("agents.fixer.call_agent", lambda *a: next(fixes))
    calls = []
    def test_plan(*a):
        calls.append(1)
        return VerificationPlan(description="test", code="from solution import x\nassert x==3", cases=["x=3"])
    monkeypatch.setattr("agents.tester.call_agent", test_plan)
    checks = iter([VerificationResult(status="failed", output="assertion", executed=True),
                   VerificationResult(status="passed", output="ok", executed=True)])
    monkeypatch.setattr("agents.tester.verify", lambda *a: next(checks))
    # Model verdict is deliberately wrong; trusted test status controls routing.
    monkeypatch.setattr("agents.reviewer.call_agent", lambda *a: Review(verdict="verified_tests", summary="review", risks=[]))
    report = list(run_debug(DebugRequest(code="x=1", mode="live", consent_cloud=True, run_tests=True)))[-1]["report"]
    assert report["attempt"] == 2
    assert len(calls) == 1
    assert report["review"]["verdict"] == "verified_tests"


def test_docker_unavailable(monkeypatch):
    monkeypatch.setattr("tools.sandbox.available", lambda: False)
    example = EXAMPLES["Division by zero"]
    report = list(run_debug(DebugRequest(code=example["code"], problem=example["problem"], run_tests=True)))[-1]["report"]
    assert report["test_result"]["status"] == "unavailable"
    assert report["review"]["verdict"] == "review_required"
