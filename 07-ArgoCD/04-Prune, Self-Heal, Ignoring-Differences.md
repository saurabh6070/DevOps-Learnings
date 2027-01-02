# ✂️ Pruning, Self-Healing and Ignoring Differences

[Lesson 02](02-Installation-and-First-Application.md) introduced `prune` and `selfHeal`. Here you learn to use them safely, and what to do when an application never becomes `Synced`.

## ✂️ 1. Pruning

If you delete a file in Git, should the resource in the cluster go too? By default Argo CD leaves it and shows `OutOfSync`. With `prune`, it deletes it.

![Animated flow: a manifest is removed from Git, Argo CD compares, and then checks the prune setting: off leaves the resource, on deletes it](images/04-prune-flow.gif)

*What happens to a removed manifest*

1. Someone removes a manifest from Git.
2. Argo CD finds a resource in the cluster that Git no longer has.
3. Is pruning allowed?
4. No: the resource stays, and the Application is `OutOfSync`.
5. Yes: the resource is deleted from the cluster.

Try it by hand first. Remove the Service from your repository:

```bash
git rm app/service.yaml
git commit -m "Remove service"
git push
argocd app get web --refresh
```

```text
GROUP  KIND        NAMESPACE    NAME  STATUS     HEALTH   HOOK  MESSAGE
       Service     gitops-demo  web   OutOfSync  Healthy        service/web unchanged
apps   Deployment  gitops-demo  web   Synced     Healthy        deployment.apps/web unchanged
```

See what would be deleted, then do it:

```bash
argocd app sync web --prune --dry-run
argocd app sync web --prune
kubectl get service -n gitops-demo
```

Bring it back with `git revert --no-edit HEAD && git push`.

> ⚠️ A moved directory, a wrong `path` or a broken template can look as if *everything* was removed. As a safety net, automated sync refuses to delete **all** resources of an Application unless you set `allowEmpty: true`. Leave that off.

### 🔹 Protect important resources

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-options: Prune=false,Delete=false
```

| Value | Effect |
|---|---|
| `Prune=false` | Not deleted when it is missing in Git |
| `Prune=confirm` | Deleted only after a person confirms |
| `Delete=false` | Stays when the whole Application is deleted |

Use them for volumes with data, databases and namespaces. They don't replace backups.

## 🩹 2. Self-Healing in Daily Work

| Environment | `automated` | `prune` | `selfHeal` |
|---|---|---|---|
| Development | on | on | on |
| Staging | on | on | on |
| Production | on, or manual with approval | on, with protected resources | on |

These are starting points, not rules. Whatever you choose, agree on a path for emergencies. With `selfHeal` on, a manual fix disappears within seconds. Turn automation off for a moment, fix, commit the same change, and turn it on again:

```bash
argocd app set web --sync-policy manual
# ... emergency change, and the same change in Git ...
argocd app set web --sync-policy automated --self-heal
```

> 💡 If the Application itself is managed in Git ([lesson 07](07-App-of-Apps-and-ApplicationSets.md)), `argocd app set` is drift too, and is undone. Then change the policy in Git.

## 🙈 3. When It Never Becomes Synced

Sometimes a field is *supposed* to differ. The classic example is a [HorizontalPodAutoscaler](../04-K8s/27-HPA.md): Git says 2 replicas, the autoscaler sets 6, self-healing sets 2 again, and the two fight.

**Best solution: remove the field from Git.** If `replicas` isn't in the manifest, Argo CD doesn't compare it.

**If you can't**, for example with someone else's Helm chart, ignore it:

```yaml
spec:
  ignoreDifferences:
    - group: apps
      kind: Deployment
      name: web
      jsonPointers:
        - /spec/replicas
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
      - RespectIgnoreDifferences=true
```

- `ignoreDifferences` only affects the *comparison*.
- `RespectIgnoreDifferences=true` also keeps the live value *during* a sync. Without it, the next sync sets the replicas back to 2.

**Verify** with this in your Application:

```bash
kubectl apply -f application.yaml
kubectl scale deployment web -n gitops-demo --replicas=4
argocd app get web --refresh        # Still Synced
argocd app sync web
kubectl get deployment web -n gitops-demo      # Still 4
```

For parts of a list, such as a container that another tool adds, use `jqPathExpressions`:

```yaml
spec:
  ignoreDifferences:
    - group: apps
      kind: Deployment
      jqPathExpressions:
        - .spec.template.spec.initContainers[] | select(.name == "injected-init-container")
```

> ⚠️ Ignore as little as possible: one field of one resource. Ignoring `/spec` turns GitOps off for that object, and nobody will notice.

## 🔎 4. Find Out Why

```bash
argocd app diff web                       # What is different?
argocd app manifests web --source git     # What does Argo CD want?
argocd app manifests web --source live    # What is in the cluster?
```

| Typical cause | Solution |
|---|---|
| Autoscaler changes `replicas` | Remove the field, or ignore it |
| A webhook adds sidecars or labels | Ignore that exact part |
| A Helm chart creates a random password on each render | Give a fixed Secret; see [lesson 08](08-Secrets-Management.md) |
| Two Applications manage the same object | Give it one owner. Argo CD shows `SharedResourceWarning` |
| `1000m` in Git, `1` in the cluster | Write the normal form in Git |

## 🧪 5. Practice

1. With `prune` off, you rename the Service from `web` to `web-svc` in Git. What is in the cluster after the sync?
2. An Application with `selfHeal` and an HPA jumps between 2 and 6 Pods. Explain it and fix it.
3. Why is `ignoreDifferences` on all of `/spec` a bad idea?

<details>
<summary>Solutions</summary>

1. Both. To Kubernetes a new name is a new object. The old one stays until it is pruned.
2. The HPA sets 6, and Argo CD sets what Git says. Remove `replicas` from the manifest.
3. Every manual change and every mistake in the whole spec becomes invisible, while the page shows `Synced`.

</details>

## 🎯 6. Interview Questions

**Q1. Is `prune` dangerous?**

It deletes, so yes, if used without care. But without it, old resources stay and can cause cost and security problems. Use it with reviews, and with `Prune=false` or `Prune=confirm` on critical resources.

**Q2. How do you combine Argo CD with an HPA?**

Leave `replicas` out of Git. Otherwise use `ignoreDifferences` with `RespectIgnoreDifferences=true`.

**Q3. What is the difference between `ignoreDifferences` and `RespectIgnoreDifferences`?**

The first hides the difference in the comparison. The second also stops the sync from overwriting the field.

## 📚 7. Official References

- [Automated sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Diff customisation](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/)
- [Sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

➡️ **Next:** [Helm and Kustomize](05-Helm-and-Kustomize.md)
