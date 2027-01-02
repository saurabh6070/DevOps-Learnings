# 📦 Helm and Kustomize with Argo CD

Staging and production are nearly the same, but not quite. Copying all YAML files for each environment leads to mistakes. Helm and Kustomize solve this in two different ways, and Argo CD supports both without extra plugins.

## ⚖️ 1. Which One?

| | Kustomize | Helm |
|---|---|---|
| Idea | Plain YAML plus small changes | Templates filled with values |
| Start | `kustomization.yaml` | `Chart.yaml`, `values.yaml`, `templates/` |
| Strong at | Your own applications, a few environments | Software from others, many options |
| Weak at | Much logic | Templates become hard to read |

Argo CD recognises the tool by these files in the `path`. No setting is needed.

## 🧩 2. Kustomize: Base and Overlays

![Directory diagram: a base directory with shared manifests, used by a staging overlay and a production overlay, each followed by its own Argo CD Application](images/05-kustomize-overlays.png)

*One base, two environments*

```text
gitops-demo/
└── shop/
    ├── base/
    │   ├── kustomization.yaml
    │   ├── deployment.yaml
    │   └── service.yaml
    └── overlays/
        ├── staging/kustomization.yaml
        └── production/kustomization.yaml
```

Create it from the files of lesson 02:

```bash
mkdir -p shop/base shop/overlays/staging shop/overlays/production
cp app/deployment.yaml app/service.yaml shop/base/
```

`shop/base/kustomization.yaml`:

```yaml
resources:
  - deployment.yaml
  - service.yaml
```

`shop/overlays/staging/kustomization.yaml`:

```yaml
namespace: shop-staging
resources:
  - ../../base
images:
  - name: nginx
    newTag: 1.31-alpine
replicas:
  - name: web
    count: 1
```

`shop/overlays/production/kustomization.yaml`:

```yaml
namespace: shop-production
resources:
  - ../../base
images:
  - name: nginx
    newTag: 1.30-alpine
replicas:
  - name: web
    count: 3
```

Always look at the result before you commit:

```bash
kubectl kustomize shop/overlays/staging
kubectl kustomize shop/overlays/production | grep -E "image:|replicas:|namespace:"
git add shop && git commit -m "Add shop with two environments" && git push
```

One Application per environment. Save as `shop-staging.yaml`:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop-staging
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/<your-user>/gitops-demo.git
    targetRevision: main
    path: shop/overlays/staging
  destination:
    server: https://kubernetes.default.svc
    namespace: shop-staging
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```bash
kubectl apply -f shop-staging.yaml
argocd app wait shop-staging --health
kubectl get deployment web -n shop-staging -o wide
```

You should see 1 replica with `nginx:1.31-alpine`. [Lesson 07](07-App-of-Apps-and-ApplicationSets.md) creates the Applications for all environments at once.

**Promotion** means: staging has tested `1.31-alpine`, so change `newTag` in the production overlay, in a pull request.

> 💡 Use **directories** for environments, not Git branches. With branches, differences between environments mix with changes that still need merging, and it gets hard to see what production should look like.

## ⛵ 3. Helm: a Chart from a Repository

Use it for software from others. The Application names a chart instead of a path:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://stefanprodan.github.io/podinfo
    chart: podinfo
    targetRevision: 7.1.0            # The chart version; never leave it open
    helm:
      releaseName: podinfo
      valuesObject:
        replicaCount: 2
        resources:
          requests:
            cpu: 20m
            memory: 32Mi
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

- `targetRevision` is the version of the **chart**, not a Git branch. A range such as `7.*` would upgrade without a commit.
- `valuesObject` holds your settings. See what is possible with `helm show values podinfo --repo https://stefanprodan.github.io/podinfo`.

### 🔹 A chart in your own repository

Point `path` to the chart and list a values file for each environment:

```yaml
spec:
  source:
    repoURL: https://github.com/<your-user>/gitops-demo.git
    targetRevision: main
    path: charts/shop
    helm:
      valueFiles:
        - values.yaml
        - values-production.yaml        # Later files win
```

### 🔹 A public chart with values in your repository

Two sources: the chart, and your Git repository under the name `values`:

```yaml
spec:
  sources:
    - repoURL: https://stefanprodan.github.io/podinfo
      chart: podinfo
      targetRevision: 7.1.0
      helm:
        valueFiles:
          - $values/podinfo/values-production.yaml
    - repoURL: https://github.com/<your-user>/gitops-demo.git
      targetRevision: main
      ref: values
```

`sources` replaces `source`; don't use both.

## 🔍 4. What Is Different from `helm install`?

**Argo CD uses Helm only to create YAML** (`helm template`). It then applies and watches the result itself.

| With Argo CD | Consequence |
|---|---|
| No Helm release is stored | `helm list` shows nothing. Use `argocd app history` |
| Helm hooks become Argo CD hooks | `pre-install` and `pre-upgrade` become `PreSync`, and run on **every** sync |
| Charts can't read the cluster while rendering | `lookup` returns nothing; random values change at each render |
| Undo | `git revert`, not `helm rollback` |

## 🚑 5. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `app path does not exist` | Wrong `path` or branch | Compare it with the repository |
| `accumulating resources ... no such file` | Wrong relative path in Kustomize | Run `kubectl kustomize <path>` locally |
| The image tag isn't replaced | `images.name` differs from the name in the manifest | Use exactly the same name, without the tag |
| A value has no effect | Wrong name or nesting | Run `helm template` with the same values |
| Always `OutOfSync` with a chart | A random value in the template | Set it yourself |

## 🧪 6. Practice

1. Create `shop-production`. How many files do you need to change or add in the repository?
2. Add the label `team: shop` to everything in both environments with one change.
3. A colleague writes `targetRevision: "*"` for a chart, "so that we always have the newest". What do you say?

<details>
<summary>Solutions</summary>

1. None; the overlay exists already. Only the Application is new, with a different name, `path` and namespace.
2. In `shop/base/kustomization.yaml`:

```yaml
labels:
  - pairs:
      team: shop
```

3. Production could change without a commit, a review or a test, and `git revert` wouldn't help. Fix the version and update it with a pull request.

</details>

## 🎯 7. Interview Questions

**Q1. Helm or Kustomize?**

Kustomize for your own services with small differences. Helm for packages used by many people and with many settings. Both together are fine.

**Q2. Why doesn't `helm list` show applications deployed by Argo CD?**

Argo CD only renders the chart and applies the YAML. The history is in Git and in Argo CD.

**Q3. How do you promote a version from staging to production?**

Change the image tag in the production overlay through a pull request. It is the same image that staging tested.

## 📚 8. Official References

- [Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) and [Kustomize](https://argo-cd.readthedocs.io/en/stable/user-guide/kustomize/) in Argo CD
- [Multiple sources](https://argo-cd.readthedocs.io/en/stable/user-guide/multiple_sources/)
- [Helm lesson](../04-K8s/42-Helm.md) in the Kubernetes notes

➡️ **Next:** [Projects, RBAC and private repositories](06-Projects%2C%20RBAC%2C%20Private-Repositories.md)
