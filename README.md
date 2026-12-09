# DevOpsHub – End-to-End CI/CD Automation Platform

DevOpsHub is a full-stack Task Management & Operations Control Plane built with **Python Flask**, **SQLite**, **Bootstrap 5**, and **Pytest**, paired with complete **Git**, **GitHub Actions**, **Jenkins**, **Docker**, **Docker Compose**, and **Trivy** container security automation.

It is designed as an industry-style DevOps portfolio project that demonstrates real engineering workflows—from local development and automated testing to hardened container builds, vulnerability scanning, and automated deployment.

---

## Key Features

- **Task Management Web Application**: Create, view, edit, delete, search, filter, and transition tasks (`Pending`, `In Progress`, `Completed`) backed by persistent SQLite storage.
- **Operations Dashboard UI**: Dark navy/charcoal developer-ops interface displaying live task metrics, sprint completion progress, database/container health, Git metadata, and CI/CD pipeline blueprints.
- **Honest CI/CD Status Reporting**: Pipeline panels explicitly display **Blueprint / Sample Mode** unless live CI/CD webhooks/API flags are configured—never faking build runs.
- **Automated Testing & Linting**: `flake8` static code quality checks and `pytest` unit/integration tests covering startup, CRUD, validation, and `/api/health`.
- **Hardened Docker & Compose Setup**: Lightweight `python:3.12-slim` image running **Gunicorn** as a non-root user (`appuser`), persistent named SQLite volume, and built-in container health checks.
- **Dual CI/CD Pipelines**: Complete **GitHub Actions** (`.github/workflows/ci-cd.yml`) and **Jenkins** (`Jenkinsfile`) pipelines with **Trivy** image vulnerability scanning and credential-safe Docker Hub publishing.

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Backend & API** | Python 3.12+, Flask 3.1, Gunicorn 23 |
| **Database** | SQLite 3 (persistent volume in Docker) |
| **Frontend** | HTML5, CSS3, Bootstrap 5.3, Vanilla JavaScript (`<dialog>`, Fetch API) |
| **Code Quality & Testing** | Flake8, Pytest |
| **Containerization** | Docker, Docker Compose |
| **Security Scanning** | Aqua Trivy |
| **CI/CD Automation** | GitHub Actions, Jenkins (Declarative Pipeline) |

---

## Architecture Diagram

### GitHub Actions CI/CD Workflow

```mermaid
flowchart LR
    A[Developer] -->|git push / PR| B[Git & GitHub]
    B -->|Trigger Workflow| C[GitHub Actions]
    C --> D[Flake8 & Pytest]
    D --> E[Docker Build]
    E --> F[Trivy Security Scan]
    F -->|main branch + Secrets| G[Docker Hub]
    G --> H[Deployment]
```

### Jenkins CI/CD Alternative Workflow

```mermaid
flowchart LR
    A[GitHub Push] -->|Webhook| B[Jenkins]
    B --> C[Jenkinsfile Checkout & Lint]
    C --> D[Pytest + JUnit]
    D --> E[Docker Build]
    E --> F[Trivy Security Scan]
    F -->|Jenkins Credentials| G[Docker Hub]
    G --> H[Docker Compose Deployment]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for a detailed comparison of GitHub Actions and Jenkins.

---

## Screenshots

> Add screenshots of your running local/containerized instance here before presenting or pushing to GitHub:
>
> - **Overview & Task Management Dashboard** (`docs/screenshots/dashboard-overview.png`) — *Capture `http://localhost:5000` showing metrics, task filters, and dark theme.*
> - **CI/CD Pipeline Blueprints & Deployment Telemetry** (`docs/screenshots/devops-telemetry.png`) — *Capture the Git, GitHub Actions, Jenkins, and Docker cards.*
> - **Create / Edit Task Modal** (`docs/screenshots/task-dialog.png`) — *Capture the native modal dialog form.*

---

## Local Setup Instructions

```bash
# 1. Navigate to the project root
cd devopshub

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run code quality checks and automated tests
flake8 app tests run.py
pytest -v

# 5. Start the Flask development server
python run.py
```

Open **http://localhost:5000** in your browser, or verify the health endpoint:

```bash
curl http://localhost:5000/api/health
```

Full setup and Git branching instructions are in [docs/SETUP.md](docs/SETUP.md).

---

## Docker Setup Instructions

Ensure Docker Desktop (or the Docker Engine daemon) is running, then run:

```bash
# Build and start the container in detached mode
docker compose up -d --build

# Check container status and health
docker compose ps

# View Gunicorn logs
docker compose logs -f devopshub

# Test the health endpoint
curl http://localhost:5000/api/health

# Stop containers (keeps persistent SQLite volume)
docker compose down
```

See [docs/DOCKER_GUIDE.md](docs/DOCKER_GUIDE.md) for Dockerfile details, non-root permissions, and local Trivy scanning.

---

## GitHub Actions Setup

1. Push this repository to GitHub (see [docs/SETUP.md](docs/SETUP.md)).
2. In your GitHub repository, open **Settings → Secrets and variables → Actions**.
3. Add two **Repository secrets**:
   - `DOCKERHUB_USERNAME`: Your Docker Hub username.
   - `DOCKERHUB_TOKEN`: A Docker Hub Personal Access Token (with Read & Write permissions).
4. Push a commit or open a pull request targeting `main` or `develop` to trigger `.github/workflows/ci-cd.yml`.

See [docs/GITHUB_ACTIONS.md](docs/GITHUB_ACTIONS.md) for full details.

---

## Jenkins Setup

1. Install recommended plugins plus **Docker Pipeline** and **Pipeline: Stage View** in Jenkins.
2. Add Docker Hub credentials in **Manage Jenkins → Credentials** with ID `dockerhub-credentials` (Username with password).
3. Create a **Pipeline** job pointing to your GitHub repository and `Jenkinsfile`.
4. Configure a GitHub webhook pointing to `https://<your-jenkins-host>/github-webhook/`.

See [docs/JENKINS_SETUP.md](docs/JENKINS_SETUP.md) for step-by-step instructions.

---

## Environment Variables

Copy `.env.example` to `.env` if you want to customize runtime variables:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `APP_ENV` | `development` (`production` in Docker) | Active runtime environment label |
| `APP_VERSION` | `1.0.0` | Application version shown in UI and `/api/health` |
| `SECRET_KEY` | `devopshub-local-dev-key` | Flask session/signing secret (override in production) |
| `PORT` | `5000` | HTTP port bound by Flask / Docker |
| `DATABASE_PATH` | `instance/devopshub.db` (`/app/data/devopshub.db` in Docker) | SQLite database file path |
| `SEED_DEMO_DATA` | `true` | Seeds initial DevOps tasks when DB is empty |
| `DOCKER_IMAGE` | `devopshub:1.0.0` | Image name displayed in the Deployment card |
| `GITHUB_ACTIONS_LIVE` | `false` | Set `true` only if connected to live GitHub API telemetry |
| `JENKINS_LIVE` | `false` | Set `true` only if connected to live Jenkins telemetry |

---

## Troubleshooting

- **`port 5000 already in use` (macOS AirPlay Receiver)**: Disable AirPlay Receiver in macOS System Settings or run `PORT=5001 python run.py`.
- **`Cannot connect to the Docker daemon`**: Start Docker Desktop / Docker Engine before running `docker build` or `docker compose up`.
- **Docker Hub push skipped in GitHub Actions**: By design, pushing to Docker Hub only runs on `push` events to `main` (not on pull requests or `develop`).
- **SQLite changes lost when recreating container**: Always use `docker compose down` (not `docker compose down -v`) so the `devopshub_data` named volume is preserved.

---

## Documentation Index

- [Architecture & CI/CD Comparison](docs/ARCHITECTURE.md)
- [Local Setup & Git/GitHub Workflow](docs/SETUP.md)
- [GitHub Actions Guide](docs/GITHUB_ACTIONS.md)
- [Jenkins Pipeline Setup Guide](docs/JENKINS_SETUP.md)
- [Docker & Trivy Security Guide](docs/DOCKER_GUIDE.md)
- [DevOps Workflow & Interview Demo Script](docs/DEVOPS_WORKFLOW.md)
