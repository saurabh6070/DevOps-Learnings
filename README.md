# 🚀 DevOps Learnings

Hands-on notes for students learning DevOps, from Linux basics to Kubernetes, AWS and AI-assisted operations. The notes combine theory, commands, labs, assignments with solutions, and interview questions.

## 🗺️ Learning Path

| # | Topic | Start here | What you will learn |
|---|---|---|---|
| 1 | 🐧 Linux | [Topic-wise notes](00-Linux/Topicwise-Notes/README.md) | Commands, users, systemd, storage, networking, servers, hardening |
| 2 | 🌿 Git | [Topic-wise notes](01-Git/TopicWise-Notes/README.md) | Everyday workflow, branching, undoing changes, rebase, Git security |
| 3 | 🤖 Ansible | [Introduction](02-Ansible/01-Introduction.md) | Configuration management, playbooks, logging, dynamic inventory |
| 4 | 🐳 Docker | [Introduction](03-Docker/01-Introduction.md) | Containers, common commands, networking, container security |
| 5 | ☸️ Kubernetes | [Introduction](10-K8s/01-Kubernetes-Introduction/01-Introduction/01-Introduction.md) | Cluster setup, workloads, security, storage, networking, troubleshooting |
| 6 | 🏗️ Terraform | [IaC security](05-Terraform/02-DevSecOps-Guidelines.md) | Securing infrastructure as code (no Terraform basics yet) |
| 7 | ☁️ AWS | [AWS overview](AWS/README.md) | Core services and architecture for Solution Architect preparation |
| 8 | 🧠 DevOps using AI | [Day-by-day plan](12-DevOps_Using_AI/01-Introduction.md) | Prompting, local LLMs with Ollama, AI agents, AI in CI/CD, AIOps |

New to DevOps? Follow the table from top to bottom. Linux and Git come first because every later topic relies on them. AWS can be studied earlier: several labs use EC2 machines.

## ☸️ Kubernetes Modules

[`10-K8s`](10-K8s) is the structured track, organised as modules:

1. [Introduction and installation](10-K8s/01-Kubernetes-Introduction)
2. [Core object management](10-K8s/02-Core-Object-Management)
3. [Pods and containers](10-K8s/03-Pods%20&%20Containers)
4. [Workloads](10-K8s/04-Workloads)
5. [Security and access control](10-K8s/05-Security%20&%20Access%20Control%20%28Authentication%20&%20Authorization%29)
6. [Configuration and storage](10-K8s/06-Advanced%20Resource%20Configuration%20&%20Storage)
7. [Resource management and scheduling](10-K8s/07-Resource%20Management%20&%20Advanced%20Placement%20Logic)
8. [Networking and network policies](10-K8s/08-Cluster%20Networking%20&%20Security%20Policies)
9. [Observability, maintenance and upgrades](10-K8s/09-Observability,%20Maintenance,%20&%20Cluster%20Upgrades)
10. [Troubleshooting lab](10-K8s/10-Comprehensive%20Cluster%20Troubleshooting%20Lab)
11. [Miscellaneous](10-K8s/11-Miscellaneuous): Helm, Istio, operators, HPA, Prometheus and Grafana, EFK/ELK, CKA commands

[`04-K8s`](04-K8s) holds an alternative set of notes that overlaps with these modules, including a longer [architecture introduction](04-K8s/01-Introduction.md).

## 🧪 Practice

- **Assignments:** [Git](01-Git/Assignments) and [Ansible](02-Ansible/Assignments). Try each problem before reading its solution.
- **Mini project:** [Local AI log analyser](12-DevOps_Using_AI/Mini-Projects/01-Local-AI-Analyser/README.md), built with Python, Docker and Ollama.
- **Kubernetes:** [Troubleshooting lab](10-K8s/10-Comprehensive%20Cluster%20Troubleshooting%20Lab) and [CKA imperative commands](10-K8s/11-Miscellaneuous/15-Imperative-Commands%20for%20CKA.md).

## 🎯 Interview Preparation

- [Git questions](01-Git/03-Questionaire-Interview.md)
- [Ansible questions](02-Ansible/02-Questionaire-Interview.md)
- [AWS questions](AWS/10-Exam%20Prep%20&%20Misc/01-Interview-Questions.md)

## 🔐 DevSecOps Track

Security notes for each tool: [Git](01-Git/02-DevSecOps%20in%20Git.md) → [Docker](03-Docker/05-DevSecOps-Docker.md) → [Kubernetes](10-K8s/11-Miscellaneuous/09-DevSecOps-Kubernetes.md) → [Terraform](05-Terraform/02-DevSecOps-Guidelines.md)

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
