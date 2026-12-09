# DevOpsHub – End-to-End CI/CD Automation Platform

A clean, lightweight **Task Management Web Application** built with **Python Flask**, **SQLite**, **Bootstrap 5**, and **Pytest**, wired with **Git**, **GitHub Actions**, **Jenkins**, **Docker**, **Docker Compose**, and **Trivy** security scanning.

---

## Features
- Create, view, edit, delete, search, and filter tasks (`Pending`, `In Progress`, `Completed`)
- Live dashboard metrics & `/api/health` readiness endpoint
- Honest DevOps panel (reads local Git branch/commit and displays CI/CD stage blueprints without faking live build runs)
- Automated `flake8` linting + `pytest` test suite
- Non-root Gunicorn `Dockerfile` + persistent SQLite `docker-compose.yml`
- Complete `.github/workflows/ci-cd.yml` and `Jenkinsfile` pipelines with Trivy scanning

---

## Tech Stack
- **Backend:** Python 3.12+, Flask, Gunicorn, SQLite
- **Frontend:** HTML, CSS, Bootstrap 5, JavaScript
- **Testing & Lint:** Pytest, Flake8
- **DevOps & Security:** Git, GitHub Actions, Jenkins, Docker, Docker Compose, Trivy

---

## Architecture

```mermaid
flowchart LR
    Dev[Developer] --> Git[Git & GitHub]
    Git --> GHA[GitHub Actions]
    GHA --> Test[Flake8 & Pytest]
    Test --> Build[Docker Build]
    Build --> Scan[Trivy Scan]
    Scan -->|main branch| Hub[Docker Hub]
    Hub --> Deploy[Deployment]
```

```mermaid
flowchart LR
    GH[GitHub] -->|Webhook| JK[Jenkins]
    JK --> JF[Jenkinsfile]
    JF --> Test[Lint & Pytest]
    Test --> Build[Docker Build]
    Build --> Scan[Trivy Scan]
    Scan -->|Credentials| Hub[Docker Hub]
    Hub --> Compose[Docker Compose]
```

---

## Quick Start (Local)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flake8 app tests run.py
pytest -v
python run.py
```

> On macOS, if port `5000` is used by AirPlay Receiver, `run.py` automatically falls back to `http://127.0.0.1:5001`.

---

## Quick Start (Docker)

```bash
docker compose up -d --build
curl http://localhost:5000/api/health
```

---

## Screenshots
- Add screenshots of `http://localhost:5000` (Overview + Task Table + DevOps Info) in `docs/screenshots/` before sharing on GitHub.

---

## Environment Variables
| Variable | Default | Description |
| :--- | :--- | :--- |
| `PORT` | `5000` (auto-falls back to `5001` locally if busy) | HTTP port |
| `APP_ENV` | `development` (`production` in Docker) | Environment name |
| `APP_VERSION` | `1.0.0` | App version |
| `DATABASE_PATH` | `instance/devopshub.db` (`/app/data/devopshub.db` in Docker) | SQLite path |
| `SECRET_KEY` | `devopshub-dev-secret` | Flask secret key |

---

## Troubleshooting
- **Port 5000 busy on macOS**: Disable *AirPlay Receiver* in System Settings, or just run `python run.py` (auto-uses `5001`) or `PORT=5001 python run.py`.
- **Docker daemon error**: Make sure Docker Desktop is open and running before `docker build` / `docker compose up`.

---

## Docs
- [Architecture & Comparison](docs/ARCHITECTURE.md)
- [Local Setup & GitHub Push](docs/SETUP.md)
- [GitHub Actions Setup](docs/GITHUB_ACTIONS.md)
- [Jenkins Setup](docs/JENKINS_SETUP.md)
- [Docker & Trivy Guide](docs/DOCKER_GUIDE.md)
- [Interview Demo Guide](docs/DEVOPS_WORKFLOW.md)
