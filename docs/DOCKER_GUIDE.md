# Docker & Trivy Guide

## Dockerfile Highlights
- Base image: `python:3.12-slim`
- Non-root user: `appuser`
- Production WSGI server: `gunicorn` on port `5000`
- Built-in Python `HEALTHCHECK` calling `/api/health`
- `.dockerignore` excludes `.venv`, `.git`, tests, and local `.db` files

## Run with Docker Compose
```bash
# Build and start in background
docker compose up -d --build

# Check health and logs
docker compose ps
curl http://localhost:5000/api/health
docker compose logs -f

# Stop container (keeps SQLite volume)
docker compose down
```

## Scan Image Locally with Trivy
```bash
brew install trivy
trivy image --severity HIGH,CRITICAL --ignore-unfixed devopshub:1.0.0
```
