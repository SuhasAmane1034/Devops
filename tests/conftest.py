"""Shared pytest fixtures for DevOpsHub tests."""

import pytest

from app import create_app


@pytest.fixture()
def app(tmp_path):
    """Create a Flask application configured with an isolated temporary SQLite DB."""
    db_file = tmp_path / "test_devopshub.db"
    flask_app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_file),
            "APP_VERSION": "1.0.0-test",
            "APP_ENV": "testing",
            "SEED_DEMO_DATA": False,
        }
    )
    yield flask_app


@pytest.fixture()
def client(app):
    """Return a Flask test client bound to the isolated app fixture."""
    return app.test_client()
