"""Local-first FastAPI server; do not expose this unauthenticated API publicly."""

from fastapi import FastAPI
from backend.routes import router

app = FastAPI(title="DevPilot AI", version="1.1.0",
              description="Inspect Python source, propose changes, and review sandbox test results.")
app.include_router(router)


@app.get("/")
def index():
    return {"name": "DevPilot AI", "docs": "/docs", "health": "/api/health"}
