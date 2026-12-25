"""Only retry when live AI can improve a failed proposal; at most twice."""

from core.config import MAX_ATTEMPTS


def next_step(state):
    if (state["mode"] == "live" and
            state["review"]["verdict"] == "needs_revision" and
            state["attempt"] < MAX_ATTEMPTS):
        return "fixer"
    return "end"
