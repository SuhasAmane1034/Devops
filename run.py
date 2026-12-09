"""Simple entry point for running DevOpsHub locally or with Gunicorn."""

import os
import socket

from app import create_app

app = create_app()


def _pick_port(default_port=5000):
    """Use PORT env var if set; otherwise use 5000 or fall back to 5001 if busy."""
    if "PORT" in os.environ:
        return int(os.environ["PORT"])
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sock.connect_ex(("127.0.0.1", default_port)) == 0:
            print(f"Port {default_port} is busy (e.g., macOS AirPlay). Using port 5001 instead.")
            return 5001
    return default_port


if __name__ == "__main__":
    port = _pick_port(5000)
    print(f"DevOpsHub running at http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port)
