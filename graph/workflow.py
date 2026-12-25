"""The genuine LangGraph workflow. Each node has one clear responsibility."""

import time
from langgraph.graph import StateGraph, START, END

from core.schemas import DebugRequest
from graph.state import DebugState
from graph import nodes
from graph.edges import next_step
from tools.code_diff import make_diff


def build_graph():
    builder = StateGraph(DebugState)
    builder.add_node("planner", nodes.plan)
    builder.add_node("analyzer", nodes.analyze)
    builder.add_node("fixer", nodes.fix)
    builder.add_node("tester", nodes.test)
    builder.add_node("reviewer", nodes.review)
    builder.add_edge(START, "planner")
    builder.add_edge("planner", "analyzer")
    builder.add_edge("analyzer", "fixer")
    builder.add_edge("fixer", "tester")
    builder.add_edge("tester", "reviewer")
    builder.add_conditional_edges("reviewer", next_step, {"fixer": "fixer", "end": END})
    return builder.compile()


def run_debug(request: DebugRequest, *, followup_context=None):
    """Yield node-completion events; finish with a complete report."""
    if not request.code.strip():
        raise ValueError("Enter Python source code.")
    if request.mode == "live" and not request.consent_cloud:
        raise ValueError("Confirm sending source code to Groq before using live mode.")

    state = request.model_dump(exclude={"consent_cloud"})
    state["attempt"] = 0
    if followup_context:
        state["followup_context"] = followup_context
    trace = []
    started = time.monotonic()

    # No model or external call takes place before this function is invoked.
    graph = build_graph()
    for update in graph.stream(state, stream_mode="updates"):
        for node, values in update.items():
            state.update(values)
            event = {
                "agent": node, "seconds": round(time.monotonic() - started, 2),
                "attempt": state["attempt"],
            }
            if node == "tester":
                event["test_status"] = state["test_result"]["status"]
            trace.append(event)
            yield {"type": "progress", **event}

    # Never label unchanged code as a successful fix.
    result = {**state, "trace": trace,
              "diff": make_diff(state["code"], state["fix"]["code"]),
              "duration": round(time.monotonic() - started, 2)}
    if followup_context:
        result["parent_id"] = followup_context["parent_id"]
    yield {"type": "result", "report": result}
