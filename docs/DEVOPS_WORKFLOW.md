# DevOps Workflow & Technical Interview Demo Guide

This guide explains the day-to-day engineering workflow for **DevOpsHub** and gives you a crisp, structured **10-minute walkthrough script** for technical interviews.

---

## 1. End-to-End Engineering Workflow

1. **Plan & Branch**: Create a `feature/*` branch off `develop`.
2. **Develop & Validate Locally**: Write Flask/UI changes, run `flake8 app tests run.py`, and run `pytest -v`.
3. **Container Smoke Test**: Build and run with `docker compose up -d --build` and verify `/api/health`.
4. **Pull Request & Automated Gate**: Push the feature branch and open a PR into `develop`. GitHub Actions runs lint, tests, Docker build, and Trivy security scanning automatically.
5. **Release to `main`**: Merge `develop` → `main` via PR. GitHub Actions (or Jenkins via GitHub webhook) builds the verified image, scans it with Trivy, pushes to Docker Hub using encrypted credentials, and deploys via Docker Compose.

---

## 2. Step-by-Step Technical Interview Demonstration Script

Use this structured flow when presenting DevOpsHub live to an interviewer:

### Step 1: 30-Second Elevator Pitch
> "DevOpsHub is an end-to-end DevOps demonstration platform. The application itself is a Flask + SQLite Task Management control plane with a REST API and Bootstrap 5 dashboard, and around it I built two complete CI/CD pipelines—GitHub Actions and a Declarative Jenkinsfile—featuring Flake8 linting, Pytest automation, non-root Gunicorn Docker packaging, Trivy CVE scanning, and Docker Compose deployment."

### Step 2: Walk Through the Working Application (`http://localhost:5000`)
1. Show **Section A (Overview Dashboard)**: Explain how metrics (`Total`, `Completed`, `In Progress`, `Pending`, and `Health`) stay synchronized with SQLite via `/api/tasks` and `/api/health`.
2. Demonstrate **Section B (Task Management)**:
   - Click **+ New Task**, create a task, and show the instant database persistence.
   - Change a task's status inline (`Pending` → `In Progress` → `Completed`) and point out the live completion progress bar update.
   - Filter by keyword, priority, or category, then delete a test task using the confirmation modal.
3. Show **Section C & D (DevOps & Deployment Information)**:
   - Highlight that **Git metadata** (`branch`, `commit`) is read dynamically from Git, and **Container Telemetry** reflects whether the app is running locally or inside Docker.
   - Point out the honest **"Blueprint / Sample Mode"** notice on the CI/CD panels: *"I never fake live Jenkins or GitHub build badges—unless live CI webhooks are wired up, the UI explicitly labels pipeline stages as workflow blueprints."*

### Step 3: Show Automated Quality & Testing
Run in your terminal:
```bash
flake8 app tests run.py
pytest -v
```
Explain what is tested (`app/models.py` validation, CRUD lifecycle, HTTP 400 invalid input rejection, `/api/health` readiness check, and isolated `tmp_path` SQLite fixtures in `tests/conftest.py`).

### Step 4: Explain Container Hardening (`Dockerfile` & `docker-compose.yml`)
Walk the interviewer through four intentional production choices:
1. `python:3.12-slim` base image + `.dockerignore` to shrink build context and attack surface.
2. Layer caching (`requirements.txt` copied and installed before application source).
3. Dedicated non-root `appuser` (`USER appuser`) running **Gunicorn** rather than root + Flask dev server.
4. `docker-compose.yml` named volume (`devopshub_data:/app/data`) so SQLite data survives container recreations, plus a native Python `HEALTHCHECK`.

### Step 5: Compare GitHub Actions & Jenkins (`docs/ARCHITECTURE.md`)
- Open `.github/workflows/ci-cd.yml` and show how PRs run lint + tests + Docker build + Trivy scan, while **Docker Hub push is gated strictly to `main`** using `${{ secrets.DOCKERHUB_USERNAME }}` and `${{ secrets.DOCKERHUB_TOKEN }}`.
- Open `Jenkinsfile` and highlight Declarative Pipeline structure: `withCredentials` for `dockerhub-credentials`, JUnit test archiving, Trivy scanning, Docker Compose deployment, and `post { always / success / failure }` handling.
- Mention how organizations pair both: GitHub Actions for fast SaaS PR checks and Jenkins for internal/on-prem deployments behind a firewall.

---

## 3. Common Interview Follow-Up Questions & Strong Answers

- **Q: Why use SQLite instead of PostgreSQL here, and how would you scale it?**
  - *A*: SQLite keeps the demo zero-dependency and portable while still exercising real SQL persistence and Docker volume mounts (`devopshub_data:/app/data`). For multi-replica horizontal scaling behind a load balancer, I would swap the connection helper in `app/models.py` to PostgreSQL (via `DATABASE_URL`) and add a `postgres` service in `docker-compose.yml`.
- **Q: Why does Trivy run *after* `docker build` and *before* `docker push`?**
  - *A*: Scanning the built image catches vulnerabilities in both OS packages (`python:3.12-slim`) and Python dependencies before anything reaches Docker Hub (`shift-left` container security).
- **Q: How are secrets protected across the project?**
  - *A*: Zero credentials exist in code or `.env` (which is `.gitignore`d). GitHub Actions uses encrypted Repository Secrets, and Jenkins uses `withCredentials` masked bindings with `--password-stdin`.
