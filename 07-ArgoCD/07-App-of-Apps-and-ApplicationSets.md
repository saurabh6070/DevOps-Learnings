# 🧬 App of Apps and ApplicationSets

So far you created each Application with `kubectl apply`. With 30 services in 3 environments that would be 90 files applied by hand. Two patterns solve this.

## 🌳 1. App of Apps

An Application is just a Kubernetes object, so it can also live in Git. One **root** Application points to a directory full of other Applications.

![Animated flow: you apply the root Application once, it reads the apps directory, creates the child Applications, and each child deploys its own service](images/07-app-of-apps-flow.gif)

*One command, many applications*

1. You apply the root Application once.
2. It reads the directory `apps/` in Git.
3. It creates the first child Application.
4. It creates the other children in the same way.
5. Each child deploys its own service.

Put your Applications, such as `shop-staging.yaml` from lesson 05, into a directory `apps/` of the repository, commit and push. Then create `root.yaml`:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: root
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/<your-user>/gitops-demo.git
    targetRevision: main
    path: apps
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

```bash
kubectl apply -f root.yaml
argocd app list
```

From now on, a new service is one new file in `apps/`. This also rebuilds a lost cluster: install Argo CD, apply `root.yaml`, and wait.

> 🔐 Whoever can write to `apps/` can create Applications in **any** project. Only administrators should be able to merge there.

> ⚠️ **What happens when a file is removed from `apps/`?** With `prune`, the child Application is deleted. Its Deployments and Services are deleted too **only** if the child has this finalizer. Without it, they keep running with no owner:

```yaml
metadata:
  finalizers:
    - resources-finalizer.argocd.argoproj.io
```

Decide this on purpose: the finalizer means a clean removal, but also that one deleted file removes a running service.

## 🏭 2. ApplicationSets

App of apps still needs one file for each Application. An **ApplicationSet** creates them from a template. A **generator** delivers the values.

| Generator | Creates one Application for each |
|---|---|
| **List** | Entry that you write down |
| **Git directories** | Directory in a repository |
| **Git files** | Settings file in a repository |
| **Cluster** | Cluster known to Argo CD |
| **Pull request** | Open pull request: temporary test environments |
| **Matrix** | Combination of two generators |

### 🔹 One Application for each overlay directory

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: shop
  namespace: argocd
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - git:
        repoURL: https://github.com/<your-user>/gitops-demo.git
        revision: main
        directories:
          - path: shop/overlays/*
  syncPolicy:
    preserveResourcesOnDeletion: true
  template:
    metadata:
      name: 'shop-{{.path.basename}}'
    spec:
      project: default
      source:
        repoURL: https://github.com/<your-user>/gitops-demo.git
        targetRevision: main
        path: '{{.path.path}}'
      destination:
        server: https://kubernetes.default.svc
        namespace: 'shop-{{.path.basename}}'
      syncPolicy:
        automated:
          prune: true
          selfHeal: true
        syncOptions:
          - CreateNamespace=true
```

- `{{.path.path}}` is the full directory, and `{{.path.basename}}` its last part, such as `staging`.
- `missingkey=error` stops with an error if a name is misspelled, instead of creating a wrong Application.
- `preserveResourcesOnDeletion: true` keeps the running services if the ApplicationSet is deleted by mistake.

An Application name can have only one owner, so remove the one from lesson 05 first, if it exists:

```bash
argocd app delete shop-staging --yes
kubectl apply -f shop-appset.yaml
argocd app list
```

```text
NAME                    CLUSTER                         NAMESPACE        STATUS  HEALTH
argocd/shop-production  https://kubernetes.default.svc  shop-production  Synced  Healthy
argocd/shop-staging     https://kubernetes.default.svc  shop-staging     Synced  Healthy
```

Now add a directory `shop/overlays/test` with its own `kustomization.yaml`, commit and push. A third Application appears by itself within about three minutes.

### 🔹 Different values for each environment

```yaml
  generators:
    - list:
        elements:
          - env: staging
            revision: main
          - env: production
            revision: v1.4.0
```

In the template, use `{{.env}}` and `{{.revision}}`.

## 🧯 3. Work Safely with ApplicationSets

One small mistake now affects *every* environment.

- Render it first and read the result: `argocd appset generate shop-appset.yaml -o yaml`.
- Roll out changes to staging first. Keep production in its own ApplicationSet if in doubt.
- Protect the file with required reviews.

## ⚖️ 4. Which Pattern?

| Situation | Choice |
|---|---|
| A few very different applications | App of apps |
| Many similar ones, or many clusters | ApplicationSet |
| A whole platform | Both: a root Application that manages ApplicationSets |

## 🚑 5. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| No Applications are created | Wrong path or template error | `kubectl describe applicationset shop -n argocd` and read *Conditions* |
| `map has no entry for key` | A misspelled name in the template | Check the generator's fields |
| A change to a child disappears | It is managed by the root or the ApplicationSet | Change it in Git |
| Deleted from Git, but still running | No finalizer, or `preserveResourcesOnDeletion` | Delete the resources on purpose |

## 🧪 6. Practice

1. Scale `shop-production` to 5 replicas through Git. Which single file do you change?
2. Delete the `production` directory by mistake and push. What happens with the ApplicationSet above?
3. Ten clusters should all get the same monitoring tools. Which generator?

<details>
<summary>Solutions</summary>

1. `shop/overlays/production/kustomization.yaml`.
2. The Application `shop-production` is removed, but its Deployment keeps running because of `preserveResourcesOnDeletion`. Undo with `git revert`, and the Application takes over the resources again.
3. The cluster generator. With labels on the clusters you can also choose only some of them.

</details>

## 🎯 7. Interview Questions

**Q1. What is the app of apps pattern?**

A root Application whose Git directory contains other Applications. It makes the whole set declarative and a cluster easy to rebuild.

**Q2. When do you prefer an ApplicationSet?**

When the Applications follow a pattern: the same service in several environments or clusters, or an environment per pull request.

**Q3. How do you limit the damage of a wrong ApplicationSet?**

Render before merging, reviews, separate sets for production, `preserveResourcesOnDeletion`, and projects that limit targets.

## 📚 8. Official References

- [Cluster bootstrapping](https://argo-cd.readthedocs.io/en/stable/operator-manual/cluster-bootstrapping/)
- [ApplicationSet](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/) and its [generators](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators/)

➡️ **Next:** [Secrets management](08-Secrets-Management.md)
