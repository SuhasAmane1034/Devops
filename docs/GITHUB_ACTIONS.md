# GitHub Actions CI/CD Guide

The workflow file is located at [`.github/workflows/ci-cd.yml`](../.github/workflows/ci-cd.yml).

---

## 1. Triggers

The pipeline runs automatically on:
- `push` to `main` or `develop`
- `pull_request` targeting `main` or `develop`

This ensures every pull request is linted, tested, built into a container, and scanned by Trivy **before** merging, while Docker Hub publishing happens **only** on pushes/merges to `main`.

---

## 2. Pipeline Stages

| Stage | Action / Command | Purpose |
| :--- | :--- | :--- |
| 1. Checkout | `actions/checkout@v4` | Fetches repository source |
| 2. Set Up Python | `actions/setup-python@v5` | Installs Python 3.12 with pip cache |
| 3. Install Dependencies | `pip install -r requirements.txt` | Installs Flask, Gunicorn, Pytest, Flake8 |
| 4. Code Quality | `flake8 app tests run.py` | Enforces PEP8 and catches code defects |
| 5. Automated Tests | `pytest -v` | Runs 11 unit and API integration tests |
| 6. Docker Build | `docker/build-push-action@v6` | Builds local image tagged with commit SHA |
| 7. Trivy Scan | `aquasecurity/trivy-action@0.28.0` | Fails build if `HIGH` or `CRITICAL` fixable CVEs exist |
| 8. Docker Hub Push | `docker/login-action@v3` + push | Publishes `:latest` and `:<sha>` on `main` only |

---

## 3. Configuring Required GitHub Secrets

Never commit Docker Hub passwords or tokens in YAML or Python code. Configure them as encrypted GitHub Secrets:

1. Generate a Docker Hub Access Token:
   - Log in to [Docker Hub](https://hub.docker.com/).
   - Go to **Account Settings → Security → Personal access tokens**.
   - Click **Generate new token**, give it **Read & Write** permissions, and copy the token.
2. Add Secrets in GitHub:
   - Open your repository on GitHub → **Settings → Secrets and variables → Actions**.
   - Click **New repository secret** and add:
     - Name: `DOCKERHUB_USERNAME` | Value: `<your-dockerhub-username>`
     - Name: `DOCKERHUB_TOKEN` | Value: `<your-dockerhub-access-token>`

---

## 4. Recommended Branch Protection Rules

In **Settings → Branches → Add branch protection rule** for `main`:
- Enable **Require a pull request before merging**.
- Enable **Require status checks to pass before merging** and select `Lint, Test, Build, Trivy Scan & Publish`.
- Disable direct force-pushes to `main`.
