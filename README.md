# 🚀 DevOps Learnings

Hands-on notes for students learning DevOps, from Linux basics to Kubernetes, AWS and AI-assisted operations. The notes combine theory, commands, labs, assignments with solutions, and interview questions.

## 🗺️ Learning Path

| # | Topic | Start here | What you will learn |
|---|---|---|---|
| 1 | 🐧 Linux | [Study order](00-Linux/README.md) | Commands, users, systemd, storage, networking, servers, hardening |
| 2 | 🌿 Git | [Study order](01-Git/README.md) | Everyday workflow, branching, undoing changes, rebase, Git LFS, sparse checkout, Git security |
| 3 | 🤖 Ansible | [Study order](02-Ansible/README.md) | Configuration management, playbooks, logging, dynamic inventory |
| 4 | 🐳 Docker | [Study order](03-Docker/README.md) | Containers, common commands, networking, container security |
| 5 | ☸️ Kubernetes | [Study order](04-K8s/README.md) | Cluster setup, workloads, security, storage, networking, troubleshooting |
| 6 | 🏗️ Terraform | [Study order](05-Terraform/README.md) | Securing infrastructure as code (no Terraform basics yet) |
| 7 | 🔧 Jenkins | [Study order](06-Jenkins/README.md) | CI/CD, pipelines, webhooks, security, agents, Docker images, shared libraries, backup |
| 8 | 🐙 Argo CD | [Study order](07-ArgoCD/README.md) | GitOps, sync and health, hooks, Helm and Kustomize, projects, ApplicationSets, secrets, full pipeline |
| 9 | ☁️ AWS | [Study order](08-AWS/README.md) | Core services and architecture for Solution Architect preparation |
| 10 | 🔷 Azure | [Study order](09-Azure/README.md) | Identity, networking, VMs, storage, load balancing, databases, AKS, Azure DevOps, monitoring and cost |
| 11 | 🧠 DevOps using AI | [Day-by-day plan](12-DevOps_Using_AI/README.md) | Prompting, local LLMs with Ollama, AI agents, AI in CI/CD, AIOps |

New to DevOps? Follow the table from top to bottom. Linux and Git come first because every later topic relies on them. AWS can be studied earlier: several labs use EC2 machines.

## ☸️ Kubernetes Modules

All Kubernetes notes are in [`04-K8s`](04-K8s/README.md), numbered in study order:

1. [Foundations](04-K8s/01-Introduction.md) (lessons 01–02)
2. [Set up a cluster](04-K8s/03-Setting-Minikube.md) (lessons 03–08)
3. [Objects, Pods and workloads](04-K8s/09-Kubernetes-Objects-Management.md) (lessons 09–13)
4. [Services](04-K8s/14-Networking.md) (lessons 14–15)
5. [Configuration and secrets](04-K8s/16-ConfigMaps%2C%20Secrets%2C%20SecretManager%2C%20Vault.md) (lessons 16–17)
6. [Storage](04-K8s/18-Docker-Storage-and-CSI-Interfaces.md) (lessons 18–23)
7. [Resources and scheduling](04-K8s/24-Requests%2C%20Limits%2C%20LimitRange.md) (lessons 24–29)
8. [Access control](04-K8s/30-ServiceAccounts-and-Tokens.md) (lessons 30–32)
9. [Networking in depth](04-K8s/33-Linux-Networking-Fundamentals.md) (lessons 33–41)
10. [Packaging and operators](04-K8s/42-Helm.md) (lessons 42–43)
11. [Backup and upgrades](04-K8s/44-ETCD-Backup%2C%20Restore%2C%20Troubleshooting.md) (lessons 44–46)
12. [Troubleshooting](04-K8s/47-Pod-Troubleshooting.md) (lessons 47–50)
13. [Monitoring and logging](04-K8s/51-Prometheus-and-Grafana.md) (lessons 51–53)
14. [Advanced topics](04-K8s/54-Istio.md) (lessons 54–56)
15. [Command references](04-K8s/57-Imperative-Commands-Daily-Use.md) (lessons 57–58)

## 🧪 Practice

- **Assignments:** [Git](01-Git/Assignments) and [Ansible](02-Ansible/Assignments). Try each problem before reading its solution.
- **Mini project:** [Local AI log analyser](12-DevOps_Using_AI/Mini-Projects/01-Local-AI-Analyser/README.md), built with Python, Docker and Ollama.
- **Kubernetes:** [Troubleshooting lessons](04-K8s/47-Pod-Troubleshooting.md) (47–50) and [CKA imperative commands](04-K8s/58-Imperative-Commands-for-CKA.md).

## 🎯 Interview Preparation

- [Git questions](01-Git/18-Interview-Questions.md)
- [Ansible questions](02-Ansible/17-Interview-Questions.md)
- [AWS questions](08-AWS/18-Interview-Questions.md)

## 🔐 DevSecOps Track

Security notes for each tool: [Git](01-Git/16-DevSecOps-Git.md) → [Docker](03-Docker/11-Container-Security.md) → [Kubernetes](04-K8s/55-DevSecOps-Kubernetes.md) → [Terraform](05-Terraform/01-IaC-Security-and-Terraform-Basics.md)

## 💻 Getting Started

```bash
git clone https://github.com/saurabh6070/DevOps-Learnings.git
cd DevOps-Learnings
```

Read the notes on GitHub or in any Markdown viewer. The AWS notes contain Mermaid diagrams, which GitHub renders automatically.

For the labs, use a Linux machine or VM (most commands assume Ubuntu). Some labs also need an AWS account.

> ⚠️ **Lab safety**
> - Cloud resources such as EC2 and EKS can cost money. Delete them when you finish.
> - Run commands on a practice machine, never on production.
> - Replace sample IPs, passwords and keys with your own, and never commit real credentials.

## 🚧 In Progress

- Kubernetes setup guides for AKS, GKE and Kind
- Terraform fundamentals
- The AI plan is titled 30 days and currently covers days 1–25
