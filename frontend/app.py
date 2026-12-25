"""Streamlit dashboard. All debugging intelligence stays in the backend."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx
import streamlit as st

from core.examples import EXAMPLES
from frontend.api_client import request, investigate, base_url
from frontend.report import render_report
from frontend.styles import CSS, BRAND, HERO, STEPS

st.set_page_config(page_title="DevPilot AI | Debug workspace", page_icon="🧭", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
S = st.session_state
if "code" not in S:
    sample = EXAMPLES["Division by zero"]
    S.code, S.problem = sample["code"], sample["problem"]


def load_example():
    if S.example != "Custom code":
        sample = EXAMPLES[S.example]
        S.code, S.problem = sample["code"], sample["problem"]
        S.pop("report", None)


def run(payload, path="/api/debug/stream"):
    """Show real streamed progress and return only a completed, saved report."""
    try:
        with st.status("Running agent workflow…", expanded=True) as status:
            result = None
            for event in investigate(payload, path=path):
                if event["type"] == "error":
                    status.update(label="Investigation interrupted", state="error", expanded=True)
                    st.error(event["message"])
                    return None
                if event["type"] == "progress":
                    st.write(f"✓ {event['agent'].title()} completed · {event['seconds']}s")
                elif event["type"] == "result":
                    result = event["report"]
            if result:
                status.update(label="Investigation saved", state="complete", expanded=False)
                return result
            status.update(label="No report returned", state="error")
    except (httpx.HTTPError, RuntimeError, ValueError) as exc:
        st.error("Backend unavailable or request failed. Start the API and check configuration. " +
                 (str(exc) if isinstance(exc, RuntimeError) else ""))
    return None


def show_report(report, state_key, followup_enabled, execution, workspace=True):
    payload = render_report(report, followup_enabled=followup_enabled,
                            execution=execution, workspace=workspace)
    if payload:
        result = run(payload, f"/api/sessions/{report['id']}/followup/stream")
        if result:
            S[state_key] = result
            S.followup_notice = "Follow-up repair saved. The previous investigation is still in Session history."
            st.rerun()


with st.sidebar:
    st.markdown(BRAND, unsafe_allow_html=True)
    page = st.radio("Workspace", ["Debug workspace", "Session history", "How it works"], label_visibility="collapsed")
    st.divider()
    st.caption("ENGINE")
    mode_label = st.radio("AI mode", ["Offline demo", "Live Groq"], key="engine",
                          help="Offline mode repairs only the built-in examples; use Live Groq for custom fixes.")
    live = mode_label == "Live Groq"
    consent = st.checkbox("Allow source code to be sent to Groq", disabled=not live)
    execution = st.checkbox("Run tests in restricted Docker", help="Requires Docker and a locally pulled python:3.12-slim image.")
    if execution:
        st.caption("User-supplied and generated Python may execute in a constrained local container. Review output.")
    st.divider()
    try:
        health = request("/api/health")
        st.success("Backend connected")
        st.caption("Groq " + ("configured" if health["groq_configured"] else "not configured"))
        st.caption("Docker CLI " + ("available" if health["docker_cli_available"] else "not detected"))
    except httpx.HTTPError:
        st.warning("Backend offline")
        health = {}
    st.link_button("Open API documentation ↗", base_url() + "/docs", use_container_width=True)
    st.caption("Local workspace · Python only · v1.1")

can_followup = bool(live and consent and health.get("groq_configured"))

if page == "Debug workspace":
    st.markdown(HERO, unsafe_allow_html=True)
    if S.get("followup_notice"):
        st.success(S.pop("followup_notice"))
    if live:
        st.caption("Live Groq sends source, requirements, repair context and relevant test output to the provider. Never paste secrets.")
    left, right = st.columns([0.86, 1.24], gap="large")
    with left:
        st.markdown('<div class="dp-heading"><b>Source workspace</b><span>Python</span></div>', unsafe_allow_html=True)
        if S.get("editor_notice"):
            st.success(S.pop("editor_notice"))
        with st.container(border=True):
            st.selectbox("Load an example", [*EXAMPLES, "Custom code"], key="example", on_change=load_example)
            st.text_area("Python source", key="code", height=300, max_chars=12000, placeholder="Paste a small Python module…")
            st.text_area("Expected behavior / bug report", key="problem", height=110, max_chars=1200)
            st.caption("Describe the expected result. The more precise the requirement, the better the repair.")
            clicked = st.button("Run investigation →", type="primary", use_container_width=True,
                                disabled=not health or not S.code.strip() or (live and not can_followup))
            if live and not health.get("groq_configured"):
                st.caption("Set GROQ_API_KEY in .env and restart to use Live Groq.")
        st.markdown('<div class="dp-note">The editor is a working copy. DevPilot never changes your original files.</div>', unsafe_allow_html=True)
        if S.get("report") and S.code != S.report["code"]:
            st.caption("The report refers to the saved investigation baseline, which differs from the current editor.")
    with right:
        st.markdown('<div class="dp-heading"><b>Investigation report</b><span>Five agent workflow</span></div>', unsafe_allow_html=True)
        if clicked:
            result = run({"code": S.code, "problem": S.problem, "mode": "live" if live else "demo",
                          "run_tests": execution, "consent_cloud": consent})
            if result:
                S.report = result
        if S.get("report"):
            show_report(S.report, "report", can_followup, execution)
        else:
            display = '<div class="dp-panel"><h3>Ready to investigate</h3><p>Run an exercise or submit a Python snippet to see diagnosis, proposed code, and test results here.</p>'
            for i, (agent, description) in enumerate(STEPS, 1):
                display += f'<div class="dp-step"><div class="num">{i:02}</div><div><b>{agent}</b><small>{description}</small></div></div>'
            st.markdown(display + '</div>', unsafe_allow_html=True)
            st.caption("Static checks are available offline; Docker execution is optional.")

elif page == "Session history":
    st.title("Session history")
    st.caption("Local SQLite records, including original code, proposed patches and follow-up repairs.")
    if S.get("followup_notice"):
        st.success(S.pop("followup_notice"))
    try:
        history = request("/api/sessions")
        if not history:
            st.info("Run an investigation first to create a report.")
        for item in history:
            with st.container(border=True):
                a, b = st.columns([4, 1])
                a.write(item["problem"] or "Python debugging session")
                label = "Follow-up · " if item.get("parent_id") else ""
                a.caption(f"{label}{item['created']} · {item['mode']} · {item['verdict'].replace('_', ' ')}")
                if b.button("Open", key="open-" + item["id"]):
                    S.history_report = request("/api/sessions/" + item["id"])
        if S.get("history_report"):
            show_report(S.history_report, "history_report", can_followup, execution, workspace=False)
            with st.expander("Delete this saved session"):
                confirm = st.checkbox("Delete this local history record", key="confirm-" + S.history_report["id"])
                if st.button("Delete session", disabled=not confirm):
                    request("/api/sessions/" + S.history_report["id"], "DELETE")
                    S.pop("history_report")
                    st.rerun()
    except httpx.HTTPError:
        st.error("Unable to load history. Check the API.")
else:
    st.title("How DevPilot works")
    st.caption("A Python agent workflow with explicit verification and human review.")
    for agent, description in STEPS:
        with st.container(border=True):
            st.subheader(agent)
            st.write(description)
    st.markdown("### Follow-up repair")
    st.write("The proposed code is shown immediately after diagnosis. The Explain fix control shows the Fixer’s reasoning and changes. "
             "If you request a follow-up in Live Groq, the previous proposal, original requirement and reviewer notes start a new LangGraph investigation.")
    st.markdown("### Execution boundaries")
    st.write("Offline mode uses three built-in examples and limited AST checks. Live mode calls Groq once per agent, with up to two repair attempts per investigation. "
             "Local code execution is disabled by default and only uses the constrained Docker runner when enabled. "
             "A passing test process does not establish that a repair is correct or secure.")
