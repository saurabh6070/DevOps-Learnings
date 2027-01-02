# 🔄 Tower/AWX, CI/CD and Containers

## 1. 🖥️ Ansible Tower / AWX

**Ansible Tower** (commercial) and **AWX** (open-source upstream) provide an **enterprise web UI** and API layer on top of Ansible.

### 1.1 Key Features

| Feature | Description |
|---------|-------------|
| 🖥️ **Web UI** | Visual dashboard to run playbooks, view results |
| 👥 **RBAC** | Role-Based Access Control — control who can run what |
| 📅 **Job Scheduling** | Schedule playbooks to run at specific times |
| 🔌 **REST API** | Trigger automation via API from any tool |
| 📊 **Audit Logging** | Full history of who ran what and when |
| 🔐 **Credential Management** | Securely store SSH keys, cloud credentials |
| 📦 **Inventory Sync** | Auto-sync dynamic inventories |
| 🔔 **Notifications** | Slack, email, webhook alerts on job completion |

### 1.2 AWX Setup (Docker)

```bash
# Install AWX using Docker Compose:
git clone https://github.com/ansible/awx.git
cd awx/tools/docker-compose
make docker-compose
```

### 1.3 Tower vs AWX

| | Ansible Tower | AWX |
|--|--------------|-----|
| **Type** | Commercial (Red Hat) | Open-source |
| **Support** | ✅ Enterprise support | Community |
| **Updates** | Stable, tested releases | Frequent, less stable |
| **Cost** | Paid subscription | Free |

---

## 2. 🔄 Ansible with CI/CD

Ansible integrates seamlessly with CI/CD pipelines to automate deployments.

### 2.1 Ansible with Jenkins

```groovy
// Jenkinsfile
pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps {
                git 'https://github.com/myorg/myapp.git'
            }
        }
        stage('Build') {
            steps {
                sh 'docker build -t myapp:${BUILD_NUMBER} .'
            }
        }
        stage('Deploy with Ansible') {
            steps {
                sh """
                    ansible-playbook -i inventory/production \
                      -e "image_tag=${BUILD_NUMBER}" \
                      --vault-password-file ~/.vault_pass \
                      deploy.yml
                """
            }
        }
    }
    post {
        failure {
            sh 'ansible-playbook rollback.yml'
        }
    }
}
```

### 2.2 Ansible with GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy with Ansible

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Install Ansible
        run: pip3 install ansible

      - name: Setup SSH Key
        run: |
          mkdir -p ~/.ssh
          echo "${{ secrets.SSH_PRIVATE_KEY }}" > ~/.ssh/id_rsa
          chmod 600 ~/.ssh/id_rsa

      - name: Deploy
        run: |
          ansible-playbook -i inventory/production \
            -e "version=${{ github.sha }}" \
            deploy.yml
        env:
          ANSIBLE_VAULT_PASSWORD: ${{ secrets.VAULT_PASSWORD }}
```

### 2.3 Ansible with GitLab CI

```yaml
# .gitlab-ci.yml
stages:
  - test
  - deploy

deploy_production:
  stage: deploy
  image: python:3.11
  before_script:
    - pip install ansible
    - mkdir -p ~/.ssh
    - echo "$SSH_PRIVATE_KEY" > ~/.ssh/id_rsa
    - chmod 600 ~/.ssh/id_rsa
  script:
    - ansible-playbook -i inventory/production deploy.yml
  only:
    - main
  environment:
    name: production
```

---

## 3. 🐳 Ansible with Containers

### 3.1 Managing Docker with Ansible

```yaml
---
- name: Deploy Docker Application
  hosts: dockerhosts
  become: yes

  tasks:
    - name: Install Docker
      apt:
        name: docker.io
        state: present

    - name: Pull Docker image
      docker_image:
        name: myapp
        tag: "{{ image_tag }}"
        source: pull

    - name: Run container
      docker_container:
        name: myapp
        image: "myapp:{{ image_tag }}"
        state: started
        restart_policy: always
        ports:
          - "8080:8080"
        env:
          DB_HOST: "{{ db_host }}"
          APP_ENV: production
        volumes:
          - /opt/myapp/logs:/app/logs

    - name: Remove old containers
      docker_container:
        name: myapp-old
        state: absent
```

### 3.2 Ansible with Kubernetes

```yaml
---
- name: Deploy to Kubernetes
  hosts: localhost
  gather_facts: no

  tasks:
    - name: Apply Kubernetes manifest
      kubernetes.core.k8s:
        state: present
        definition:
          apiVersion: apps/v1
          kind: Deployment
          metadata:
            name: myapp
            namespace: production
          spec:
            replicas: 3
            selector:
              matchLabels:
                app: myapp
            template:
              spec:
                containers:
                  - name: myapp
                    image: "myapp:{{ image_tag }}"

    - name: Wait for rollout
      kubernetes.core.k8s_rollout_status:
        name: myapp
        namespace: production
```

---
