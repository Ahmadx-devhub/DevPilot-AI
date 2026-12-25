"""Agent 2: combine static diagnostics with an optional LLM explanation."""

import json
from core.examples import find_example
from core.llm import call_agent
from core.schemas import Analysis, Issue
from prompts.analyzer_prompt import INSTRUCTION
from tools.code_analyzer import analyze_code


def analyze(state):
    diagnostics = analyze_code(state["code"])
    if state["mode"] == "live":
        result = call_agent(INSTRUCTION, json.dumps({"code": state["code"], "problem": state["problem"],
                                                    "static_diagnostics": diagnostics, "followup": state.get("followup_context", {})}), Analysis)
        if diagnostics:
            # Include instrumented diagnostics, not just the model's opinion.
            found = [issue.model_dump() for issue in result.issues]
            combined = diagnostics + [i for i in found if not any(d["title"] == i["title"] and d["line"] == i["line"] for d in diagnostics)]
            result = Analysis(summary=result.summary, issues=combined[:8])
    else:
        example = find_example(state["code"], state["problem"])
        if example:
            issues = [Issue(title=example["issue"], explanation=example["explanation"], severity="error", line=example["line"])]
            result = Analysis(summary=example["explanation"], issues=issues)
        else:
            result = Analysis(summary="Offline mode runs limited static checks. Choose a sample or enable live AI for custom diagnosis.",
                              issues=diagnostics)
    return {"analysis": result.model_dump()}
