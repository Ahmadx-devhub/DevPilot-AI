"""Agent 5: review changes, but derive status from actual checks."""

import json
from core.llm import call_agent
from core.schemas import Review
from prompts.reviewer_prompt import INSTRUCTION


def review(state):
    result = state["test_result"]
    if result["status"] == "passed" and result["executed"]:
        verdict = "verified_tests"
    elif result["status"] in {"failed", "timeout"}:
        verdict = "needs_revision"
    else:
        verdict = "review_required"
    risks = ["Generated assertions are not a proof of correctness. Review the fix before applying it."]
    if state["mode"] == "live":
        note = call_agent(INSTRUCTION, json.dumps({
            "problem": state["problem"], "original_code": state["code"], "fix": state["fix"],
            "followup": state.get("followup_context", {}),
            "test_result": {**result, "output": result["output"][:3000]},
        }), Review)
        summary = note.summary
        risks += note.risks
    elif verdict == "verified_tests":
        summary = "The restricted test process exited successfully. Review the proposed change and test coverage."
    elif verdict == "needs_revision":
        summary = "Verification found a failure or timed out. Review the result."
    else:
        summary = "A repair may be proposed, but tests have not been verified. Review it manually."
    return {"review": Review(verdict=verdict, summary=summary, risks=risks[:6]).model_dump()}
