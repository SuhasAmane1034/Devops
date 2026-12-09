# Jenkins CI/CD Setup Guide

This guide walks through configuring Jenkins to run the declarative pipeline defined in [`Jenkinsfile`](../Jenkinsfile).

---

## 1. Prerequisites on the Jenkins Agent / Host

Ensure the Jenkins build agent has the following tools installed and accessible to the `jenkins` user:
- **Git** (`git --version`)
- **Python 3.11+** with `venv` (`python3 -m venv --help`)
- **Docker** & **Docker Compose** (`usermod -aG docker jenkins` on Linux)
- **Trivy CLI** (Aqua Security):

```bash
# Ubuntu / Debian Trivy installation
sudo apt-get update && sudo apt-get install -y wget apt-transport-https gnupg lsb-release
wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo gpg --dearmor -o /usr/share/keyrings/trivy.gpg
echo "deb [signed-by=/usr/share/keyrings/trivy.gpg] https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee /etc/apt/sources.list.d/trivy.list
sudo apt-get update && sudo apt-get install -y trivy
```

---

## 2. Install Required Jenkins Plugins

Open **Manage Jenkins → Plugins → Available plugins** and install:
1. **Git** (`git`)
2. **GitHub Integration** (`github`)
3. **Pipeline** (`workflow-aggregator`)
4. **Pipeline: Stage View** (`pipeline-stage-view`)
5. **Docker Pipeline** (`docker-workflow`)
6. **Credentials Binding** (`credentials-binding`)
7. **Timestamper** (`timestamper`)
8. **JUnit** (`junit`)

Restart Jenkins after installing plugins if prompted.

---

## 3. Configure Jenkins Credentials Securely

The `Jenkinsfile` expects a credential ID named `dockerhub-credentials`:

1. Navigate to **Manage Jenkins → Credentials → System → Global credentials (unrestricted)**.
2. Click **Add Credentials**.
3. Set the following fields:
   - **Kind**: `Username with password`
   - **Scope**: `Global`
   - **Username**: `<your-dockerhub-username>`
   - **Password**: `<your-dockerhub-personal-access-token>`
   - **ID**: `dockerhub-credentials`
   - **Description**: `Docker Hub Push Token for DevOpsHub`
4. Click **Create**.

If your GitHub repository is private, also add a `github-token` credential (Kind: `Username with password`, Password: GitHub PAT) and select it in the Pipeline SCM configuration.

---

## 4. Create the Pipeline Job & Connect GitHub

1. From the Jenkins dashboard, click **New Item**.
2. Enter name `DevOpsHub-Pipeline`, select **Pipeline**, and click **OK**.
3. Under **General**:
   - Check **GitHub project** and enter `https://github.com/<your-username>/devopshub/`.
4. Under **Build Triggers**:
   - Check **GitHub hook trigger for GITScm polling**.
5. Under **Pipeline**:
   - **Definition**: `Pipeline script from SCM`
   - **SCM**: `Git`
   - **Repository URL**: `https://github.com/<your-username>/devopshub.git`
   - **Branches to build**: `*/main` (or add `*/develop` for testing)
   - **Script Path**: `Jenkinsfile`
6. Click **Save**, then click **Build Now** for your initial verification run.

---

## 5. Configure the GitHub Webhook

1. Open your GitHub repository → **Settings → Webhooks → Add webhook**.
2. **Payload URL**: `http://<your-jenkins-public-host>:8080/github-webhook/`
   - *Tip for local laptops*: Use a tunnel such as `ngrok http 8080` and supply the HTTPS ngrok URL (`https://<id>.ngrok-free.app/github-webhook/`).
3. **Content type**: `application/json`
4. **Which events would you like to trigger this webhook?**: `Just the push event`.
5. Ensure **Active** is checked and click **Add webhook**.

Push a test commit to GitHub and verify Jenkins triggers a new build automatically.

---

## 6. Troubleshooting

- **`permission denied while trying to connect to the Docker daemon socket`**: Add the `jenkins` user to the `docker` group (`sudo usermod -aG docker jenkins`) and restart the Jenkins service.
- **`trivy: command not found`**: Install Trivy on the Jenkins agent and confirm `which trivy` is in Jenkins' `$PATH`.
- **Webhook returns 403 / timeout**: Confirm Jenkins is reachable from GitHub (public IP or tunnel) and the URL ends with a trailing slash `/github-webhook/`.
