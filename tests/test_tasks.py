"""Tests for task CRUD, filtering, statistics, and validation rules."""


def _create_sample_task(client, **overrides):
    """Helper to POST a valid task and return the parsed JSON response."""
    payload = {
        "title": "Build hardened container",
        "description": "Use python:3.12-slim and gunicorn",
        "status": "Pending",
        "priority": "High",
        "category": "Infrastructure",
        "assignee": "SRE",
    }
    payload.update(overrides)
    return client.post("/api/tasks", json=payload)


def test_create_task_success(client):
    """Verify POST /api/tasks creates a task and returns 201 with updated stats."""
    response = _create_sample_task(client)
    assert response.status_code == 201
    data = response.get_json()
    task = data["task"]
    assert task["id"] == 1
    assert task["title"] == "Build hardened container"
    assert task["status"] == "Pending"
    assert task["priority"] == "High"
    assert task["category"] == "Infrastructure"
    assert data["stats"]["total"] == 1
    assert data["stats"]["pending"] == 1


def test_retrieve_tasks_and_filtering(client):
    """Verify GET /api/tasks supports retrieving, searching, and filtering tasks."""
    _create_sample_task(
        client,
        title="Setup Trivy scan",
        status="In Progress",
        priority="Critical",
        category="Security",
        assignee="SecOps",
    )
    _create_sample_task(
        client,
        title="Write README docs",
        status="Completed",
        priority="Low",
        category="Documentation",
        assignee="DevOps",
    )

    all_res = client.get("/api/tasks")
    assert all_res.status_code == 200
    assert len(all_res.get_json()["tasks"]) == 2

    search_res = client.get("/api/tasks?q=Trivy")
    assert search_res.status_code == 200
    search_tasks = search_res.get_json()["tasks"]
    assert len(search_tasks) == 1
    assert search_tasks[0]["title"] == "Setup Trivy scan"

    filter_res = client.get("/api/tasks?status=Completed&priority=Low")
    assert filter_res.status_code == 200
    filtered = filter_res.get_json()["tasks"]
    assert len(filtered) == 1
    assert filtered[0]["title"] == "Write README docs"


def test_get_single_task(client):
    """Verify GET /api/tasks/<id> returns the task or 404 when absent."""
    created = _create_sample_task(client).get_json()["task"]

    ok_res = client.get(f"/api/tasks/{created['id']}")
    assert ok_res.status_code == 200
    assert ok_res.get_json()["task"]["title"] == "Build hardened container"

    missing_res = client.get("/api/tasks/9999")
    assert missing_res.status_code == 404


def test_update_task_fields_and_status(client):
    """Verify PUT and PATCH /api/tasks/<id> update task data and dashboard stats."""
    created = _create_sample_task(client).get_json()["task"]
    task_id = created["id"]

    patch_res = client.patch(f"/api/tasks/{task_id}", json={"status": "In Progress"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["task"]["status"] == "In Progress"
    assert patch_res.get_json()["stats"]["in_progress"] == 1

    put_res = client.put(
        f"/api/tasks/{task_id}",
        json={
            "title": "Container hardened and scanned",
            "status": "Completed",
            "priority": "Critical",
        },
    )
    assert put_res.status_code == 200
    updated = put_res.get_json()["task"]
    assert updated["title"] == "Container hardened and scanned"
    assert updated["status"] == "Completed"
    assert updated["priority"] == "Critical"
    assert put_res.get_json()["stats"]["completed"] == 1
    assert put_res.get_json()["stats"]["completion_rate"] == 100.0


def test_delete_task(client):
    """Verify DELETE /api/tasks/<id> removes the task and returns 404 afterwards."""
    created = _create_sample_task(client).get_json()["task"]
    task_id = created["id"]

    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 200
    assert del_res.get_json()["deleted"] is True
    assert del_res.get_json()["stats"]["total"] == 0

    second_del = client.delete(f"/api/tasks/{task_id}")
    assert second_del.status_code == 404


def test_invalid_inputs_rejected(client):
    """Verify invalid task payloads return HTTP 400 with clear error messages."""
    empty_title = client.post("/api/tasks", json={"title": "   "})
    assert empty_title.status_code == 400
    assert "error" in empty_title.get_json()

    bad_status = client.post("/api/tasks", json={"title": "Valid", "status": "Archived"})
    assert bad_status.status_code == 400
    assert "Invalid status" in bad_status.get_json()["error"]

    bad_priority = client.post("/api/tasks", json={"title": "Valid", "priority": "Urgent"})
    assert bad_priority.status_code == 400
    assert "Invalid priority" in bad_priority.get_json()["error"]

    bad_category = client.post("/api/tasks", json={"title": "Valid", "category": "Unknown"})
    assert bad_category.status_code == 400
    assert "Invalid category" in bad_category.get_json()["error"]

    non_json = client.post("/api/tasks", data="not json", content_type="text/plain")
    assert non_json.status_code == 400

    created = _create_sample_task(client).get_json()["task"]
    empty_patch = client.patch(f"/api/tasks/{created['id']}", json={})
    assert empty_patch.status_code == 400

    missing_patch = client.patch("/api/tasks/9999", json={"status": "Completed"})
    assert missing_patch.status_code == 404
