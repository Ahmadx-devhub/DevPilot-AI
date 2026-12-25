"""Small Pydantic models are the contracts between the five agents."""

from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

from core.config import MAX_CODE


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DebugRequest(Model):
    code: str = Field(min_length=1, max_length=MAX_CODE)
    problem: str = Field(default="", max_length=1200)
    mode: Literal["demo", "live"] = "demo"
    run_tests: bool = False
    consent_cloud: bool = False


class FollowUpRequest(Model):
    instruction: str = Field(default="", max_length=1200)
    run_tests: bool = False
    consent_cloud: bool = False


class Plan(Model):
    objective: str
    steps: list[str] = Field(min_length=1, max_length=5)


class Issue(Model):
    title: str
    explanation: str
    severity: Literal["error", "warning", "info"]
    line: int | None = None


class Analysis(Model):
    summary: str
    issues: list[Issue] = Field(max_length=8)


class Fix(Model):
    code: str = Field(max_length=MAX_CODE)
    explanation: str
    changes: list[str] = Field(max_length=8)


class TestPlan(Model):
    description: str
    code: str = Field(max_length=6000)
    cases: list[str] = Field(max_length=8)


class TestResult(Model):
    status: Literal["passed", "failed", "skipped", "timeout", "unavailable", "error"]
    output: str
    executed: bool = False


class Review(Model):
    verdict: Literal["verified_tests", "needs_revision", "review_required"]
    summary: str
    risks: list[str] = Field(max_length=6)
