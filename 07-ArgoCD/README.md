# 🐙 Argo CD Notes

Argo CD is a **GitOps** deployment tool for Kubernetes. Git holds the desired state of your applications, and Argo CD keeps the cluster matching it.

## 📌 Before you start

- Know the basics of [Git](../01-Git/README.md) and [Kubernetes](../04-K8s/README.md), including [Helm](../04-K8s/42-Helm.md) and [operators](../04-K8s/43-K8s-Operators.md).
- [Jenkins](../06-Jenkins/README.md) is useful background: a common setup builds the image with a CI tool and deploys it with Argo CD.

## 🧭 Lessons

### 🟢 Start here

| # | Lesson | What it covers |
|---|---|---|
| 01 | [Introduction-to-GitOps-and-Argo-CD](01-Introduction-to-GitOps-and-Argo-CD.md) | GitOps, push and pull, Argo CD parts, sync and health |
| 02 | [Installation-and-First-Application](02-Installation-and-First-Application.md) | Installing Argo CD, first application, drift, self-healing and rollback |

### 🟡 Controlling a sync

| # | Lesson | What it covers |
|---|---|---|
| 03 | [Sync-Options, Hooks, Waves](03-Sync-Options%2C%20Hooks%2C%20Waves.md) | Order of a release: migration jobs, waves, smoke tests, retries |
| 04 | [Prune, Self-Heal, Ignoring-Differences](04-Prune%2C%20Self-Heal%2C%20Ignoring-Differences.md) | Safe deletion, automation per environment, working with an HPA |
| 05 | [Helm-and-Kustomize](05-Helm-and-Kustomize.md) | Overlays for each environment, public and own charts |

### 🔴 Argo CD for teams

| # | Lesson | What it covers |
|---|---|---|
| 06 | [Projects, RBAC, Private-Repositories](06-Projects%2C%20RBAC%2C%20Private-Repositories.md) | Limits for teams, users and permissions, deploy keys |
| 07 | [App-of-Apps-and-ApplicationSets](07-App-of-Apps-and-ApplicationSets.md) | Many applications and environments from one file |
| 08 | [Secrets-Management](08-Secrets-Management.md) | Sealed Secrets and External Secrets |
| 09 | [Full-Pipeline-Jenkins-and-Argo-CD](09-Full-Pipeline-Jenkins-and-Argo-CD.md) | From a commit to the cluster, promotion and rollback |

### 🎯 Interview

| # | Lesson | What it covers |
|---|---|---|
| 10 | [Troubleshooting-and-Interview-Questions](10-Troubleshooting-and-Interview-Questions.md) | A method for finding problems, questions and scenarios |
