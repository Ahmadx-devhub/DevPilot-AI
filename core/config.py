"""All settings live here. No secrets are included in the repository."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

MAX_CODE = 12_000
MAX_ATTEMPTS = 2
SANDBOX_IMAGE = "python:3.12-slim"


def groq_key():
    return os.getenv("GROQ_API_KEY", "").strip()


def groq_model():
    return os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def database_path():
    path = Path(os.getenv("DEVPILOT_DB", "data/devpilot.db"))
    return path if path.is_absolute() else ROOT / path
