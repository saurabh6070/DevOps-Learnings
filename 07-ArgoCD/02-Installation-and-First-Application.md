# 🛠️ Argo CD Installation and First Application

You will install Argo CD, deploy an application from your own Git repository, cause drift, release a broken version and undo it with Git.

> 💡 New to *sync*, *health* and *drift*? Read [lesson 01](01-Introduction-to-GitOps-and-Argo-CD.md) first.

## 📋 1. Before You Start

- A practice cluster, such as [Minikube](../04-K8s/03-Setting-Minikube.md), with about 4 GB of memory. Argo CD runs seven Pods, and a cluster with too little memory becomes slow or unstable.
- `kubectl`, `git` and a GitHub account.

> ⚠️ Check that you are on the practice cluster. Argo CD gets wide permissions in the cluster it is installed in.

```bash
kubectl config current-context
```

## 📥 2. Install Argo CD

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

- `--server-side` is needed because some Argo CD definitions are too large for a normal `kubectl apply`.
- `--force-conflicts` lets this command take over fields another tool set earlier. It is safe on a fresh install.
- `stable` always points to the newest stable version. In production, replace it with a fixed version, such as `v3.6.7`.

Verify:

```bash
kubectl wait -n argocd --for=condition=Ready pods --all --timeout=300s
kubectl get pods -n argocd
```

All seven Pods should be `Running`.

## 🔑 3. Log In

Open a connection, and leave this terminal running:

```bash
kubectl port-forward svc/argocd-server -n argocd 8081:443
```

In another terminal, read the first password:

```bash
kubectl get secret argocd-initial-admin-secret -n argocd \
  -o jsonpath='{.data.password}' | base64 -d; echo
```

Open `https://localhost:8081` and log in as `admin`. The browser warns about the certificate because Argo CD created it itself. That is expected on your own machine.

### 🔹 Install the CLI

```bash
# macOS or Linux with Homebrew
brew install argocd

# Linux (amd64)
curl -sSL -o argocd-linux-amd64 https://github.com/argoproj/argo-cd/releases/latest/download/argocd-linux-amd64
sudo install -m 555 argocd-linux-amd64 /usr/local/bin/argocd
rm argocd-linux-amd64
```

```bash
argocd login localhost:8081 --username admin --insecure
argocd account update-password
kubectl delete secret argocd-initial-admin-secret -n argocd
```

- `--insecure` accepts the self-made certificate. Use it only for local practice.
- The secret only stores the first password, so delete it after changing the password.

## 📁 4. Create the Config Repository

Create an empty **public** GitHub repository named `gitops-demo`, then:

```bash
git clone https://github.com/<your-user>/gitops-demo.git
cd gitops-demo
mkdir app
```

Save as `app/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.28-alpine
          ports:
            - containerPort: 80
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
            limits:
              memory: 64Mi
```

Save as `app/service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
```

```bash
git add app
git commit -m "Deploy web with 2 replicas"
git branch -M main
git push -u origin main
```

> 🔐 Never commit passwords or Kubernetes Secrets to this repository. Base64 is not encryption; anyone can decode it.

## 🚀 5. Create the Application

Save as `application.yaml`, **outside** the `app` directory, with your own repository URL:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/<your-user>/gitops-demo.git
    targetRevision: main
    path: app
  destination:
    server: https://kubernetes.default.svc
    namespace: gitops-demo
  syncPolicy:
    syncOptions:
      - CreateNamespace=true      # Create gitops-demo if it doesn't exist
```

```bash
kubectl apply -f application.yaml
argocd app get web
```

```text
Sync Policy:        Manual
Sync Status:        OutOfSync from main (f1b94b3)
Health Status:      Missing
```

Nothing is running yet. Argo CD knows what you want, but the sync policy is manual, so it waits for you.

```bash
argocd app sync web
argocd app wait web --health
kubectl get pods -n gitops-demo
```

```text
NAME                   READY   STATUS    RESTARTS   AGE
web-65cc474dd8-kmcnz   1/1     Running   0          12s
web-65cc474dd8-td2vm   1/1     Running   0          12s
```

See it in the browser at `http://localhost:8082`:

```bash
kubectl port-forward svc/web -n gitops-demo 8082:80
```

## 🌊 6. Cause Drift

Change the cluster behind Git's back:

```bash
kubectl scale deployment web -n gitops-demo --replicas=5
argocd app diff web
```

```text
===== apps/Deployment gitops-demo/web ======
114c114
<   replicas: 5
---
>   replicas: 2
```

`<` is the cluster and `>` is Git. The application is now `OutOfSync` but still `Healthy`. Argo CD only reports it. Apply Git again:

```bash
argocd app sync web
kubectl get deployment web -n gitops-demo     # Back to 2
```

## 🤖 7. Let Argo CD Sync by Itself

| Setting | Effect | Be careful |
|---|---|---|
| `automated` | New commits are applied without a click | A bad commit is deployed too, so review pull requests |
| `selfHeal: true` | Manual changes in the cluster are undone | An emergency `kubectl` fix is undone within seconds |
| `prune: true` | Resources removed from Git are **deleted** from the cluster | Deleting a file in Git can delete a running service |

`selfHeal` and `prune` are off unless you turn them on. Turn on the first two by changing the end of `application.yaml`:

```yaml
  syncPolicy:
    automated:
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```bash
kubectl apply -f application.yaml
kubectl scale deployment web -n gitops-demo --replicas=5
sleep 15
kubectl get deployment web -n gitops-demo     # Already back to 2
```

![Animated flow: a manual kubectl change reaches the cluster, Argo CD compares it with Git, finds drift and restores the state from Git](images/02-self-heal-flow.gif)

*Self-healing*

1. Someone changes the cluster with `kubectl`.
2. Argo CD sees that the live state changed.
3. It compares the live state with Git and finds drift.
4. It applies the state from Git again.

## 💥 8. Release a Broken Version, Then Undo It

In `app/deployment.yaml`, change the image to a tag that doesn't exist, `nginx:no-such-tag`. Then:

```bash
git commit -am "Change nginx version"
git push
argocd app get web --refresh
kubectl get pods -n gitops-demo
```

```text
NAME                   READY   STATUS         RESTARTS   AGE
web-65cc474dd8-kmcnz   1/1     Running        0          58s
web-65cc474dd8-td2vm   1/1     Running        0          58s
web-ffc46bd69-xskh6    0/1     ErrImagePull   0          16s
```

Two things to notice:

- Argo CD shows **Synced** and **Progressing**. Git was applied correctly; its content is wrong. If nothing changes, health becomes **Degraded** after 10 minutes, the Deployment's default progress deadline.
- The old Pods still serve users, because a Deployment removes them only when new ones are ready.

Undo it in Git:

```bash
git revert --no-edit HEAD
git push
argocd app get web --refresh
```

The application returns to **Synced** and **Healthy**, and the history shows both the mistake and the fix.

> ⚠️ `argocd app rollback` is refused while automated sync is on: *"rollback cannot be initiated when auto-sync is enabled"*. Otherwise Argo CD would deploy the bad commit again straight away. Use `git revert`.

## 🚑 9. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `metadata.annotations: Too long` during install | `--server-side` is missing | Use the command from section 2 |
| `ComparisonError`, or sync is `Unknown` | Wrong repository URL, branch or path, or a private repository without credentials | Read the message in `argocd app get web` |
| A commit is not deployed | Argo CD hasn't checked Git yet | `argocd app get web --refresh` |
| Always `OutOfSync` | Something else changes the same field, such as an HPA changing `replicas` | Remove that field from Git |
| `Synced` but not working | The content in Git is wrong | `kubectl describe pod` and `kubectl logs` |
| CLI can't connect | The port-forward stopped | Start it again |

## 🧪 10. Practice

1. Change the replicas to 3 **through Git**. Which command proves that Argo CD did it?
2. With `prune` off, delete `app/service.yaml` from Git and push. What happens to the Service, and what does Argo CD show?
3. Your team must make an emergency `kubectl` change while `selfHeal` is on. What should they do?

<details>
<summary>Solutions</summary>

1. Edit the file, commit and push. `argocd app history web` shows a new entry with your commit, and `kubectl get deployment web -n gitops-demo` shows 3.
2. The Service keeps running. The application becomes `OutOfSync`, because the cluster has a resource that Git doesn't, and pruning it is left to you.
3. Make the change in Git, through a quick reviewed commit. If Git can't be used, turn off automated sync first, make the fix, commit the same change, and turn it on again.

</details>

## 🧹 11. Clean Up

> ⚠️ The first command deletes the application **and** its Deployment and Service. The namespace stays, so the second command removes it. The third removes Argo CD from the cluster.

```bash
argocd app delete web --yes
kubectl delete namespace gitops-demo
kubectl delete -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl delete namespace argocd
```

Delete applications **before** you remove Argo CD. It must be running to clean up after them.

## 🎯 12. Interview Questions

**Q1. What is the difference between refresh and sync?**

Refresh compares Git with the cluster and changes nothing. Sync applies Git to the cluster.

**Q2. How do you roll back in GitOps?**

Revert the commit in Git and let Argo CD sync. A rollback made only in the cluster leaves Git wrong, and the next sync brings the problem back.

**Q3. Would you turn on `prune` in production?**

Often yes, because otherwise removed resources stay forever. But first protect the repository with reviews, and protect critical resources from deletion.

## 📚 13. Official References

- [Getting started](https://argo-cd.readthedocs.io/en/stable/getting_started/) and [CLI installation](https://argo-cd.readthedocs.io/en/stable/cli_installation/)
- [Automated sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [App deletion](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)

➡️ **Next:** [Sync options, hooks and waves](03-Sync-Options%2C%20Hooks%2C%20Waves.md)
