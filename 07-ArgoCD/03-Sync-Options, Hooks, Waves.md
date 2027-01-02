# 🌊 Sync Options, Hooks and Waves

A sync normally applies everything more or less at once. Real releases need an order: migrate the database, start the application, then test it. This lesson shows how.

> 📌 Use the cluster and the `gitops-demo` repository from [lesson 02](02-Installation-and-First-Application.md).

## 🧠 1. Phases and Waves

A sync has three **phases**. Inside each phase, **waves** decide the order.

![Animated flow: a PreSync job runs first, then wave 0 and wave 1 resources, then a PostSync smoke test](images/03-sync-phases-flow.gif)

*One sync, step by step*

1. **PreSync** jobs run first, for example a database migration.
2. The Sync phase starts with the lowest wave.
3. When that wave is healthy, the next wave is applied.
4. When everything is healthy, **PostSync** jobs run, for example a smoke test.

If a step fails, the sync stops there. A failed PreSync job means that the new version is never started.

| Phase | Runs | Typical use |
|---|---|---|
| `PreSync` | Before the manifests are applied | Migration, backup, check |
| `Sync` | Together with the manifests | Rarely needed |
| `PostSync` | After everything is healthy | Smoke test, message |
| `SyncFail` | When the sync fails | Alert, clean-up |
| `PreDelete` / `PostDelete` | Before / after the whole Application is deleted | Last backup, clean-up outside the cluster |

## 🪝 2. Hooks

A **hook** is a normal Kubernetes object, usually a Job, with an annotation that names its phase. Add to your repository as `app/hooks.yaml`:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: migrate
  annotations:
    argocd.argoproj.io/hook: PreSync
    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation
spec:
  backoffLimit: 1
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: busybox:1.37
          command: ["sh", "-c", "echo Migrating the database; sleep 3; echo Done"]
---
apiVersion: batch/v1
kind: Job
metadata:
  name: smoke-test
  annotations:
    argocd.argoproj.io/hook: PostSync
    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation
spec:
  backoffLimit: 2
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: test
          image: busybox:1.37
          command: ["sh", "-c", "wget -qO- http://web | grep -i welcome"]
```

```bash
git add app/hooks.yaml
git commit -m "Add migration and smoke test"
git push
argocd app get web --refresh
argocd app sync web          # Not needed if automated sync is on
```

**Verify:**

```bash
kubectl get jobs -n gitops-demo
kubectl logs job/migrate -n gitops-demo
kubectl logs job/smoke-test -n gitops-demo
```

```text
NAME         STATUS     COMPLETIONS   DURATION   AGE
migrate      Complete   1/1           6s         18s
smoke-test   Complete   1/1           3s         9s
```

| Delete policy | The hook is deleted |
|---|---|
| `BeforeHookCreation` | Just before the next run. The default, and best for learning: you can still read the logs |
| `HookSucceeded` | After success |
| `HookFailed` | After failure |

### 🔹 Three rules for safe hooks

1. **They must be safe to run twice.** Hooks run on *every* sync, not only when the database changed.
2. **A PreSync hook runs before the Secrets and ConfigMaps of the same Application are applied.** On the first deployment they don't exist yet. Keep them elsewhere, or make them hooks with a lower wave.
3. **Old and new versions overlap.** During a rolling update the old Pods still run against the migrated database. First *add* columns; remove old ones in a later release.

> ⚠️ Don't set `ttlSecondsAfterFinished` on hook Jobs. Kubernetes may delete the Job before Argo CD has read its result, and the sync then waits forever.

## 🔢 3. Waves

A wave is a whole number. Lower numbers come first, the default is `0`, and negative numbers are allowed.

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "1"
```

The quotes are required, because annotations must be text.

| Wave | Example |
|---|---|
| `-1` | Namespace, ConfigMap, Secret |
| `0` | Database |
| `1` | Application |
| `2` | Ingress |

Argo CD waits until a wave is **healthy** before it starts the next one. So a wrong [readiness probe](../04-K8s/11-Probes-Liveness%2C%20Readiness%2C%20Startup.md) in wave 0 blocks everything after it. When resources are removed, the order is reversed.

> 💡 Use waves only where the order really matters. Kubernetes already retries, and every wave makes the sync slower.

## ⚙️ 4. Useful Sync Options

Set for the whole Application:

```yaml
spec:
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
      - ServerSideApply=true
      - PruneLast=true
      - ApplyOutOfSyncOnly=true
```

| Option | Meaning |
|---|---|
| `CreateNamespace=true` | Create the target namespace |
| `ServerSideApply=true` | Kubernetes does the merging; needed for very large objects |
| `PruneLast=true` | Delete removed resources only after the rest is healthy |
| `ApplyOutOfSyncOnly=true` | Apply only what differs; faster for hundreds of resources |
| `Replace=true` | Use *replace* instead of *apply*. ⚠️ Can recreate resources and cause an outage |

Or for a single resource, as an annotation:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-options: Prune=false
```

## 🔁 5. Retry

Some failures pass by themselves, for example when a webhook of another tool is not ready yet:

```yaml
spec:
  syncPolicy:
    retry:
      limit: 3
      backoff:
        duration: 10s
        factor: 2
        maxDuration: 2m
```

This waits 10, 20 and then 40 seconds.

## 🚑 6. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| The sync stays at `Running` | A hook or wave hasn't finished | `argocd app get web` shows which; read its logs |
| The sync fails at `migrate` | The Job failed | `kubectl logs job/migrate`, fix, sync again |
| A hook didn't run | A selective sync of single resources skips hooks | Sync the whole Application |
| A later wave never starts | The wave before it isn't healthy | `kubectl describe pod` |
| Stop a stuck sync | | `argocd app terminate-op web` |

## 🧪 7. Practice

1. Change the command of `migrate` to `exit 1` and also change `replicas` to 3. Sync. How many Pods run?
2. Give the Deployment wave `1` and a new ConfigMap wave `0`. What is created first?
3. A migration takes 40 minutes. Is a PreSync hook a good place for it?

<details>
<summary>Solutions</summary>

1. Still the old number. PreSync failed, so the change was never applied. Undo it with `git revert`.
2. The ConfigMap. A ConfigMap counts as healthy as soon as it exists.
3. No. The sync stays open the whole time and can reach a timeout. Run it separately, and let the new version work with both the old and the new structure.

</details>

## 🧹 8. Clean Up

Remove the hooks before the next lesson:

```bash
git rm app/hooks.yaml
git commit -m "Remove demo hooks"
git push
kubectl delete job migrate smoke-test -n gitops-demo
```

## 🎯 9. Interview Questions

**Q1. What is the difference between hooks and waves?**

Hooks choose the phase: before, during or after the sync. Waves order resources within a phase.

**Q2. How do you run a database migration with Argo CD?**

As a PreSync Job that is safe to repeat, with changes that the old version can live with. If it fails, the new version isn't deployed.

**Q3. Does a PostSync test undo a bad release?**

No. The sync is marked as failed, but the new version is running. Undo it with `git revert`, or use Argo Rollouts for automatic decisions.

## 📚 10. Official References

- [Sync phases and waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/)
- [Sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

➡️ **Next:** [Pruning, self-healing and ignoring differences](04-Prune%2C%20Self-Heal%2C%20Ignoring-Differences.md)
