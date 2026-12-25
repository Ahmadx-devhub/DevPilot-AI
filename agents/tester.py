"""Agent 4: generate test cases and pass them to the optional sandbox."""

import ast
import json
from core.examples import find_example
from core.llm import call_agent
from core.schemas import TestPlan
from prompts.tester_prompt import INSTRUCTION
from tools.test_runner import verify
from tools.syntax_checker import check_syntax


def test(state):
    if state.get("test_plan"):
        # Keep the same test suite during a repair retry.
        plan = TestPlan.model_validate(state["test_plan"])
    elif state["mode"] == "live":
        plan = call_agent(INSTRUCTION, json.dumps({"requirements": state["problem"], "original_code": state["code"], "followup": state.get("followup_context", {})}), TestPlan)
    else:
        example = find_example(state["code"], state["problem"])
        plan = TestPlan(description="Known exercise assertions." if example else "No tests proposed for custom offline code.",
                        code=example["tests"] if example else "", cases=example["cases"] if example else [])
    # A passing script with no assertions is not a meaningful test.
    if plan.code and check_syntax(plan.code)["valid"]:
        if not any(isinstance(node, ast.Assert) for node in ast.walk(ast.parse(plan.code))):
            plan = TestPlan(description="No explicit assertions found; execution skipped.", code="", cases=[])
    result = verify(state["fix"]["code"], plan.code, state["run_tests"])
    return {"test_plan": plan.model_dump(), "test_result": result.model_dump()}
