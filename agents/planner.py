"""Agent 1: turn the requested behavior into a short plan."""

import json
from core.llm import call_agent
from core.schemas import Plan
from prompts.planner_prompt import INSTRUCTION


def plan(state):
    if state["mode"] == "live":
        result = call_agent(INSTRUCTION, json.dumps({"code": state["code"], "problem": state["problem"], "followup": state.get("followup_context", {})}), Plan)
    else:
        result = Plan(objective=state["problem"] or "Review the submitted Python code.",
                      steps=["Parse and inspect Python syntax", "Identify the likely defect",
                             "Propose a minimal repair if the exercise is known", "Prepare and review verification checks"])
    return {"plan": result.model_dump()}
