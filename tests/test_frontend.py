"""Exercise the direct code panel, editor loading and follow-up buttons."""

from pathlib import Path
from streamlit.testing.v1 import AppTest
from core.schemas import DebugRequest
from core.examples import EXAMPLES
from graph.workflow import run_debug

ROOT = Path(__file__).resolve().parents[1]


def fake_transport(monkeypatch, configured=False):
    calls = []
    monkeypatch.setattr("frontend.api_client.request", lambda path, method="GET": {
        "status": "ok", "groq_configured": configured, "docker_cli_available": False
    } if path.endswith("health") else [])
    def send(payload, path="/api/debug/stream"):
        calls.append((payload, path))
        if path == "/api/debug/stream":
            for event in run_debug(DebugRequest(**{**payload, "mode": "demo"})):
                if event["type"] == "result":
                    event["report"]["id"] = "original-session"
                yield event
        else:
            sample = EXAMPLES["Division by zero"]
            report = list(run_debug(DebugRequest(code=sample["code"], problem=sample["problem"])))[-1]["report"]
            report.update({"id": "refined-session", "parent_id": "original-session",
                           "followup_context": {"instruction": payload["instruction"]}})
            yield {"type": "result", "report": report}
    monkeypatch.setattr("frontend.api_client.investigate", send)
    return calls


def get_button(at, text):
    return next(button for button in at.button if text in button.label)


def test_streamlit_demo_direct_code(monkeypatch):
    fake_transport(monkeypatch)
    at = AppTest.from_file(str(ROOT / "frontend/app.py"), default_timeout=20).run()
    assert not at.exception
    get_button(at, "Run investigation").click().run()
    assert not at.exception
    assert any("Manual review required" in element.value for element in at.warning)
    assert any("Empty input causes division by zero" in element.value for element in at.text)
    # The first code block is the repair, without navigating to the diff tab.
    fixed = at.session_state["report"]["fix"]["code"]
    assert at.get("code")[0].value.rstrip() == fixed.rstrip()
    assert any("Proposed corrected code" in element.value for element in at.markdown)
    assert any(e.label == "Explain fix" for e in at.expander)
    assert get_button(at, "Generate follow-up fix").disabled


def test_load_proposal_into_editor(monkeypatch):
    fake_transport(monkeypatch)
    at = AppTest.from_file(str(ROOT / "frontend/app.py"), default_timeout=20).run()
    get_button(at, "Run investigation").click().run()
    original = at.session_state["report"]["code"]
    fixed = at.session_state["report"]["fix"]["code"]
    get_button(at, "Load into editor").click().run()
    assert not at.exception
    assert at.session_state["code"] == fixed
    assert at.session_state["report"]["code"] == original
    assert at.session_state["example"] == "Custom code"


def test_followup_button_uses_previous_report(monkeypatch):
    calls = fake_transport(monkeypatch, configured=True)
    at = AppTest.from_file(str(ROOT / "frontend/app.py"), default_timeout=20).run()
    get_button(at, "Run investigation").click().run()
    next(r for r in at.radio if r.label == "AI mode").set_value("Live Groq").run()
    next(c for c in at.checkbox if "Allow source code" in c.label).check().run()
    next(t for t in at.text_area if t.label == "Refinement instruction").set_value("Preserve return types.").run()
    assert not get_button(at, "Generate follow-up fix").disabled
    get_button(at, "Generate follow-up fix").click().run()
    assert not at.exception
    assert calls[-1][1] == "/api/sessions/original-session/followup/stream"
    assert calls[-1][0]["instruction"] == "Preserve return types."
    assert calls[-1][0]["consent_cloud"] is True
    assert at.session_state["report"]["id"] == "refined-session"
