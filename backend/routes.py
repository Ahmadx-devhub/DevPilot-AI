"""REST endpoints: validate, run the agents, and persist the report."""

import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from backend.schemas import DebugRequest, FollowUpRequest
from core.config import groq_key, groq_model
from core.followup import prepare_followup
from core.llm import ProviderError
from core import memory
from graph.workflow import run_debug
from tools.sandbox import available

router = APIRouter(prefix="/api")


@router.get("/health")
def health():
    return {"status": "ok", "groq_configured": bool(groq_key()),
            "model": groq_model(), "docker_cli_available": available()}


def validate(body):
    if not body.code.strip():
        raise HTTPException(422, "Enter Python source code.")
    if body.mode == "live":
        if not body.consent_cloud:
            raise HTTPException(422, "Cloud consent is required.")
        if not groq_key():
            raise HTTPException(422, "Set GROQ_API_KEY or use demo mode.")


def events(body, *, followup_context=None):
    for event in run_debug(body, followup_context=followup_context):
        if event["type"] == "result":
            event["report"] = memory.save(event["report"])
        yield event


def stream_report(body, followup_context=None):
    """Reuse the same streaming transport for new and follow-up repairs."""
    validate(body)

    def lines():
        try:
            for event in events(body, followup_context=followup_context):
                yield json.dumps(event) + "\n"
        except ProviderError as exc:
            yield json.dumps({"type": "error", "message": str(exc)}) + "\n"
        except Exception:
            yield json.dumps({"type": "error", "message": "Investigation interrupted. Check the backend terminal."}) + "\n"

    return StreamingResponse(lines(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


@router.post("/debug")
def debug(body: DebugRequest):
    validate(body)
    try:
        for event in events(body):
            if event["type"] == "result":
                return event["report"]
    except ProviderError as exc:
        raise HTTPException(502, str(exc)) from None


@router.post("/debug/stream")
def debug_stream(body: DebugRequest):
    return stream_report(body)


@router.post("/sessions/{sid}/followup/stream")
def followup_stream(sid: str, body: FollowUpRequest):
    parent = memory.get_session(sid)
    if not parent:
        raise HTTPException(404, "Previous session not found")
    if not parent["fix"]["code"].strip():
        raise HTTPException(422, "Previous proposal contains no code. Start a new investigation.")
    request, context = prepare_followup(parent, body)
    return stream_report(request, context)


@router.get("/sessions")
def sessions():
    return memory.list_sessions()


@router.get("/sessions/{sid}")
def session(sid: str):
    result = memory.get_session(sid)
    if not result:
        raise HTTPException(404, "Session not found")
    return result


@router.delete("/sessions/{sid}")
def delete(sid: str):
    if not memory.delete_session(sid):
        raise HTTPException(404, "Session not found")
    return {"deleted": True}
