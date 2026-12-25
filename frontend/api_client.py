"""Tiny HTTP client used by the Streamlit interface."""

import json
import os
import httpx

from core.config import ROOT  # Loads .env once.


def base_url():
    return os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")


def request(path, method="GET"):
    with httpx.Client(timeout=5, trust_env=False) as client:
        response = client.request(method, base_url() + path)
        response.raise_for_status()
        return response.json()


def investigate(payload, path="/api/debug/stream"):
    with httpx.Client(timeout=httpx.Timeout(90, connect=5), trust_env=False) as client:
        with client.stream("POST", base_url() + path, json=payload) as response:
            if not response.is_success:
                response.read()
                try:
                    message = response.json().get("detail", "Invalid request")
                except ValueError:
                    message = "Backend returned an unexpected response."
                raise RuntimeError(str(message))
            for line in response.iter_lines():
                if line:
                    yield json.loads(line)
