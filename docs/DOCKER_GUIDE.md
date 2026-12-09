# Docker & Container Security Guide

## 1. Production Dockerfile Design

The [`Dockerfile`](../Dockerfile) follows container hardening and layer-optimization best practices:

- **Lightweight Base Image**: Uses `python:3.12-slim` to keep image size and CVE surface small.
- **Layer Caching**: Copies `requirements.txt` and installs dependencies *before* copying `app/` and `run.py`, so source edits do not re-download packages.
- **Non-Root User**: Creates `appgroup` and `appuser` and drops root privileges (`USER appuser`) before starting the server.
- **Production WSGI Server**: Uses **Gunicorn** (`2` workers, `4` threads) rather than Flask's development server.
- **Built-in Health Check**: Probes `http://127.0.0.1:5000/api/health` using Python's standard library `urllib.request`, avoiding extra `curl` packages in the image.
- **`.dockerignore`**: Excludes `.git`, `.venv`, tests, docs, local `.db` files, and `.env` secrets from the build context.

---

## 2. Running with Docker Compose

The [`docker-compose.yml`](../docker-compose.yml) manages the container, port mapping, environment variables, health check, restart policy, and persistent SQLite volume (`devopshub_data:/app/data`).

```bash
# Build and start in background
docker compose up -d --build

# Inspect container health status
docker compose ps

# Stream application logs
docker compose logs -f devopshub

# Verify API health from host
curl http://localhost:5000/api/health
```

Access the dashboard at **http://localhost:5000**.

### Verify Data Persistence Across Restarts

```bash
# Restart the container
docker compose restart devopshub

# Or recreate container without deleting the named volume
docker compose down
docker compose up -d
```

Tasks created before the restart remain persisted in `/app/data/devopshub.db`. (Only `docker compose down -v` removes the named volume.)

---

## 3. Standalone Docker Commands (Without Compose)

```bash
# Build image
docker build -t devopshub:1.0.0 .

# Run container with a named volume
docker volume create devopshub_data
docker run -d \
  --name devopshub-app \
  -p 5000:5000 \
  -e APP_ENV=production \
  -e DATABASE_PATH=/app/data/devopshub.db \
  -v devopshub_data:/app/data \
  --restart unless-stopped \
  devopshub:1.0.0
```

---

## 4. Container Vulnerability Scanning with Trivy

Both GitHub Actions and Jenkins run **Trivy** automatically. To run the same scan locally before pushing:

```bash
# Install Trivy (macOS)
brew install trivy

# Scan the local image for HIGH and CRITICAL vulnerabilities
trivy image --severity HIGH,CRITICAL --ignore-unfixed devopshub:1.0.0
```
