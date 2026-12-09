"""Database models and persistence helpers for DevOpsHub tasks."""

from datetime import datetime, timezone
import os
import sqlite3
from typing import Any, Dict, List, Optional

from flask import current_app, g

VALID_STATUSES = ("Pending", "In Progress", "Completed")
VALID_PRIORITIES = ("Low", "Medium", "High", "Critical")
VALID_CATEGORIES = (
    "CI/CD",
    "Infrastructure",
    "Security",
    "Testing",
    "Documentation",
    "General",
)

SEED_TASKS = [
    {
        "title": "Configure GitHub Actions CI/CD workflow",
        "description": (
            "Automate flake8 linting, pytest suite, Docker image build, "
            "Trivy vulnerability scan, and Docker Hub push on main."
        ),
        "status": "Completed",
        "priority": "High",
        "category": "CI/CD",
        "assignee": "Platform Team",
    },
    {
        "title": "Harden production Dockerfile with non-root user",
        "description": (
            "Use python:3.12-slim base image, multi-layer caching, Gunicorn WSGI, "
            "and dedicated appuser account."
        ),
        "status": "Completed",
        "priority": "Critical",
        "category": "Infrastructure",
        "assignee": "SRE Lead",
    },
    {
        "title": "Integrate Trivy container image security scan",
        "description": (
            "Scan built container images for HIGH and CRITICAL CVEs in both "
            "GitHub Actions and Jenkins pipelines."
        ),
        "status": "In Progress",
        "priority": "Critical",
        "category": "Security",
        "assignee": "SecOps",
    },
    {
        "title": "Configure Jenkins GitHub webhook trigger",
        "description": (
            "Connect GitHub repository push events to Jenkins declarative "
            "pipeline via webhook and credential bindings."
        ),
        "status": "In Progress",
        "priority": "High",
        "category": "CI/CD",
        "assignee": "DevOps Engineer",
    },
    {
        "title": "Expand Pytest API regression coverage",
        "description": (
            "Verify CRUD endpoints, status transitions, invalid payload "
            "handling, and /api/health probe responses."
        ),
        "status": "Completed",
        "priority": "Medium",
        "category": "Testing",
        "assignee": "QA Automation",
    },
    {
        "title": "Prepare technical interview architecture walkthrough",
        "description": (
            "Document Mermaid CI/CD diagrams and talking points comparing "
            "GitHub Actions and Jenkins workflows."
        ),
        "status": "Pending",
        "priority": "Medium",
        "category": "Documentation",
        "assignee": "DevOps Engineer",
    },
]


def _utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp string without microseconds."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_db() -> sqlite3.Connection:
    """Return a request-scoped SQLite connection."""
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def close_db(_error: Optional[BaseException] = None) -> None:
    """Close the request-scoped SQLite connection if open."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(seed: bool = False) -> None:
    """Create the tasks table if absent and optionally seed initial tasks."""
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
                CHECK (priority IN ('Low', 'Medium', 'High', 'Critical')),
            category TEXT NOT NULL DEFAULT 'General',
            assignee TEXT NOT NULL DEFAULT 'Unassigned',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    db.commit()

    if seed:
        existing_count = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if existing_count == 0:
            now = _utc_now_iso()
            db.executemany(
                """
                INSERT INTO tasks (
                    title, description, status, priority, category,
                    assignee, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        item["title"],
                        item["description"],
                        item["status"],
                        item["priority"],
                        item["category"],
                        item["assignee"],
                        now,
                        now,
                    )
                    for item in SEED_TASKS
                ],
            )
            db.commit()


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """Serialize a sqlite3.Row into a plain dictionary."""
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "status": row["status"],
        "priority": row["priority"],
        "category": row["category"],
        "assignee": row["assignee"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def validate_task_payload(
    payload: Any,
    partial: bool = False,
) -> tuple[Optional[Dict[str, str]], Optional[str]]:
    """Validate incoming JSON payload for creating or updating a task."""
    if not isinstance(payload, dict):
        return None, "Request body must be a valid JSON object."

    cleaned: Dict[str, str] = {}

    if "title" in payload or not partial:
        raw_title = payload.get("title")
        if not isinstance(raw_title, str) or not raw_title.strip():
            return None, "Task title is required and must be a non-empty string."
        title = raw_title.strip()
        if len(title) > 150:
            return None, "Task title must be 150 characters or fewer."
        cleaned["title"] = title

    if "description" in payload or not partial:
        raw_desc = payload.get("description", "")
        if raw_desc is None:
            raw_desc = ""
        if not isinstance(raw_desc, str):
            return None, "Task description must be a string."
        desc = raw_desc.strip()
        if len(desc) > 1000:
            return None, "Task description must be 1000 characters or fewer."
        cleaned["description"] = desc

    if "status" in payload or not partial:
        status = payload.get("status", "Pending")
        if not isinstance(status, str) or status not in VALID_STATUSES:
            allowed = ", ".join(VALID_STATUSES)
            return None, f"Invalid status. Allowed values: {allowed}."
        cleaned["status"] = status

    if "priority" in payload or not partial:
        priority = payload.get("priority", "Medium")
        if not isinstance(priority, str) or priority not in VALID_PRIORITIES:
            allowed = ", ".join(VALID_PRIORITIES)
            return None, f"Invalid priority. Allowed values: {allowed}."
        cleaned["priority"] = priority

    if "category" in payload or not partial:
        raw_cat = payload.get("category", "General")
        if not isinstance(raw_cat, str) or not raw_cat.strip():
            return None, "Category must be a non-empty string."
        category = raw_cat.strip()
        if category not in VALID_CATEGORIES:
            allowed = ", ".join(VALID_CATEGORIES)
            return None, f"Invalid category. Allowed values: {allowed}."
        cleaned["category"] = category

    if "assignee" in payload or not partial:
        raw_assignee = payload.get("assignee", "Unassigned")
        if raw_assignee is None:
            raw_assignee = "Unassigned"
        if not isinstance(raw_assignee, str):
            return None, "Assignee must be a string."
        assignee = raw_assignee.strip() or "Unassigned"
        if len(assignee) > 80:
            return None, "Assignee must be 80 characters or fewer."
        cleaned["assignee"] = assignee

    if partial and not cleaned:
        return None, "At least one valid updatable field must be provided."

    return cleaned, None


def list_tasks(
    search: str = "",
    status: str = "",
    priority: str = "",
    category: str = "",
) -> List[Dict[str, Any]]:
    """Return tasks matching optional search and filter criteria."""
    clauses: List[str] = []
    params: List[str] = []

    if search.strip():
        pattern = f"%{search.strip()}%"
        clauses.append(
            "(title LIKE ? OR description LIKE ? OR assignee LIKE ? OR category LIKE ?)"
        )
        params.extend([pattern, pattern, pattern, pattern])

    if status and status != "All":
        clauses.append("status = ?")
        params.append(status)

    if priority and priority != "All":
        clauses.append("priority = ?")
        params.append(priority)

    if category and category != "All":
        clauses.append("category = ?")
        params.append(category)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"SELECT * FROM tasks {where_sql} ORDER BY id DESC"
    rows = get_db().execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]


def get_task(task_id: int) -> Optional[Dict[str, Any]]:
    """Fetch a single task by ID, or return None."""
    row = get_db().execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return _row_to_dict(row) if row else None


def create_task(data: Dict[str, str]) -> Dict[str, Any]:
    """Insert a validated task record and return the created row."""
    now = _utc_now_iso()
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO tasks (
            title, description, status, priority, category,
            assignee, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["title"],
            data["description"],
            data["status"],
            data["priority"],
            data["category"],
            data["assignee"],
            now,
            now,
        ),
    )
    db.commit()
    created = get_task(int(cursor.lastrowid))
    assert created is not None
    return created


def update_task(task_id: int, data: Dict[str, str]) -> Optional[Dict[str, Any]]:
    """Update an existing task by ID and return the updated row, or None if missing."""
    existing = get_task(task_id)
    if existing is None:
        return None

    now = _utc_now_iso()
    assignments = ", ".join(f"{col} = ?" for col in data.keys())
    params = list(data.values()) + [now, task_id]

    db = get_db()
    db.execute(
        f"UPDATE tasks SET {assignments}, updated_at = ? WHERE id = ?",
        params,
    )
    db.commit()
    return get_task(task_id)


def delete_task(task_id: int) -> bool:
    """Delete a task by ID. Returns True if a row was deleted."""
    db = get_db()
    cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return cursor.rowcount > 0


def get_task_stats() -> Dict[str, Any]:
    """Compute aggregate task counts and completion percentage."""
    db = get_db()
    rows = db.execute(
        "SELECT status, COUNT(*) AS count FROM tasks GROUP BY status"
    ).fetchall()
    counts = {status: 0 for status in VALID_STATUSES}
    for row in rows:
        counts[row["status"]] = row["count"]

    total = sum(counts.values())
    completed = counts["Completed"]
    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0.0

    priority_rows = db.execute(
        "SELECT priority, COUNT(*) AS count FROM tasks GROUP BY priority"
    ).fetchall()
    by_priority = {p: 0 for p in VALID_PRIORITIES}
    for row in priority_rows:
        by_priority[row["priority"]] = row["count"]

    return {
        "total": total,
        "pending": counts["Pending"],
        "in_progress": counts["In Progress"],
        "completed": completed,
        "completion_rate": completion_rate,
        "by_priority": by_priority,
    }


def check_database_health() -> bool:
    """Execute a lightweight query to verify SQLite connectivity."""
    try:
        get_db().execute("SELECT 1").fetchone()
        return True
    except sqlite3.Error:
        return False
