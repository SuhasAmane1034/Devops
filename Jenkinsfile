// Declarative Jenkins Pipeline for DevOpsHub – End-to-End CI/CD Automation Platform
pipeline {
    agent any

    options {
        // Keep the last 15 build records to conserve Jenkins disk space
        buildDiscarder(logRotator(numToKeepStr: '15'))
        // Fail fast if any pipeline execution hangs beyond 20 minutes
        timeout(time: 20, unit: 'MINUTES')
        // Add timestamps to console logs for easier debugging
        timestamps()
    }

    environment {
        // Non-sensitive configuration values; secrets are injected via Jenkins Credentials
        APP_NAME      = 'devopshub'
        VENV_DIR      = '.venv'
        DOCKERHUB_ID  = 'dockerhub-credentials'
        IMAGE_TAG     = "${env.BUILD_NUMBER}"
    }

    stages {
        // Stage 1: Clone the GitHub repository configured in the Jenkins job
        stage('Checkout') {
            steps {
                echo '==> [Stage 1/8] Checking out source code from Git repository...'
                checkout scm
                sh 'git log -1 --oneline || true'
            }
        }

        // Stage 2: Create an isolated Python virtual environment and install dependencies
        stage('Install Dependencies') {
            steps {
                echo '==> [Stage 2/8] Installing Python dependencies...'
                sh '''
                    python3 -m venv ${VENV_DIR}
                    ${VENV_DIR}/bin/python -m pip install --upgrade pip
                    ${VENV_DIR}/bin/pip install -r requirements.txt
                '''
            }
        }

        // Stage 3: Enforce PEP8 and static code quality checks with flake8
        stage('Code Quality') {
            steps {
                echo '==> [Stage 3/8] Running flake8 code quality checks...'
                sh '${VENV_DIR}/bin/flake8 app tests run.py'
            }
        }

        // Stage 4: Run automated Pytest suite and generate JUnit XML test report
        stage('Unit Testing') {
            steps {
                echo '==> [Stage 4/8] Executing Pytest suite...'
                sh '''
                    mkdir -p reports
                    ${VENV_DIR}/bin/pytest -v --junitxml=reports/junit.xml
                '''
            }
        }

        // Stage 5: Build the production Docker image using the root Dockerfile
        stage('Docker Build') {
            steps {
                echo '==> [Stage 5/8] Building Docker container image...'
                sh '''
                    docker build -t ${APP_NAME}:${IMAGE_TAG} -t ${APP_NAME}:latest .
                '''
            }
        }

        // Stage 6: Scan the built Docker image for HIGH/CRITICAL CVEs using Trivy
        stage('Security Scan') {
            steps {
                echo '==> [Stage 6/8] Scanning Docker image with Trivy...'
                sh '''
                    trivy image --exit-code 1 --ignore-unfixed --severity HIGH,CRITICAL ${APP_NAME}:${IMAGE_TAG}
                '''
            }
        }

        // Stage 7: Authenticate with Docker Hub securely via Jenkins Credentials and push image
        stage('Docker Push') {
            when {
                // Publish images only from main branch builds
                anyOf {
                    branch 'main'
                    expression { return env.GIT_BRANCH == 'origin/main' || env.GIT_BRANCH == 'main' }
                }
            }
            steps {
                echo '==> [Stage 7/8] Pushing verified image to Docker Hub...'
                withCredentials([usernamePassword(
                    credentialsId: "${DOCKERHUB_ID}",
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker tag ${APP_NAME}:${IMAGE_TAG} ${DOCKER_USER}/${APP_NAME}:${IMAGE_TAG}
                        docker tag ${APP_NAME}:latest ${DOCKER_USER}/${APP_NAME}:latest
                        docker push ${DOCKER_USER}/${APP_NAME}:${IMAGE_TAG}
                        docker push ${DOCKER_USER}/${APP_NAME}:latest
                        docker logout
                    '''
                }
            }
        }

        // Stage 8: Deploy the containerized application with Docker Compose and verify health
        stage('Deployment') {
            steps {
                echo '==> [Stage 8/8] Deploying DevOpsHub via Docker Compose...'
                sh '''
                    APP_VERSION=1.0.${BUILD_NUMBER} docker compose up -d --build
                    sleep 5
                    curl -sf http://localhost:5000/api/health
                '''
            }
        }
    }

    post {
        always {
            // Publish Pytest JUnit results even if later stages fail
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
            // Clean up local untagged build artifacts if needed
            echo "Pipeline execution completed for build #${env.BUILD_NUMBER}."
        }
        success {
            echo "SUCCESS: DevOpsHub build #${env.BUILD_NUMBER} passed all checks and deployed cleanly."
            // Optional notification hook (configure Slack/Email plugin in Jenkins to enable):
            // slackSend(color: 'good', message: "DevOpsHub Build #${env.BUILD_NUMBER} SUCCEEDED")
        }
        failure {
            echo "FAILURE: DevOpsHub build #${env.BUILD_NUMBER} failed. Inspect stage logs above."
            // Optional notification hook:
            // slackSend(color: 'danger', message: "DevOpsHub Build #${env.BUILD_NUMBER} FAILED")
        }
    }
}
