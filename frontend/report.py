"""Display a complete investigation with the proposed code visible immediately."""

import json
import streamlit as st

from core.followup import DEFAULT_INSTRUCTION


def use_in_editor(report):
    """A deliberate user action; never overwrites a file on disk."""
    st.session_state.code = report["fix"]["code"]
    st.session_state.problem = report["problem"]
    st.session_state.example = "Custom code"
    st.session_state.editor_notice = "Proposal loaded into the editor. Your original file is unchanged."


def status_banner(report):
    verdict = report["review"]["verdict"]
    if verdict == "verified_tests":
        st.success("Test process passed · Review the repair before applying it.")
    elif verdict == "needs_revision":
        st.error("Verification needs attention · Consider a follow-up repair.")
    else:
        st.warning("Manual review required · Tests not verified.")


def render_report(report, *, followup_enabled=False, execution=False, workspace=True):
    """Render the report and return a follow-up request only when clicked."""
    key = ("workspace-" if workspace else "history-") + report.get("id", "preview")
    followup = None
    result = report["test_result"]
    review = report["review"]
    fixed = report["fix"]["code"]
    changed = bool(report["diff"])

    status_banner(report)
    if report.get("parent_id"):
        st.caption("Follow-up repair · Compared with the previous proposed code. Earlier reports remain in Session history.")
    a, b, c = st.columns(3)
    a.metric("Issues", len(report["analysis"]["issues"]))
    b.metric("Attempts", report["attempt"])
    c.metric("Time", f"{report['duration']:.2f}s")

    # Main result. No tab selection is needed to see the proposed code.
    st.markdown("#### Diagnosis")
    st.write(report["analysis"]["summary"])
    for issue in report["analysis"]["issues"]:
        with st.container(border=True):
            st.text(issue["title"])
            severity = issue["severity"].upper()
            line = f"Line {issue['line']}" if issue["line"] is not None else "General"
            st.caption(f"{severity} · {line}")
            st.write(issue["explanation"])
    if not report["analysis"]["issues"]:
        st.caption("No specific issue was reported. Review the diagnosis and verification.")

    with st.container(border=True):
        title = "Proposed corrected code" if changed else "Source code · No change proposed"
        st.markdown("#### " + title)
        if changed:
            st.caption("Python · Proposed patch, not automatically applied")
        else:
            st.info("No change was generated. Try Live Groq for custom code, or refine the request.")
        # Streamlit's syntax-highlighted code block includes a real clipboard
        # copy control; no separate JavaScript or clipboard plugin is required.
        st.code(fixed, language="python", line_numbers=True)
        st.caption("Copy code using the clipboard icon at the upper-right of the code block.")
        if changed:
            a, b = st.columns(2)
            a.download_button("Download Python", fixed, "proposed.py", "text/x-python",
                              key="download-code-" + key, use_container_width=True, on_click="ignore")
            if workspace:
                b.button("Load into editor", key="load-" + key, use_container_width=True,
                         on_click=use_in_editor, args=(report,))
        with st.expander("Explain fix", expanded=False):
            st.write(report["fix"]["explanation"])
            if report["fix"]["changes"]:
                st.markdown("**What changed**")
                for change in report["fix"]["changes"]:
                    st.write("• " + change)
            else:
                st.caption("No code changes to explain.")

    # The next action stays next to the repair, not buried in a separate tab.
    with st.container(border=True):
        st.markdown("#### Suggested follow-up fix")
        st.write(review["summary"])
        if review["risks"]:
            with st.expander("Reviewer notes", expanded=False):
                for risk in review["risks"]:
                    st.write("• " + risk)
        instruction = st.text_area(
            "Refinement instruction",
            value=DEFAULT_INSTRUCTION,
            max_chars=1200,
            height=105,
            key="refine-" + key,
            help="Editing this is optional. Reviewer feedback and the original expected behavior are included automatically.",
        )
        enabled = bool(followup_enabled and report.get("id") and fixed.strip())
        if not enabled:
            st.caption("For a new AI repair, select Live Groq, configure your API key, and approve source-code sharing in the sidebar.")
        if st.button("Generate follow-up fix", key="followup-" + key, type="primary",
                     use_container_width=True, disabled=not enabled):
            followup = {"instruction": instruction, "run_tests": execution, "consent_cloud": True}
        st.caption("Creates a separate investigation from this proposal. It does not overwrite your original or prior report.")

    # Secondary inspection tools are still available.
    diff, testing, trace = st.tabs(["Code diff", "Tests", "Agent trace"])
    with diff:
        if changed:
            st.code(report["diff"], language="diff")
        else:
            st.caption("Original and proposed code are identical.")
        with st.expander("Baseline source"):
            st.code(report["code"], language="python", line_numbers=True)

    with testing:
        st.markdown("**Test status:** " + result["status"].replace("_", " ").title())
        st.write(result["output"])
        st.caption("Executed inside Docker" if result["executed"] else "No user code was executed.")
        for case in report["test_plan"]["cases"]:
            st.write("• " + case)
        if report["test_plan"]["code"]:
            st.code(report["test_plan"]["code"], language="python", line_numbers=True)
        if result["status"] == "skipped":
            st.caption("Enable restricted Docker testing in the sidebar before generating another report.")

    with trace:
        if report.get("followup_context"):
            st.caption("Requested refinement")
            st.write(report["followup_context"]["instruction"])
        for event in report["trace"]:
            st.write(f"✓ {event['agent'].title()} · Attempt {event['attempt']} · {event['seconds']}s")
        st.markdown("##### Plan")
        for step in report["plan"]["steps"]:
            st.write("• " + step)
        st.download_button("Export report (JSON)", json.dumps(report, indent=2),
                           "devpilot-report.json", mime="application/json",
                           key="report-" + key, use_container_width=True, on_click="ignore")

    return followup
