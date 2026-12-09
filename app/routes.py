"""HTTP and REST API routes for DevOpsHub."""

from datetime import datetime, timezone
import os
import socket
import subprocess

from flask import Blueprint, current_app, jsonify, render_template, request

from app.models import (
    VALID_PRIORITIES,
    VALID_STATUSES,
    check_db,
    create_task,
    delete_task,
    get_stats,
    get_task,
    list_tasks,
    update_task,
    validate_payload,
)

main_bp = Blueprint("main", __name__)
api_bp = Blueprint("api", __name__, url_prefix="/api")
_STARTED_AT = datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _git_cmd(args):
    try:
        res = subprocess.run(["git", *args], capture_output=True, text=True, timeout=2, check=False)
        return res.stdout.strip() if res.returncode == 0 else ""
    except OSError:
        return ""


def _devops_context():
    db_ok = check_db()
    in_docker = os.path.exists("/.dockerenv") or os.environ.get("RUNNING_IN_DOCKER") == "true"
    return {
        "git": {
            "branch": _git_cmd(["rev-parse", "--abbrev-ref", "HEAD"]) or "Not initialized",
            "commit": _git_cmd(["rev-parse", "--short", "HEAD"]) or "N/A",
            "message": _git_cmd(["log", "-1", "--pretty=%s"]) or "No commits yet",
        },
        "deployment": {
            "version": current_app.config["APP_VERSION"],
            "environment": current_app.config["APP_ENV"],
            "runtime": "Docker (Gunicorn)" if in_docker else "Local Flask",
            "container_health": "healthy" if db_ok else "unhealthy",
            "docker_image": os.environ.get("DOCKER_IMAGE", "devopshub:1.0.0"),
            "hostname": socket.gethostname(),
            "started_at": _STARTED_AT,
        },
        "pipelines": {
            "is_live": False,
            "notice": (
                "Sample Blueprint Mode: Live GitHub Actions / Jenkins APIs are not connected."
            ),
            "github_stages": [
                "1. Checkout",
                "2. Setup Python",
                "3. Install Deps",
                "4. Flake8 Lint",
                "5. Pytest",
                "6. Docker Build",
                "7. Trivy Scan",
                "8. Docker Hub Push",
            ],
            "jenkins_stages": [
                "1. Checkout",
                "2. Install Deps",
                "3. Code Quality",
                "4. Unit Testing",
                "5. Docker Build",
                "6. Security Scan",
                "7. Docker Push",
                "8. Compose Deploy",
            ],
        },
    }


@main_bp.get("/")
def index():
    """Render the DevOpsHub dashboard."""
    return render_template(
        "index.html",
        tasks=list_tasks(),
        stats=get_stats(),
        devops=_devops_context(),
        statuses=VALID_STATUSES,
        priorities=VALID_PRIORITIES,
    )


@api_bp.get("/health")
def health():
    """Health check endpoint for Docker and CI/CD pipelines."""
    ok = check_db()
    return jsonify(
        {
            "status": "healthy" if ok else "unhealthy",
            "database": "connected" if ok else "disconnected",
            "version": current_app.config["APP_VERSION"],
            "environment": current_app.config["APP_ENV"],
        }
    ), (200 if ok else 503)


@api_bp.get("/tasks")
def api_list_tasks():
    """List tasks with optional search and filter parameters."""
    tasks = list_tasks(
        search=request.args.get("q", ""),
        status=request.args.get("status", ""),
        priority=request.args.get("priority", ""),
    )
    return jsonify({"tasks": tasks, "stats": get_stats()})


@api_bp.post("/tasks")
def api_create_task():
    """Create a new task."""
    data, err = validate_payload(request.get_json(silent=True), partial=False)
    if err:
        return jsonify({"error": err}), 400
    return jsonify({"task": create_task(data), "stats": get_stats()}), 201


@api_bp.get("/tasks/<int:task_id>")
def api_get_task(task_id):
    """Get a single task by ID."""
    task = get_task(task_id)
    if not task:
        return jsonify({"error": "Task not found."}), 404
    return jsonify({"task": task})


@api_bp.route("/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def api_update_task(task_id):
    """Update a task's fields or status."""
    data, err = validate_payload(request.get_json(silent=True), partial=True)
    if err:
        return jsonify({"error": err}), 400
    task = update_task(task_id, data)
    if not task:
        return jsonify({"error": "Task not found."}), 404
    return jsonify({"task": task, "stats": get_stats()})


@api_bp.delete("/tasks/<int:task_id>")
def api_delete_task(task_id):
    """Delete a task by ID."""
    if not delete_task(task_id):
        return jsonify({"error": "Task not found."}), 404
    return jsonify({"deleted": True, "stats": get_stats()})


@api_bp.get("/devops")
def api_devops():
    """Return Git, deployment, and pipeline blueprint details."""
    return jsonify(_devops_context())
