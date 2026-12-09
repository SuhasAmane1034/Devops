"""HTTP routes and REST API endpoints for DevOpsHub."""

from datetime import datetime, timezone
import os

from flask import Blueprint, current_app, jsonify, render_template, request

from app.devops_info import get_deployment_info, get_git_info, get_pipeline_blueprints
from app.models import (
    VALID_CATEGORIES,
    VALID_PRIORITIES,
    VALID_STATUSES,
    check_database_health,
    create_task,
    delete_task,
    get_task,
    get_task_stats,
    list_tasks,
    update_task,
    validate_task_payload,
)

main_bp = Blueprint("main", __name__)
api_bp = Blueprint("api", __name__, url_prefix="/api")


@main_bp.get("/")
def index():
    """Render the DevOpsHub single-page interactive operations dashboard."""
    db_healthy = check_database_health()
    repo_root = os.path.abspath(os.path.join(current_app.root_path, ".."))
    context = {
        "tasks": list_tasks(),
        "stats": get_task_stats(),
        "git_info": get_git_info(repo_root),
        "pipelines": get_pipeline_blueprints(),
        "deployment": get_deployment_info(current_app.config, db_healthy),
        "statuses": VALID_STATUSES,
        "priorities": VALID_PRIORITIES,
        "categories": VALID_CATEGORIES,
    }
    return render_template("index.html", **context)


@api_bp.get("/health")
def health_check():
    """Return service and SQLite database health status for Docker/CI probes."""
    db_healthy = check_database_health()
    deployment = get_deployment_info(current_app.config, db_healthy)
    payload = {
        "status": "healthy" if db_healthy else "unhealthy",
        "database": "connected" if db_healthy else "disconnected",
        "version": deployment["version"],
        "environment": deployment["environment"],
        "uptime_seconds": deployment["uptime_seconds"],
        "timestamp": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }
    return jsonify(payload), (200 if db_healthy else 503)


@api_bp.get("/tasks")
def get_tasks_endpoint():
    """List tasks with optional search query and status/priority/category filters."""
    search = request.args.get("q", "")
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    category = request.args.get("category", "")

    tasks = list_tasks(search=search, status=status, priority=priority, category=category)
    return jsonify({"tasks": tasks, "stats": get_task_stats()})


@api_bp.post("/tasks")
def create_task_endpoint():
    """Create a new task after validating input fields."""
    payload = request.get_json(silent=True)
    cleaned, error = validate_task_payload(payload, partial=False)
    if error or cleaned is None:
        return jsonify({"error": error}), 400

    task = create_task(cleaned)
    return jsonify({"task": task, "stats": get_task_stats()}), 201


@api_bp.get("/tasks/<int:task_id>")
def get_task_endpoint(task_id: int):
    """Retrieve a single task by ID."""
    task = get_task(task_id)
    if task is None:
        return jsonify({"error": f"Task {task_id} not found."}), 404
    return jsonify({"task": task})


@api_bp.route("/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def update_task_endpoint(task_id: int):
    """Update a task's fields or status by ID."""
    payload = request.get_json(silent=True)
    cleaned, error = validate_task_payload(payload, partial=True)
    if error or cleaned is None:
        return jsonify({"error": error}), 400

    updated = update_task(task_id, cleaned)
    if updated is None:
        return jsonify({"error": f"Task {task_id} not found."}), 404

    return jsonify({"task": updated, "stats": get_task_stats()})


@api_bp.delete("/tasks/<int:task_id>")
def delete_task_endpoint(task_id: int):
    """Delete a task by ID."""
    if not delete_task(task_id):
        return jsonify({"error": f"Task {task_id} not found."}), 404
    return jsonify({"deleted": True, "id": task_id, "stats": get_task_stats()})


@api_bp.get("/stats")
def stats_endpoint():
    """Return aggregate task counts and completion metrics."""
    return jsonify(get_task_stats())


@api_bp.get("/devops")
def devops_info_endpoint():
    """Return Git, CI/CD pipeline blueprints, and deployment telemetry."""
    db_healthy = check_database_health()
    repo_root = os.path.abspath(os.path.join(current_app.root_path, ".."))
    return jsonify(
        {
            "git": get_git_info(repo_root),
            "pipelines": get_pipeline_blueprints(),
            "deployment": get_deployment_info(current_app.config, db_healthy),
        }
    )
