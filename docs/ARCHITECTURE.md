# DevOpsHub Architecture & CI/CD Design

## 1. Application Architecture

DevOpsHub follows a clean three-tier monolithic web architecture packaged inside a single hardened container:

```mermaid
flowchart TB
    Browser["Browser UI (Bootstrap 5 + Vanilla JS)"] -->|HTTP / REST JSON| Gunicorn["Gunicorn WSGI Server :5000"]
    Gunicorn --> Flask["Flask App Factory (app/__init__.py)"]
    Flask --> Routes["HTTP & REST Blueprints (app/routes.py)"]
    Routes --> Models["Task Persistence (app/models.py)"]
    Routes --> Telemetry["Git & Pipeline Telemetry (app/devops_info.py)"]
    Models --> SQLite[("SQLite DB (/app/data/devopshub.db)")]
```

---

## 2. GitHub Actions CI/CD Pipeline

The cloud-native workflow in `.github/workflows/ci-cd.yml` runs automatically on every push and pull request to `main` and `develop`:

```mermaid
flowchart LR
    Dev[Developer] -->|git push / PR| Git[Git]
    Git --> GH[GitHub]
    GH --> GHA[GitHub Actions]
    GHA --> Tests[Automated Tests & Flake8]
    Tests --> Build[Docker Build]
    Build --> Trivy[Trivy Security Scan]
    Trivy -->|main branch merge| Hub[Docker Hub]
    Hub --> Deploy[Deployment]
```

### Stage Breakdown
1. **Checkout Source Code**: Clones the commit using `actions/checkout@v4`.
2. **Set Up Python**: Provisions Python 3.12 with pip dependency caching.
3. **Install Dependencies**: Installs packages from `requirements.txt`.
4. **Code Quality Checks**: Runs `flake8 app tests run.py` to enforce style and catch unused imports/syntax issues.
5. **Automated Tests**: Executes `pytest -v` against an isolated temporary SQLite database.
6. **Docker Image Build**: Builds the production image using Buildx and caches layers in GitHub Actions cache.
7. **Trivy Security Scan**: Scans the built image (`aquasecurity/trivy-action`) for `CRITICAL` and `HIGH` vulnerabilities (`exit-code: 1`).
8. **Push to Docker Hub**: Runs **only** on `push` to `main`, authenticating with `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` secrets.

---

## 3. Jenkins CI/CD Pipeline (Self-Hosted Alternative)

The declarative pipeline in `Jenkinsfile` provides an enterprise self-hosted CI/CD workflow:

```mermaid
flowchart LR
    GH[GitHub] -->|Webhook| JK[Jenkins]
    JK --> JF[Jenkinsfile]
    JF --> Test[Lint & Pytest]
    Test --> Build[Docker Build]
    Build --> Scan[Trivy Security Scan]
    Scan -->|Credentials| Hub[Docker Hub]
    Hub --> Compose[Docker Compose Deployment]
```

### Stage Breakdown
1. **Checkout**: Pulls repository source via Jenkins SCM.
2. **Install Dependencies**: Creates `.venv` and installs `requirements.txt`.
3. **Code Quality**: Runs `flake8`.
4. **Unit Testing**: Runs `pytest --junitxml=reports/junit.xml` and publishes test trends in Jenkins.
5. **Docker Build**: Tags images with `${BUILD_NUMBER}` and `latest`.
6. **Security Scan**: Runs `trivy image` against the newly built tag.
7. **Docker Push**: Uses `withCredentials` (`dockerhub-credentials`) on `main` branch builds.
8. **Deployment**: Executes `docker compose up -d --build` and checks `/api/health`.

---

## 4. GitHub Actions vs. Jenkins (and Using Both Together)

| Dimension | GitHub Actions | Jenkins |
| :--- | :--- | :--- |
| **Hosting Model** | Managed SaaS runners hosted by GitHub | Self-hosted controller/agent infrastructure |
| **Setup & Maintenance** | Zero server maintenance; YAML in `.github/workflows/` | Requires server provisioning, plugin updates, and backups |
| **Trigger Mechanism** | Native GitHub events (`push`, `pull_request`) | Webhooks or SCM polling |
| **Secrets Management** | GitHub Repository / Environment Secrets | Jenkins Credentials Store (`withCredentials`) |
| **Best Strength** | Fast PR checks, tight GitHub UI integration | On-prem deployments, custom hardware, legacy enterprise networks |

### How Both Work Together in One Project
Many engineering organizations use **both** tools in a complementary hybrid pattern:
- **GitHub Actions** acts as the **fast PR quality gate**—running `flake8`, `pytest`, Docker build, and Trivy scanning directly inside GitHub before code is ever merged.
- **Jenkins** acts as the **internal CD/deployment engine** behind a corporate firewall or staging host—triggered by a webhook on `main` to build, scan, publish, and run `docker compose up -d` on private servers without exposing SSH ports to the public internet.
