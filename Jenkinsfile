// Declarative Jenkins Pipeline for DevOpsHub
pipeline {
    agent any

    environment {
        APP_NAME  = 'devopshub'
        IMAGE_TAG = "${env.BUILD_NUMBER}"
    }

    stages {
        // 1. Clone source code from GitHub
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        // 2. Create Python virtual environment and install packages
        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        // 3. Check Python code style with Flake8
        stage('Code Quality') {
            steps {
                sh '.venv/bin/flake8 app tests run.py'
            }
        }

        // 4. Run automated unit tests with Pytest
        stage('Unit Testing') {
            steps {
                sh '.venv/bin/pytest -v'
            }
        }

        // 5. Build the Docker image
        stage('Docker Build') {
            steps {
                sh 'docker build -t ${APP_NAME}:${IMAGE_TAG} -t ${APP_NAME}:latest .'
            }
        }

        // 6. Scan the Docker image for HIGH/CRITICAL vulnerabilities using Trivy
        stage('Security Scan') {
            steps {
                sh 'trivy image --exit-code 1 --ignore-unfixed --severity HIGH,CRITICAL ${APP_NAME}:${IMAGE_TAG}'
            }
        }

        // 7. Push image to Docker Hub using Jenkins Credentials
        stage('Docker Push') {
            when {
                branch 'main'
            }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker tag ${APP_NAME}:${IMAGE_TAG} ${DOCKER_USER}/${APP_NAME}:latest
                        docker push ${DOCKER_USER}/${APP_NAME}:latest
                        docker logout
                    '''
                }
            }
        }

        // 8. Deploy container locally with Docker Compose
        stage('Deployment') {
            steps {
                sh 'docker compose up -d --build'
            }
        }
    }

    post {
        success {
            echo "Build #${env.BUILD_NUMBER} succeeded and deployed."
        }
        failure {
            echo "Build #${env.BUILD_NUMBER} failed. Check stage logs."
        }
    }
}
