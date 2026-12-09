# Local Setup, Git Branching, and GitHub Push Guide

## 1. Prerequisites

- Python 3.11+ (`python3 --version`)
- Git (`git --version`)
- Optional for containers: Docker & Docker Compose

---

## 2. Local Python Setup

```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment (macOS/Linux)
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run static code quality checks
flake8 app tests run.py

# Run automated Pytest suite
pytest -v

# Start the application locally
python run.py
```

Visit **http://localhost:5000** in your browser.

---

## 3. Git Repository & Branching Workflow

Follow a clean **Git Flow / Feature Branch** model with `main`, `develop`, and short-lived `feature/*` branches.

### Initialize Git and Create `main` & `develop`

```bash
# Initialize repository with main as default branch
git init -b main

# Stage all project files
git add .

# Verify staged files (ensure .venv, .env, and instance/*.db are ignored)
git status

# Create initial commit on main
git commit -m "chore: initialize DevOpsHub Flask app, CI/CD pipelines, Docker, and docs"

# Create and switch to develop branch
git checkout -b develop
```

### Feature Branch Workflow

```bash
# 1. Start a new feature from up-to-date develop
git checkout develop
git checkout -b feature/task-priority-filter

# 2. Make changes, then run quality checks and tests before committing
flake8 app tests run.py
pytest -v

# 3. Commit using Conventional Commit format
git add app/ tests/
git commit -m "feat(tasks): add priority filter validation and regression tests"
```

### Recommended Commit Message Conventions

Use [Conventional Commits](https://www.conventionalcommits.org/) so changelogs and CI logs stay readable:
- `feat(tasks): add inline status transition API`
- `fix(docker): run gunicorn as non-root appuser`
- `test(api): add invalid payload validation cases`
- `ci(actions): add trivy critical vulnerability gate`
- `docs(jenkins): document github webhook setup`
- `chore(deps): pin flask and pytest versions`

---

## 4. Pushing to GitHub & Pull Request Workflow

```bash
# 1. Create an empty repository named "devopshub" on GitHub (do not initialize README there)

# 2. Link your local repository to GitHub
git remote add origin https://github.com/<your-github-username>/devopshub.git

# 3. Push main and develop branches
git push -u origin main
git push -u origin develop

# 4. Push your feature branch
git push -u origin feature/task-priority-filter
```

### Pull Request Workflow
1. On GitHub, open a **Pull Request** from `feature/task-priority-filter` → `develop`.
2. GitHub Actions automatically runs `.github/workflows/ci-cd.yml` (lint, Pytest, Docker build, Trivy scan).
3. Review the diff and verify all status checks pass before merging.
4. Once `develop` is ready for release, open a Pull Request from `develop` → `main`.
5. Merging into `main` triggers the **Push to Docker Hub** step in GitHub Actions.
