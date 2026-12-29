"""Branded web app backend for the Goal Tracker agent.

Serves the built React UI (web/dist) and a small REST API over the same
goal_tracker tools used by the ADK agent. No third-party requests; storage is
Google Sheets (or local JSON fallback), LLM calls go through the ADK agent.

Run:
    .\\.venv\\Scripts\\python.exe -m uvicorn web.server:app --host 127.0.0.1 --port 8000
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from goal_tracker import tools  # noqa: E402
from goal_tracker.agent import root_agent  # noqa: E402
from goal_tracker.protocols import RULES_SOURCE  # noqa: E402
from goal_tracker.storage import get_store  # noqa: E402
from goal_tracker.tracker import Tracker  # noqa: E402
from web.preview_data import preview_bootstrap  # noqa: E402

DIST = Path(__file__).resolve().parent / "dist"

app = FastAPI(title="Goal Tracker UI", docs_url=None, redoc_url=None)


class SnapshotStore:
    """One in-memory snapshot for a multi-view read (one Sheets round trip)."""

    def __init__(self, db: dict) -> None:
        self.db = db

    def read(self) -> dict:
        return self.db

    def write(self, db: dict) -> None:
        raise RuntimeError("SnapshotStore is read-only")


def _unwrap(payload: dict) -> dict:
    if not payload.get("ok"):
        raise HTTPException(status_code=400, detail=payload.get("error", "Action failed"))
    return payload["result"]


@app.get("/api/bootstrap")
def bootstrap(preview: bool = False) -> dict:
    if preview:
        return preview_bootstrap()
    store = get_store()
    sheet_title = (
        getattr(getattr(store, "spreadsheet", None), "title", None)
        or "Local JSON"
    )
    db = store.read()
    tracker = Tracker(SnapshotStore(db))
    return {
        "storage": "sheets" if hasattr(store, "spreadsheet") else "json",
        "sheetTitle": sheet_title,
        "sheetId": os.getenv("GOAL_TRACKER_SHEET_ID", "").strip(),
        "dailyPlan": tracker.daily_plan(),
        "weeklyReview": tracker.weekly_review(),
        "goals": tracker.list_goals(status="all"),
        "milestones": db["milestones"],
        "protocols": tracker.protocol_guide(),
        "rules": tracker.rules_guide(),
        "rulesSource": RULES_SOURCE,
    }


@app.get("/api/goals")
def list_goals(status: str = "all", priority: str = "") -> dict:
    return {"goals": _unwrap(tools.list_goals(status=status, priority=priority))}


@app.post("/api/goals")
def add_goal(body: dict) -> dict:
    return {"goal": _unwrap(tools.add_goal(**body))}


@app.get("/api/goals/{goal_id}")
def get_goal(goal_id: str) -> dict:
    return _unwrap(tools.get_goal(goal_id))


@app.patch("/api/goals/{goal_id}")
def update_goal(goal_id: str, body: dict) -> dict:
    return {"goal": _unwrap(tools.update_goal(goal_id, **body))}


@app.post("/api/goals/{goal_id}/complete")
def complete_goal(goal_id: str, body: dict | None = None) -> dict:
    summary = (body or {}).get("outcome_summary", "")
    return {"goal": _unwrap(tools.complete_goal(goal_id, outcome_summary=summary))}


@app.post("/api/goals/{goal_id}/archive")
def archive_goal(goal_id: str) -> dict:
    return {"goal": _unwrap(tools.archive_goal(goal_id))}


@app.post("/api/goals/{goal_id}/milestones")
def add_milestone(goal_id: str, body: dict) -> dict:
    return {"milestone": _unwrap(tools.add_milestone(goal_id, **body))}


@app.patch("/api/milestones/{milestone_id}")
def complete_milestone(milestone_id: str, body: dict) -> dict:
    return {"milestone": _unwrap(tools.complete_milestone(milestone_id, **body))}


@app.delete("/api/milestones/{milestone_id}")
def delete_milestone(milestone_id: str) -> dict:
    return {"milestone": _unwrap(tools.delete_milestone(milestone_id))}


@app.post("/api/checkins")
def log_checkin(body: dict) -> dict:
    return {"checkin": _unwrap(tools.log_checkin(**body))}


@app.get("/api/daily-plan")
def daily_plan(goal_id: str = "", day: str = "") -> dict:
    return _unwrap(tools.daily_plan(goal_id=goal_id, day=day))


@app.get("/api/weekly-review")
def weekly_review(week_start: str = "") -> dict:
    return _unwrap(tools.weekly_review(week_start=week_start))


@app.get("/api/protocols")
def protocols(number: int | None = None) -> dict:
    return {"protocols": _unwrap(tools.protocol_guide(number))}


@app.post("/api/chat")
async def chat(body: dict) -> dict:
    """One turn through the same ADK agent (tool calls write to the Sheet)."""
    message = str(body.get("message", "")).strip()
    if not message:
        raise HTTPException(status_code=400, detail="message is required")
    try:
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService
        from google.genai import types
    except ImportError as exc:
        raise HTTPException(status_code=500, detail=f"ADK runtime missing: {exc}") from exc

    sessions = InMemorySessionService()
    await sessions.create_session(app_name="goal_tracker", user_id="owner", session_id="web")
    runner = Runner(agent=root_agent, app_name="goal_tracker", session_service=sessions)
    parts = []
    try:
        async for event in runner.run_async(
            user_id="owner",
            session_id="web",
            new_message=types.Content(role="user", parts=[types.Part(text=message)]),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                parts.extend(p.text or "" for p in event.content.parts if getattr(p, "text", None))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"reply": "".join(parts).strip()}


if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/{full_path:path}")
def spa(full_path: str):
    candidate = (DIST / full_path).resolve()
    if DIST.exists() and candidate.is_file() and DIST.resolve() in candidate.parents:
        return FileResponse(candidate)
    index = DIST / "index.html"
    if index.exists():
        return FileResponse(index)
    raise HTTPException(status_code=404, detail="Build the frontend first: cd web && npm run build")
