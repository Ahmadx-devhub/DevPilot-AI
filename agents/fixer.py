"""Agent 3: create a proposed repair without writing to the user's files."""

import json
from core.examples import find_example
from core.llm import call_agent
from core.schemas import Fix
from prompts.fixer_prompt import INSTRUCTION


def fix(state):
    if state["mode"] == "live":
        context = {
            "original_code": state["code"],
            "problem": state["problem"],
            "analysis": state["analysis"],
            "followup": state.get("followup_context", {}),
            "previous_fix": state.get("fix", {}),
            "previous_test": {**state.get("test_result", {}), "output": state.get("test_result", {}).get("output", "")[:3000]},
        }
        result = call_agent(INSTRUCTION, json.dumps(context), Fix)
    else:
        example = find_example(state["code"], state["problem"])
        result = Fix(
            code=example["fixed"] if example else state["code"],
            explanation=example["explanation"] if example else "No repair was generated: offline mode only repairs the three exact examples.",
            changes=example["changes"] if example else [],
        )
    return {"fix": result.model_dump(), "attempt": state.get("attempt", 0) + 1}
