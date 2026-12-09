# DevOps Workflow & Interview Demo Guide

## 5-Minute Interview Walkthrough
1. **Project Overview**: Explain DevOpsHub is a Flask + SQLite Task Manager demonstrating an end-to-end CI/CD pipeline.
2. **Live Demo (`python run.py`)**:
   - Show **Overview Dashboard** task counters and `/api/health`.
   - Create, filter, update status, and delete a task in **Task Management**.
   - Show **DevOps Info**, noting that Git branch/commit is live while CI panels honestly show **Blueprint / Sample Mode** until connected to live CI webhooks.
3. **Testing & Lint**: Run `flake8 app tests run.py` and `pytest -v` to show automated quality gates.
4. **Docker Hardening**: Walk through `Dockerfile` (`python:3.12-slim`, non-root `appuser`, Gunicorn, `HEALTHCHECK`) and `docker-compose.yml` (persistent `devopshub_data` volume).
5. **CI/CD & Security**: Compare `.github/workflows/ci-cd.yml` (cloud PR gate + Trivy + `main`-only Docker Hub push) and `Jenkinsfile` (self-hosted webhook + `withCredentials` + Compose deploy).
