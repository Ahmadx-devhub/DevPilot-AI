"""Build a new repair request from an existing, saved investigation.

The previous proposed code is the new baseline; the original requirement is
kept exactly as written. Reviewer comments are context, not commands.
"""

from core.schemas import DebugRequest, FollowUpRequest

DEFAULT_INSTRUCTION = (
    "Address the actionable reviewer concerns with the smallest safe change. "
    "Preserve the original intended behavior and public function contract. "
    "Avoid unrelated refactoring or side effects."
)


def prepare_followup(parent, body: FollowUpRequest):
    previous = parent.get("followup_context") or {}
    context = {
        "parent_id": parent["id"],
        "instruction": body.instruction.strip() or DEFAULT_INSTRUCTION,
        "previous_instruction": str(previous.get("instruction", ""))[:1200],
        "review_summary": parent["review"]["summary"][:1500],
        "review_notes": [note[:400] for note in parent["review"]["risks"][:6]],
        "previous_test_status": parent["test_result"]["status"],
        "previous_test_output": parent["test_result"]["output"][:2000],
    }
    request = DebugRequest(
        code=parent["fix"]["code"],
        problem=parent["problem"],
        mode="live",
        run_tests=body.run_tests,
        consent_cloud=body.consent_cloud,
    )
    return request, context
