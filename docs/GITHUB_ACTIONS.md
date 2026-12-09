# GitHub Actions Setup

Workflow file: [`.github/workflows/ci-cd.yml`](../.github/workflows/ci-cd.yml)

## Stages
1. Checkout source code
2. Setup Python 3.12
3. Install `requirements.txt`
4. Run `flake8` code quality check
5. Run `pytest` automated tests
6. Build Docker image
7. Scan image with Trivy (`CRITICAL,HIGH`)
8. Push to Docker Hub (only on `push` to `main`)

## Configure GitHub Secrets
1. Create a Docker Hub Access Token (**Docker Hub → Account Settings → Security → Personal access tokens**).
2. In GitHub repo → **Settings → Secrets and variables → Actions**, add:
   - `DOCKERHUB_USERNAME`: your Docker Hub username
   - `DOCKERHUB_TOKEN`: your Docker Hub token
