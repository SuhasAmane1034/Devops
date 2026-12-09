"""SQLite database models and CRUD helpers for DevOpsHub tasks."""

from datetime import datetime, timezone
import os
import sqlite3
from flask import current_app, g

VALID_STATUSES = ("Pending", "In Progress", "Completed")
VALID_PRIORITIES = ("Low", "Medium", "High")

SEED_TASKS = [
    (
        "Set up GitHub Actions CI/CD",
        "Run flake8, pytest, Docker build, and Trivy scan",
        "Completed",
        "High",
    ),
    (
        "Configure Jenkinsfile pipeline",
        "Connect GitHub webhook to 8-stage Jenkins build",
        "In Progress",
        "High",
    ),
    (
        "Containerize app with Gunicorn",
        "Use python:3.12-slim and non-root user",
        "Completed",
        "Medium",
    ),
    (
        "Review Docker Compose health check",
        "Verify SQLite volume persistence across restarts",
        "Pending",
        "Medium",
    ),
]


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_db():
    """Return a request-scoped SQLite connection."""
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        if os.path.dirname(db_path):
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


def close_db(_err=None):
    """Close the SQLite connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(seed=False):
    """Initialize the tasks table and optionally insert sample tasks."""
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Pending'
                CHECK (status IN ('Pending', 'In Progress', 'Completed')),
            priority TEXT NOT NULL DEFAULT 'Medium'
                CHECK (priority IN ('Low', 'Medium', 'High')),
            created_at TEXT NOT NULL
        )
        """
    )
    db.commit()

    if seed and db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0:
        now = _now()
        db.executemany(
            "INSERT INTO tasks (title, description, status, priority, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            [(t, d, s, p, now) for t, d, s, p in SEED_TASKS],
        )
        db.commit()


def validate_payload(payload, partial=False):
    """Validate JSON request payload for creating or updating a task."""
    if not isinstance(payload, dict):
        return None, "Request body must be JSON."

    data = {}
    if "title" in payload or not partial:
        title = payload.get("title")
        if not isinstance(title, str) or not title.strip():
            return None, "Title is required."
        if len(title.strip()) > 120:
            return None, "Title must be 120 characters or fewer."
        data["title"] = title.strip()

    if "description" in payload or not partial:
        desc = payload.get("description") or ""
        if not isinstance(desc, str):
            return None, "Description must be text."
        data["description"] = desc.strip()[:500]

    if "status" in payload or not partial:
        status = payload.get("status", "Pending")
        if status not in VALID_STATUSES:
            return None, f"Invalid status. Use: {', '.join(VALID_STATUSES)}."
        data["status"] = status

    if "priority" in payload or not partial:
        priority = payload.get("priority", "Medium")
        if priority not in VALID_PRIORITIES:
            return None, f"Invalid priority. Use: {', '.join(VALID_PRIORITIES)}."
        data["priority"] = priority

    if partial and not data:
        return None, "Provide at least one field to update."
    return data, None


def list_tasks(search="", status="", priority=""):
    """Return tasks filtered by search text, status, or priority."""
    clauses, params = [], []
    if search.strip():
        like = f"%{search.strip()}%"
        clauses.append("(title LIKE ? OR description LIKE ?)")
        params.extend([like, like])
    if status and status != "All":
        clauses.append("status = ?")
        params.append(status)
    if priority and priority != "All":
        clauses.append("priority = ?")
        params.append(priority)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = get_db().execute(f"SELECT * FROM tasks {where} ORDER BY id DESC", params).fetchall()
    return [dict(r) for r in rows]


def get_task(task_id):
    """Fetch a single task by ID."""
    row = get_db().execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return dict(row) if row else None


def create_task(data):
    """Create a new task and return it."""
    db = get_db()
    cur = db.execute(
        "INSERT INTO tasks (title, description, status, priority, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (data["title"], data["description"], data["status"], data["priority"], _now()),
    )
    db.commit()
    return get_task(cur.lastrowid)


def update_task(task_id, data):
    """Update task fields by ID."""
    if not get_task(task_id):
        return None
    sets = ", ".join(f"{k} = ?" for k in data)
    db = get_db()
    db.execute(f"UPDATE tasks SET {sets} WHERE id = ?", list(data.values()) + [task_id])
    db.commit()
    return get_task(task_id)


def delete_task(task_id):
    """Delete a task by ID. Returns True if deleted."""
    db = get_db()
    cur = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return cur.rowcount > 0


def get_stats():
    """Return task counts by status."""
    rows = get_db().execute("SELECT status, COUNT(*) AS cnt FROM tasks GROUP BY status").fetchall()
    counts = {s: 0 for s in VALID_STATUSES}
    for r in rows:
        counts[r["status"]] = r["cnt"]
    total = sum(counts.values())
    return {
        "total": total,
        "pending": counts["Pending"],
        "in_progress": counts["In Progress"],
        "completed": counts["Completed"],
    }


def check_db():
    """Verify SQLite database is reachable."""
    try:
        get_db().execute("SELECT 1").fetchone()
        return True
    except sqlite3.Error:
        return False
