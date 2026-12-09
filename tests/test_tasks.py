"""Tests for task CRUD, filtering, and input validation."""


def _post_task(client, **overrides):
    payload = {
        "title": "Build Docker image",
        "description": "Use python:3.12-slim",
        "status": "Pending",
        "priority": "High",
    }
    payload.update(overrides)
    return client.post("/api/tasks", json=payload)


def test_create_and_retrieve_task(client):
    """Verify task creation and listing."""
    res = _post_task(client)
    assert res.status_code == 201
    task = res.get_json()["task"]
    assert task["title"] == "Build Docker image"

    list_res = client.get("/api/tasks")
    assert list_res.status_code == 200
    assert len(list_res.get_json()["tasks"]) == 1
    assert list_res.get_json()["stats"]["pending"] == 1


def test_search_and_filter_tasks(client):
    """Verify searching by keyword and filtering by status/priority."""
    _post_task(client, title="Run Trivy scan", status="In Progress", priority="High")
    _post_task(client, title="Update README", status="Completed", priority="Low")

    search_res = client.get("/api/tasks?q=Trivy")
    assert len(search_res.get_json()["tasks"]) == 1

    filter_res = client.get("/api/tasks?status=Completed&priority=Low")
    tasks = filter_res.get_json()["tasks"]
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Update README"


def test_update_task_and_status(client):
    """Verify updating task fields and transitioning status."""
    task_id = _post_task(client).get_json()["task"]["id"]

    patch_res = client.patch(f"/api/tasks/{task_id}", json={"status": "Completed"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["task"]["status"] == "Completed"
    assert patch_res.get_json()["stats"]["completed"] == 1


def test_delete_task(client):
    """Verify deleting an existing task and 404 on missing task."""
    task_id = _post_task(client).get_json()["task"]["id"]

    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 200
    assert del_res.get_json()["deleted"] is True
    assert client.get(f"/api/tasks/{task_id}").status_code == 404


def test_invalid_inputs(client):
    """Verify invalid task payloads return HTTP 400."""
    assert client.post("/api/tasks", json={"title": "  "}).status_code == 400
    assert client.post("/api/tasks", json={"title": "Ok", "status": "Bad"}).status_code == 400
    assert client.post("/api/tasks", json={"title": "Ok", "priority": "Bad"}).status_code == 400
    assert client.post("/api/tasks", data="bad", content_type="text/plain").status_code == 400
