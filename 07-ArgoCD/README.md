# 🐙 Argo CD Notes

Argo CD is a **GitOps** deployment tool for Kubernetes. Git holds the desired state of your applications, and Argo CD keeps the cluster matching it.

## 📌 Before you start

- Know the basics of [Git](../01-Git/README.md) and [Kubernetes](../04-K8s/README.md), including [Helm](../04-K8s/42-Helm.md) and [operators](../04-K8s/43-K8s-Operators.md).
- [Jenkins](../06-Jenkins/README.md) is useful background: a common setup builds the image with a CI tool and deploys it with Argo CD.

## 🧭 Lessons

| # | Lesson | What it covers |
|---|---|---|
| 01 | [Introduction-to-GitOps-and-Argo-CD](01-Introduction-to-GitOps-and-Argo-CD.md) | GitOps, push and pull, Argo CD parts, sync and health |
| 02 | [Installation-and-First-Application](02-Installation-and-First-Application.md) | Installing Argo CD, first application, drift, self-healing and rollback |

More lessons will follow.
