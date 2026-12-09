"""Flask application factory for DevOpsHub."""

import os
from typing import Any, Dict, Optional

from flask import Flask, jsonify

from app.models import close_db, init_db
from app.routes import api_bp, main_bp


def create_app(test_config: Optional[Dict[str, Any]] = None) -> Flask:
    """Create and configure an instance of the DevOpsHub Flask application."""
    app = Flask(__name__, instance_relative_config=True)

    default_db_path = os.path.join(app.instance_path, "devopshub.db")
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "devopshub-local-dev-key"),
        DATABASE_PATH=os.environ.get("DATABASE_PATH", default_db_path),
        APP_VERSION=os.environ.get("APP_VERSION", "1.0.0"),
        APP_ENV=os.environ.get("APP_ENV", "development"),
        SEED_DEMO_DATA=os.environ.get("SEED_DEMO_DATA", "true").lower() == "true",
    )

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    app.teardown_appcontext(close_db)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": "Requested resource was not found."}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405

    with app.app_context():
        should_seed = bool(app.config.get("SEED_DEMO_DATA")) and not bool(
            app.config.get("TESTING")
        )
        init_db(seed=should_seed)

    return app
