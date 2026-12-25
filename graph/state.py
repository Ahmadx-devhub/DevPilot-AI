"""The shared state passed from node to node by LangGraph."""

from typing import TypedDict


class DebugState(TypedDict, total=False):
    code: str
    problem: str
    mode: str
    run_tests: bool
    attempt: int
    followup_context: dict
    plan: dict
    analysis: dict
    fix: dict
    test_plan: dict
    test_result: dict
    review: dict
