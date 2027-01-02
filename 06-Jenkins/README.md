# 🔧 Jenkins Notes

Jenkins is an open-source automation server. Teams use it for **CI/CD**: building, testing and deploying code automatically after each change.

## 📌 Before you start

- Know the basics of [Linux](../00-Linux/README.md), [Git](../01-Git/README.md) and [Docker](../03-Docker/README.md).

## 🧭 Lessons

### 🟢 Start here

| # | Lesson | What it covers |
|---|---|---|
| 01 | [Introduction-to-CI-CD-and-Jenkins](01-Introduction-to-CI-CD-and-Jenkins.md) | Why CI/CD, controller and agents, what a pipeline is |
| 02 | [Installation-and-First-Pipeline](02-Installation-and-First-Pipeline.md) | Installing Jenkins, a first pipeline, reading failures, `Jenkinsfile` in Git |

### 🟡 Pipelines

| # | Lesson | What it covers |
|---|---|---|
| 03 | [Declarative-Pipelines-and-Jenkinsfile](03-Declarative-Pipelines-and-Jenkinsfile.md) | Options, parameters, `when`, parallel stages, approval, `post` |
| 04 | [Triggers, Webhooks, Multibranch](04-Triggers%2C%20Webhooks%2C%20Multibranch.md) | Cron, polling, GitHub webhooks, one job per branch and pull request |
| 05 | [Credentials, Plugins, Security](05-Credentials%2C%20Plugins%2C%20Security.md) | Storing secrets, masking and its limits, permissions, security checklist |

### 🔴 Running Jenkins for a team

| # | Lesson | What it covers |
|---|---|---|
| 06 | [Agents-Static, Docker, Kubernetes](06-Agents-Static%2C%20Docker%2C%20Kubernetes.md) | Labels, SSH agents, containers and Pods as agents |
| 07 | [Docker-Images-Build, Scan, Push](07-Docker-Images-Build%2C%20Scan%2C%20Push.md) | A full image pipeline with Trivy, tags and pinned tools |
| 08 | [Shared-Libraries](08-Shared-Libraries.md) | Reusing pipeline code across repositories |
| 09 | [Configuration-as-Code, Backup, Upgrades](09-Configuration-as-Code%2C%20Backup%2C%20Upgrades.md) | Settings in Git, tested backups, safe upgrades, troubleshooting |

### 🎯 Interview

| # | Lesson | What it covers |
|---|---|---|
| 10 | [Interview-Questions](10-Interview-Questions.md) | Questions, scenarios, quick reference and a final exercise |

## 🔗 Jenkins in other notes

- [Docker in CI/CD](../03-Docker/12-Docker-in-CI-CD.md): see "Docker with Jenkins"
- [Ansible: Tower/AWX, CI/CD and containers](../02-Ansible/15-Tower-AWX%2C%20CI-CD%2C%20Containers.md): see "Ansible with Jenkins"
