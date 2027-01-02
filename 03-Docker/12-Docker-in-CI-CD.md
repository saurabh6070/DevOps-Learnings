# 🚀 Docker in CI/CD

## 1. 🚀 Docker in CI/CD

### 1.1 Docker with GitHub Actions

```yaml
# .github/workflows/docker-build.yml
name: Build and Push Docker Image

on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Login to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}

      - name: Build and Push
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: |
            myuser/myapp:latest
            myuser/myapp:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

### 1.2 Docker with Jenkins

```groovy
pipeline {
    agent any
    environment {
        IMAGE = "myuser/myapp"
        TAG   = "${env.BUILD_NUMBER}"
    }
    stages {
        stage('Build Image') {
            steps {
                sh "docker build -t ${IMAGE}:${TAG} ."
            }
        }
        stage('Test') {
            steps {
                sh "docker run --rm ${IMAGE}:${TAG} npm test"
            }
        }
        stage('Push') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub')]) {
                    sh "docker push ${IMAGE}:${TAG}"
                    sh "docker tag ${IMAGE}:${TAG} ${IMAGE}:latest"
                    sh "docker push ${IMAGE}:latest"
                }
            }
        }
        stage('Deploy') {
            steps {
                sh "docker compose -f docker-compose.prod.yml up -d --force-recreate"
            }
        }
    }
    post {
        always {
            sh "docker image prune -f"
        }
    }
}
```

---
