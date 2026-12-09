"""Runtime DevOps, Git, container, and pipeline blueprint metadata."""

from datetime import datetime, timezone
import os
import platform
import socket
import subprocess
import time
from typing import Any, Dict, List

_PROCESS_START_EPOCH = time.time()
_PROCESS_START_ISO = datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _run_git_command(args: List[str], repo_root: str) -> str:
    """Run a read-only git command safely, returning empty string on error."""
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    return ""


def get_git_info(repo_root: str) -> Dict[str, Any]:
    """Read local Git repository metadata when available, with env fallbacks."""
    branch = os.environ.get("GIT_BRANCH") or _run_git_command(
        ["rev-parse", "--abbrev-ref", "HEAD"], repo_root
    )
    commit_sha = os.environ.get("GIT_COMMIT") or _run_git_command(
        ["rev-parse", "--short", "HEAD"], repo_root
    )
    commit_msg = os.environ.get("GIT_COMMIT_MESSAGE") or _run_git_command(
        ["log", "-1", "--pretty=%s"], repo_root
    )
    remote_url = os.environ.get("GIT_REMOTE_URL") or _run_git_command(
        ["config", "--get", "remote.origin.url"], repo_root
    )
    has_git = bool(branch or commit_sha)

    return {
        "repository": "DevOpsHub",
        "detected": has_git,
        "branch": branch or "Not initialized (run git init)",
        "commit": commit_sha or "N/A",
        "last_commit_message": commit_msg or "No commits recorded yet",
        "remote_url": remote_url or "Not linked to GitHub remote yet",
    }


def get_pipeline_blueprints() -> Dict[str, Any]:
    """Return declared CI/CD workflow stages.

    Clearly marks statuses as static blueprint/sample data unless live CI/CD
    integration variables are explicitly configured.
    """
    github_live = os.environ.get("GITHUB_ACTIONS_LIVE", "").lower() == "true"
    jenkins_live = os.environ.get("JENKINS_LIVE", "").lower() == "true"

    github_stages = [
        {
            "order": 1,
            "name": "Checkout Source",
            "tool": "actions/checkout@v4",
            "state": "blueprint",
        },
        {
            "order": 2,
            "name": "Setup Python",
            "tool": "actions/setup-python@v5",
            "state": "blueprint",
        },
        {
            "order": 3,
            "name": "Install Dependencies",
            "tool": "pip",
            "state": "blueprint",
        },
        {
            "order": 4,
            "name": "Code Quality (Lint)",
            "tool": "flake8",
            "state": "blueprint",
        },
        {
            "order": 5,
            "name": "Automated Tests",
            "tool": "pytest",
            "state": "blueprint",
        },
        {
            "order": 6,
            "name": "Docker Image Build",
            "tool": "docker/build-push-action",
            "state": "blueprint",
        },
        {
            "order": 7,
            "name": "Trivy Security Scan",
            "tool": "aquasecurity/trivy-action",
            "state": "blueprint",
        },
        {
            "order": 8,
            "name": "Push to Docker Hub",
            "tool": "main branch only",
            "state": "blueprint",
        },
    ]

    jenkins_stages = [
        {"order": 1, "name": "Checkout", "tool": "GitSCM", "state": "blueprint"},
        {
            "order": 2,
            "name": "Install Dependencies",
            "tool": "venv + pip",
            "state": "blueprint",
        },
        {"order": 3, "name": "Code Quality", "tool": "flake8", "state": "blueprint"},
        {
            "order": 4,
            "name": "Unit Testing",
            "tool": "pytest + JUnit",
            "state": "blueprint",
        },
        {"order": 5, "name": "Docker Build", "tool": "docker build", "state": "blueprint"},
        {"order": 6, "name": "Security Scan", "tool": "trivy image", "state": "blueprint"},
        {
            "order": 7,
            "name": "Docker Push",
            "tool": "Jenkins Credentials",
            "state": "blueprint",
        },
        {
            "order": 8,
            "name": "Deployment",
            "tool": "docker compose up -d",
            "state": "blueprint",
        },
    ]

    return {
        "is_live_ci_connected": github_live or jenkins_live,
        "status_label": (
            "Live CI Connected"
            if (github_live or jenkins_live)
            else "Blueprint / Sample Mode (Live CI Not Connected)"
        ),
        "notice": (
            "Live GitHub Actions and Jenkins API webhooks are not connected to this "
            "local instance. The stages below reflect the actual pipeline definitions in "
            ".github/workflows/ci-cd.yml and Jenkinsfile."
        ),
        "github_actions": {
            "workflow_file": ".github/workflows/ci-cd.yml",
            "trigger": "push & pull_request (main, develop)",
            "configured": github_live,
            "latest_build_status": os.environ.get(
                "GITHUB_BUILD_STATUS", "Sample Blueprint (Not Run Remotely)"
            ),
            "stages": github_stages,
        },
        "jenkins": {
            "pipeline_file": "Jenkinsfile",
            "trigger": "GitHub Webhook / SCM Poll",
            "configured": jenkins_live,
            "latest_build_status": os.environ.get(
                "JENKINS_BUILD_STATUS", "Sample Blueprint (Not Run on Jenkins)"
            ),
            "stages": jenkins_stages,
        },
    }


def get_deployment_info(app_config: Dict[str, Any], db_healthy: bool) -> Dict[str, Any]:
    """Return runtime deployment, container, and database status."""
    in_container = os.path.exists("/.dockerenv") or (
        os.environ.get("RUNNING_IN_DOCKER", "").lower() == "true"
    )
    uptime_seconds = int(max(0, time.time() - _PROCESS_START_EPOCH))
    db_path = app_config.get("DATABASE_PATH", "")

    return {
        "app_name": "DevOpsHub",
        "version": app_config.get("APP_VERSION", "1.0.0"),
        "environment": app_config.get("APP_ENV", "development"),
        "runtime": "Docker Container (Gunicorn WSGI)" if in_container else "Local Python / Flask",
        "container_detected": in_container,
        "container_health": "healthy" if db_healthy else "degraded",
        "hostname": socket.gethostname(),
        "python_version": platform.python_version(),
        "docker_image": os.environ.get("DOCKER_IMAGE", "devopshub:1.0.0"),
        "database_engine": "SQLite 3",
        "database_path": db_path,
        "database_connected": db_healthy,
        "started_at": _PROCESS_START_ISO,
        "last_deployed_at": os.environ.get("DEPLOYED_AT", _PROCESS_START_ISO),
        "uptime_seconds": uptime_seconds,
    }
