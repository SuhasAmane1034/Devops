# Local Setup & GitHub Workflow

## 1. Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flake8 app tests run.py
pytest -v
python run.py
```

## 2. Git Branches & Commit Conventions
```bash
git init -b main
git add .
git commit -m "chore: initialize DevOpsHub project"
git checkout -b develop
```

Recommended commit prefixes:
- `feat:` new feature (`feat: add task priority filter`)
- `fix:` bug fix (`fix: validate empty task title`)
- `test:` tests (`test: add task CRUD cases`)
- `ci:` pipeline changes (`ci: add Trivy scan step`)
- `docs:` documentation updates

## 3. Feature Branch & Push to GitHub
```bash
# Work on a feature branch
git checkout -b feature/my-change
git add .
git commit -m "feat: update task dashboard"

# Link GitHub repo and push branches
git remote add origin https://github.com/<username>/devopshub.git
git push -u origin main
git push -u origin develop
git push -u origin feature/my-change
```

Open a Pull Request on GitHub from `feature/my-change` → `develop`, and later `develop` → `main`.
