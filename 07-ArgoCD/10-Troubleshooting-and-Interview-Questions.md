# 🎯 Argo CD Troubleshooting and Interview Questions

The first half is a method for finding problems. The second half checks whether you can explain what you know.

## 🧭 1. Always Start with Two Questions

![Decision diagram: first ask whether the application is synced; if not, look at Git and the sync; if yes, ask whether it is healthy; if not, look at the Pods](images/10-troubleshooting-map.png)

*Sync first, then health*

1. **Is it Synced?** If not, the problem is between Git and Argo CD.
2. **Is it Healthy?** If not, the problem is in the cluster or in what Git contains.

```bash
argocd app get <app>                    # Both answers, and the messages
argocd app diff <app>                   # What is different
argocd app resources <app>              # All its objects
kubectl get events -n <namespace> --sort-by=.lastTimestamp
```

## 🔎 2. Sync Problems

| Status or message | Meaning | Next step |
|---|---|---|
| `Unknown`, `ComparisonError` | Argo CD can't create the manifests | Read the message: repository access, path, template error |
| `OutOfSync` all the time | Something changes a field again and again | `argocd app diff`, then [lesson 04](04-Prune%2C%20Self-Heal%2C%20Ignoring-Differences.md) |
| `SyncFailed` | Kubernetes refused an object | Read the message: invalid field, missing CRD, policy |
| `one or more synchronization tasks are not valid` | An unknown kind, or not allowed by the project | Install the CRD first, or check the [project](06-Projects%2C%20RBAC%2C%20Private-Repositories.md) |
| Syncing without end | A hook or wave isn't finished | `argocd app terminate-op <app>`, then check the Job |
| An old commit is shown | Git wasn't checked yet | `argocd app get <app> --refresh` |
| Still old after a refresh | Cached manifests | `argocd app get <app> --hard-refresh` |

## 🩺 3. Health Problems

| Health | Often | Next step |
|---|---|---|
| `Progressing` for long | Wrong image, readiness probe fails, no room | `kubectl describe pod` |
| `Degraded` | Crash, or the rollout took too long | `kubectl logs --previous` |
| `Missing` | Not applied yet, or deleted | Sync |
| `Suspended` | Paused on purpose, such as a suspended CronJob | Check whether that is right |

An Ingress or a LoadBalancer Service stays `Progressing` until it gets an address. On a local cluster without a load balancer that never happens.

## 🔧 4. Problems of Argo CD Itself

| Symptom | Look at |
|---|---|
| Nothing is synced any more | `kubectl logs -n argocd statefulset/argocd-application-controller` |
| Manifests fail or are slow | `kubectl logs -n argocd deployment/argocd-repo-server`, and its memory |
| Login fails | `kubectl logs -n argocd deployment/argocd-server`, and `argocd-dex-server` for SSO |
| The admin password is lost | Follow the [official FAQ](https://argo-cd.readthedocs.io/en/stable/faq/) |
| An Application can't be deleted | Its finalizer waits. First find out *what* can't be deleted |

> ⚠️ Removing a finalizer by hand makes the Application disappear, but leaves its resources in the cluster without an owner. Use it only as a last step.

### 🔹 Backup and upgrade

Your Applications are in Git, if you follow [lesson 07](07-App-of-Apps-and-ApplicationSets.md). Repository credentials and local users are not:

```bash
argocd admin export -n argocd > argocd-backup.yaml
```

> 🔐 The file contains secrets. Encrypt it, and never commit it.

Before an upgrade, read the [upgrade notes](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/overview/) for every minor version in between, and test it on another cluster. If Argo CD is down for a while, your applications keep running. Only changes stop.

## 🟢 5. Interview: Basics

**Q1. What is Argo CD?**

A GitOps tool for Kubernetes. A controller in the cluster compares the live state with Git, reports differences and can correct them.

**Q2. What is the difference between `Synced` and `Healthy`?**

Synced: the cluster matches Git. Healthy: the resources work. A wrong image tag in Git gives Synced but not Healthy.

**Q3. What happens if someone uses `kubectl edit` on a managed object?**

The Application becomes `OutOfSync`. With `selfHeal` the change is undone; without it, it stays until the next sync.

**Q4. What happens to the applications if Argo CD fails?**

They keep running, because Kubernetes runs them. New commits are not deployed until Argo CD is back.

## 🟡 6. Interview: Practice

**Q5. How do you roll back?**

`git revert` and sync. `argocd app rollback` is refused with automated sync, and it would leave Git and the cluster different.

**Q6. How do you organise the repositories?**

Application code separate from configuration. In the config repository a base and one overlay directory for each environment.

**Q7. How do you deploy the same application to 20 clusters?**

An ApplicationSet with the cluster generator, and labels to choose clusters. Roll out in groups, not all at once.

**Q8. Argo CD or Flux?**

Both are CNCF projects that follow GitOps. Argo CD has a strong web page and its own permissions for teams. Flux is a set of smaller controllers and uses Kubernetes RBAC. Choose by what the team needs and knows.

**Q9. Can Argo CD do canary releases?**

Not by itself. **Argo Rollouts**, a separate project, adds canary and blue-green strategies, and Argo CD shows their health.

## 🔴 7. Interview: Scenarios

**Q10. Everything is Synced and Healthy, but users get errors.**

Kubernetes only checks what the probes check. Look at logs, metrics, Ingress and dependencies. Then improve the readiness probe and add a PostSync test, so that it is noticed next time.

**Q11. Someone deleted the wrong directory, and production is gone.**

`git revert` and sync first, so that services come back. Data comes from backups. Afterwards: required reviews, `Prune=confirm` or `Prune=false` on critical objects, and `preserveResourcesOnDeletion`.

**Q12. GitHub is down, and you must fix production now.**

Running applications are not affected. Turn off automated sync for this Application, make the change with `kubectl`, write it down, and commit it as soon as Git is back. Then turn automation on again.

**Q13. An auditor asks who changed production on 3 March.**

The config repository shows author, reviewer, time and the exact change. This is one of the strongest arguments for GitOps. It only holds if nobody can bypass Git, so limit direct cluster access.

**Q14. A team wants to move 50 services from pipelines with `kubectl` to Argo CD. Your plan?**

Start with one harmless service. Put its current state into Git, create the Application *without* automated sync, and compare until the diff is empty. Then turn on sync, and remove the old pipeline step and its credentials. Move on in small groups, and turn on `prune` last.

## ⚡ 8. Quick Reference

| Task | Command |
|---|---|
| Overview | `argocd app list` |
| Status | `argocd app get web` |
| Check Git now | `argocd app get web --refresh` |
| Difference | `argocd app diff web` |
| Apply | `argocd app sync web` |
| Preview deletion | `argocd app sync web --prune --dry-run` |
| Wait | `argocd app wait web --health --timeout 300` |
| History | `argocd app history web` |
| Logs | `argocd app logs web` |
| Stop a sync | `argocd app terminate-op web` |
| Turn automation off | `argocd app set web --sync-policy manual` |

## 🧪 9. Final Exercise

1. Start with an empty cluster and a config repository.
2. Install Argo CD and apply **one** root Application.
3. Everything else must come from Git: a project, staging and production, and one sealed secret.
4. Delete the cluster, create a new one, and measure how long the rebuild takes.

What did you need that was not in Git? Write it down. That list is your real recovery plan.

➡️ **Continue with:** [Azure](../09-Azure/README.md)
