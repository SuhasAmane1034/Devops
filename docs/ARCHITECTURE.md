# DevOpsHub Architecture

## GitHub Actions Pipeline
```mermaid
flowchart LR
    A[Developer] --> B[Git / GitHub]
    B --> C[GitHub Actions]
    C --> D[Flake8 + Pytest]
    D --> E[Docker Build]
    E --> F[Trivy Scan]
    F -->|main branch| G[Docker Hub]
    G --> H[Deployment]
```

## Jenkins Pipeline
```mermaid
flowchart LR
    A[GitHub] -->|Webhook| B[Jenkins]
    B --> C[Jenkinsfile]
    C --> D[Flake8 + Pytest]
    D --> E[Docker Build]
    E --> F[Trivy Scan]
    F -->|Credentials| G[Docker Hub]
    G --> H[Docker Compose Deploy]
```

## GitHub Actions vs. Jenkins
- **GitHub Actions**: Managed cloud runners, zero server upkeep, native PR checks via `.github/workflows/ci-cd.yml`.
- **Jenkins**: Self-hosted automation server, full plugin/network control via `Jenkinsfile` and webhooks.
- **Using Both Together**: Use GitHub Actions for fast PR validation (lint, Pytest, Trivy) and Jenkins for internal/on-prem Docker Compose deployment after merging to `main`.
