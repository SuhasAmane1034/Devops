"""Tests for application startup, homepage, health, and DevOps metadata routes."""

from app.models import check_database_health


def test_app_startup_and_database_init(app):
    """Verify the app factory boots cleanly and initializes the SQLite schema."""
    assert app.config["TESTING"] is True
    assert app.config["APP_VERSION"] == "1.0.0-test"
    with app.app_context():
        assert check_database_health() is True


def test_homepage_response(client):
    """Verify GET / returns HTTP 200 and renders key dashboard sections."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "DevOpsHub" in html
    assert "A. Overview Dashboard" in html
    assert "B. Task Management" in html
    assert "C. DevOps &amp; CI/CD Information" in html
    assert "D. Deployment Information" in html


def test_health_check_endpoint(client):
    """Verify GET /api/health reports healthy status and connected SQLite DB."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert data["version"] == "1.0.0-test"
    assert data["environment"] == "testing"
    assert "timestamp" in data
    assert isinstance(data["uptime_seconds"], int)


def test_devops_endpoint_honest_blueprint_status(client):
    """Verify /api/devops returns pipeline blueprints without faking live CI runs."""
    response = client.get("/api/devops")
    assert response.status_code == 200
    data = response.get_json()
    assert "git" in data
    assert "pipelines" in data
    assert "deployment" in data
    assert data["pipelines"]["is_live_ci_connected"] is False
    assert len(data["pipelines"]["github_actions"]["stages"]) == 8
    assert len(data["pipelines"]["jenkins"]["stages"]) == 8


def test_unknown_route_returns_json_404(client):
    """Verify missing routes return a clean JSON 404 payload."""
    response = client.get("/api/nonexistent-endpoint")
    assert response.status_code == 404
    assert "error" in response.get_json()
