"""A small on-disk history store. Source code is local, not encrypted."""

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone

from core.config import database_path


@contextmanager
def connect():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    try:
        with db:
            db.execute("""CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY, created TEXT NOT NULL, report TEXT NOT NULL
            )""")
            yield db
    finally:
        db.close()


def save(report):
    sid = uuid.uuid4().hex
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as db:
        db.execute("INSERT INTO sessions VALUES (?, ?, ?)", (sid, created, json.dumps(report)))
    return {"id": sid, "created": created, **report}


def list_sessions():
    with connect() as db:
        rows = db.execute("SELECT id, created, report FROM sessions ORDER BY created DESC LIMIT 50").fetchall()
    return [{"id": sid, "created": created, "problem": json.loads(data)["problem"],
             "verdict": json.loads(data)["review"]["verdict"], "mode": json.loads(data)["mode"],
             "parent_id": json.loads(data).get("parent_id")}
            for sid, created, data in rows]


def get_session(sid):
    with connect() as db:
        row = db.execute("SELECT created, report FROM sessions WHERE id = ?", (sid,)).fetchone()
    return {"id": sid, "created": row[0], **json.loads(row[1])} if row else None


def delete_session(sid):
    with connect() as db:
        return db.execute("DELETE FROM sessions WHERE id = ?", (sid,)).rowcount > 0
