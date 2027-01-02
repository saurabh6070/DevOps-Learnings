# 🐙 Introduction to GitOps and Argo CD

This lesson explains what GitOps is, why a cluster should follow Git, and how Argo CD does it. You install it in the [next lesson](02-Installation-and-First-Application.md).

> 📌 You need the basics of [Git](../01-Git/README.md) and Kubernetes [Deployments](../04-K8s/12-Deployment%2C%20ReplicaSet%2C%20DaemonSets%2C%20Static-Pods.md) and [Services](../04-K8s/14-Networking.md).

## 😰 1. The Problem: Who Changed the Cluster?

With plain `kubectl`, anyone with access can change production from a laptop. After a few months:

- Nobody is sure what *should* be running. The YAML in Git and the cluster no longer match.
- A quick fix made at night was never written down, and the next deployment removes it.
- Rebuilding a lost cluster means guessing.
- Many people and pipelines hold powerful cluster credentials.

The difference between what Git says and what is running is called **drift**.

## 📖 2. What is GitOps?

**GitOps** means Git holds the desired state of your system, and software keeps the real system matching it. It has four principles:

| Principle | In plain words |
|---|---|
| **Declarative** | You describe the result ("3 replicas"), not the steps |
| **Versioned and immutable** | Every state is a Git commit, so you have a full history |
| **Pulled automatically** | An agent fetches the desired state by itself |
| **Continuously reconciled** | The agent keeps comparing and correcting |

Think of a thermostat. You set 22°C, and it keeps measuring and correcting. Git is the setting, the cluster is the room, and Argo CD is the thermostat. Unlike a thermostat, Argo CD only reports the difference by default. You decide whether it may correct it.

To change production, you change Git. A pull request becomes the deployment request, and the Git log becomes the audit trail.

## ↔️ 3. Push or Pull?

| | Push: a pipeline runs `kubectl apply` | Pull: Argo CD |
|---|---|---|
| Who changes the cluster | The CI server, from outside | A controller inside the cluster |
| Cluster credentials | Stored in the CI system | Stay in the cluster |
| Manual changes | Not noticed until the next run | Noticed by constant comparison |
| Rollback | Run an older pipeline again | `git revert` |
| Works for | Anything | Kubernetes resources |

Argo CD does **not** build code or run unit tests. A CI tool such as [Jenkins](../06-Jenkins/01-Introduction-to-CI-CD-and-Jenkins.md) builds and pushes the image, then changes the image tag in Git. Argo CD takes over from there.

![Animated flow: CI pushes an image to the registry and a new tag to the config repository, Argo CD reads the repository, compares it with the cluster and applies the change](images/01-gitops-flow.gif)

*From a code change to a running version*

1. CI builds the image and pushes it to a registry.
2. CI writes the new image tag to the config repository.
3. Argo CD reads the desired state from that repository.
4. Argo CD compares it with what is running in the cluster.
5. It applies the difference. This is called a sync.
6. The cluster pulls the new image and starts the new Pods.

## 🏗️ 4. Argo CD Architecture

**Argo CD** is an open-source GitOps tool for Kubernetes. It runs as a set of Pods inside a cluster.

![Architecture diagram: users reach the API server, the application controller and repo server work together, and the controller manages the cluster while the repo server reads Git](images/01-argocd-architecture.png)

*The main parts of Argo CD*

| Part | What it does |
|---|---|
| **API server** (`argocd-server`) | Web page, CLI and API; login and permissions |
| **Repository server** (`argocd-repo-server`) | Downloads Git repositories and turns Helm, Kustomize or plain YAML into final manifests |
| **Application controller** (`argocd-application-controller`) | Compares desired and live state, and performs syncs |
| **Redis** (`argocd-redis`) | A cache. Losing it slows Argo CD down but loses no settings |
| **ApplicationSet controller** | Creates many Applications from one template |
| **Dex** (`argocd-dex-server`) | Connects to external login systems (SSO) |
| **Notifications controller** | Sends messages, for example to chat |

Argo CD stores its settings as Kubernetes objects, so there is no separate database to run.

## 📦 5. The Application

An **Application** is a Kubernetes custom resource that connects one place in Git to one place in a cluster:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd             # Applications normally live in Argo CD's namespace
spec:
  project: default
  source:                       # WHERE the desired state is
    repoURL: https://github.com/<your-user>/gitops-demo.git
    targetRevision: main
    path: app
  destination:                  # WHERE it should run
    server: https://kubernetes.default.svc   # This same cluster
    namespace: gitops-demo
```

Read it as: "Keep namespace `gitops-demo` the same as directory `app` on branch `main`."

## 🚦 6. Two Questions: Sync and Health

Argo CD shows two separate statuses. Mixing them up is the most common beginner mistake.

| Status | Question | Values |
|---|---|---|
| **Sync** | Does the cluster match Git? | `Synced`, `OutOfSync`, `Unknown` |
| **Health** | Is the application working? | `Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing`, `Unknown` |

They are independent:

| Sync | Health | What it usually means |
|---|---|---|
| Synced | Healthy | All good |
| OutOfSync | Healthy | It works, but Git or the cluster was changed |
| Synced | Degraded | Git was applied correctly, but **what Git says is broken**, such as a wrong image tag |
| OutOfSync | Missing | Created in Argo CD, but not deployed yet |

> 💡 "Synced" never means "working". Always read both.

## ⏱️ 7. When Does Argo CD Notice a Change?

By default it checks Git about every 2 to 3 minutes. To be faster, add a Git webhook, or press **Refresh**.

- **Refresh** compares Git with the cluster. It changes nothing.
- **Sync** applies Git to the cluster.

## 🧪 8. Practice

1. Someone runs `kubectl scale deployment web --replicas=5`, but Git says 2. What does Argo CD show with default settings?
2. The image tag in Git has a typing error and has been synced. Which two statuses do you expect?
3. Where should the CI tool write the new image tag, and why not straight to the cluster?

<details>
<summary>Solutions</summary>

1. `OutOfSync`, and still `Healthy`. By default it reports the drift but does not fix it.
2. `Synced`, with health `Progressing` at first and `Degraded` once the Deployment passes its progress deadline (10 minutes by default).
3. In the config repository. Then Git stays the single source of truth, there is a history, and CI needs no cluster credentials.

</details>

## 🎯 9. Interview Questions

**Q1. What is the difference between CI/CD and GitOps?**

CI/CD is the practice of automatically building, testing and releasing. GitOps is one way to do the release part: the desired state is in Git, and a controller pulls it into the cluster.

**Q2. Why is the pull model considered safer?**

The cluster's credentials stay inside the cluster. A stolen CI account cannot use them directly. It may still change Git, so protect the config repository with reviews and branch rules.

**Q3. An application is Synced but users see errors. Where do you look?**

At health, Pod events and logs, because sync only proves that Git was applied. Then check the last commit in the config repository.

## 📚 10. Official References

- [Argo CD overview](https://argo-cd.readthedocs.io/en/stable/) and [core concepts](https://argo-cd.readthedocs.io/en/stable/core_concepts/)
- [Architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/) and [resource health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/)
- [OpenGitOps principles](https://opengitops.dev/)

➡️ **Next:** [Installation and first application](02-Installation-and-First-Application.md)
