"""Tests for startup, homepage, health check, and DevOps metadata routes."""

from app.models import check_db


def test_app_startup(app):
    """Verify the app initializes SQLite cleanly on startup."""
    assert app.config["TESTING"] is True
    with app.app_context():
        assert check_db() is True


def test_homepage(client):
    """Verify GET / renders the dashboard sections."""
    res = client.get("/")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "DevOpsHub" in html
    assert "Overview Dashboard" in html
    assert "Task Management" in html


def test_health_endpoint(client):
    """Verify /api/health returns healthy status and connected DB."""
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"


def test_devops_endpoint(client):
    """Verify /api/devops returns blueprint mode without fake live CI status."""
    res = client.get("/api/devops")
    assert res.status_code == 200
    data = res.get_json()
    assert data["pipelines"]["is_live"] is False
    assert len(data["pipelines"]["github_stages"]) == 8
    assert len(data["pipelines"]["jenkins_stages"]) == 8
