"""Re-export the request contract for the HTTP API."""

from core.schemas import DebugRequest, FollowUpRequest

__all__ = ["DebugRequest", "FollowUpRequest"]
