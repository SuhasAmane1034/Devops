# Jenkins Setup Guide

Pipeline file: [`Jenkinsfile`](../Jenkinsfile)

## 1. Install Plugins
In **Manage Jenkins → Plugins**, install:
- **Git**, **GitHub Integration**, **Pipeline**, **Docker Pipeline**, **Credentials Binding**

Make sure `python3`, `docker`, `docker compose`, and `trivy` are installed on the Jenkins agent.

## 2. Add Docker Hub Credentials
1. Go to **Manage Jenkins → Credentials → System → Global credentials**.
2. Click **Add Credentials** → **Username with password**.
3. Enter your Docker Hub username & token, and set **ID** to `dockerhub-credentials`.

## 3. Create Pipeline Job & Connect GitHub
1. Click **New Item → Pipeline** (`DevOpsHub`).
2. Under **Build Triggers**, check **GitHub hook trigger for GITScm polling**.
3. Under **Pipeline**, choose **Pipeline script from SCM → Git**, paste your GitHub repo URL, set branch `*/main`, and Script Path `Jenkinsfile`.

## 4. Configure GitHub Webhook
In GitHub repo → **Settings → Webhooks → Add webhook**:
- **Payload URL**: `http://<your-jenkins-host>:8080/github-webhook/`
- **Content type**: `application/json`
- **Events**: `Just the push event`
