# 🔐 Projects, RBAC and Private Repositories

Argo CD can change everything in a cluster. Once several teams use it, you need limits: which repositories, which namespaces, and who may press which button.

## 🧭 1. Two Different Limits

![Diagram: a user passes RBAC to act on an Application; the Application belongs to a project, which limits repositories and target namespaces](images/06-projects-and-rbac.png)

*Who may act, and what an Application may do*

| | Question | Where |
|---|---|---|
| **RBAC** | What may this *person* do in Argo CD? | ConfigMap `argocd-rbac-cm` |
| **Project** | What may this *Application* deploy, from where and to where? | `AppProject` |

You need both. RBAC without projects lets a team deploy anything anywhere through its own Application.

> 💡 Argo CD permissions are separate from [Kubernetes RBAC](../04-K8s/31-RBAC-Roles%2C%20ClusterRoles%2C%20Bindings.md). Someone without any `kubectl` access can still change the cluster through Argo CD.

## 📁 2. Projects

Every Application belongs to one project. The built-in project `default` allows **everything**, so use it only for experiments.

Save as `project-shop.yaml`:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: shop
  namespace: argocd
spec:
  description: Applications of the shop team
  sourceRepos:
    - https://github.com/<your-user>/gitops-demo.git
  destinations:
    - server: https://kubernetes.default.svc
      namespace: shop-*
  clusterResourceWhitelist:
    - group: ""
      kind: Namespace
  namespaceResourceBlacklist:
    - group: ""
      kind: ResourceQuota
```

| Field | Meaning |
|---|---|
| `sourceRepos` | Allowed repositories |
| `destinations` | Allowed clusters and namespaces |
| `clusterResourceWhitelist` | Allowed objects *without* a namespace. Empty means none, so no ClusterRole, for example |
| `namespaceResourceBlacklist` | Forbidden objects inside namespaces. Here the team can't change its own quota |

```bash
kubectl apply -f project-shop.yaml
argocd app set shop-staging --project shop       # From lesson 05
argocd app get shop-staging
```

**Test the limit.** This must be refused:

```bash
argocd app create wrong-place --project shop \
  --repo https://github.com/<your-user>/gitops-demo.git --path app \
  --dest-server https://kubernetes.default.svc --dest-namespace kube-system
```

```text
application destination server 'https://kubernetes.default.svc' and namespace 'kube-system' do not match any of the allowed destinations in project 'shop'
```

> ⚠️ Never allow a team's project to deploy into the `argocd` namespace. Someone who can create Applications there can choose any project, and so gets around every limit.

## 👥 3. Users

Argo CD has one built-in user, `admin`. For people, connect **single sign-on** (for example Microsoft Entra ID, GitHub or Okta) and give rights to *groups*. Then turn `admin` off.

For practice, or for machines, create a local user. Add to the ConfigMap `argocd-cm`:

```bash
kubectl patch configmap argocd-cm -n argocd --type merge \
  -p '{"data":{"accounts.dev":"login"}}'

argocd account update-password --account dev      # Asks for YOUR password first
argocd account list
```

`login` allows the web page and CLI. For pipelines use `apiKey`, which allows tokens only.

## 📜 4. RBAC

Save as `rbac-patch.yaml`:

```yaml
data:
  policy.default: ""
  policy.csv: |
    p, role:shop-dev, applications, get,  shop/*, allow
    p, role:shop-dev, applications, sync, shop/*, allow
    p, role:shop-dev, logs,         get,  shop/*, allow
    g, dev, role:shop-dev
```

```bash
kubectl patch configmap argocd-rbac-cm -n argocd --type merge --patch-file rbac-patch.yaml
```

How to read the lines:

- `p` is a permission: role, resource, action, object, allow or deny. For Applications the object is `<project>/<application>`.
- `g` gives a role to a user or SSO group.
- `policy.default` is what every logged-in user gets. Empty means nothing; `role:readonly` lets everyone look.

> ⚠️ A `deny` line can't take away what `policy.default` gives. Keep the default small.

**Verify** without changing users:

```bash
argocd admin settings rbac can role:shop-dev sync applications 'shop/shop-staging' -n argocd
argocd admin settings rbac can role:shop-dev delete applications 'shop/shop-staging' -n argocd
```

```text
Yes
No
```

Give `delete`, `override` and `exec` to very few people. `override` allows deploying local files that are not in Git, and `exec` opens a shell in Pods.

## 🔑 5. Private Repositories

| Way | Good for |
|---|---|
| **GitHub App** | Organisations: not tied to a person, short-lived tokens |
| **SSH deploy key** | One repository, read-only |
| **HTTPS token** | Quick start; choose read-only and an end date |

With a deploy key:

```bash
ssh-keygen -t ed25519 -f argocd_deploy_key -N "" -C "argocd"
```

1. In GitHub, open the repository's **Settings → Deploy keys**, and add `argocd_deploy_key.pub`. Leave *Allow write access* off: Argo CD only reads.
2. Give the private key to Argo CD:

```bash
argocd repo add git@github.com:<your-user>/private-demo.git \
  --ssh-private-key-path argocd_deploy_key
argocd repo list          # STATUS must be Successful
rm argocd_deploy_key      # Argo CD has stored it in a Secret
```

The `repoURL` in the Application must then have the same form, `git@github.com:...`.

## 🚑 6. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `... do not match any of the allowed destinations in project` | The project doesn't allow the namespace | Change the project, or the target |
| `application repo ... is not permitted in project` | The URL isn't in `sourceRepos`, often only `.git` is missing | Write it the same way |
| `resource ... is not permitted in project` | A cluster object that isn't on the list | Add it only if the team really needs it |
| `permission denied: applications, sync, ...` | RBAC | Test with `rbac can` |
| `authentication required` | Private repository without credentials | `argocd repo list` |
| `Host key verification failed` | An unknown Git server | Add its key with `argocd cert add-ssh` |

## 🧪 7. Practice

1. Log in as `dev` and try to delete `shop-staging`. Which limit stops you: RBAC or the project?
2. The team wants to deploy to `payment-test`. What do you change?
3. A pipeline must only sync `shop-staging`. Which rights does it get?

<details>
<summary>Solutions</summary>

1. RBAC. The role has no `delete`.
2. `destinations` in the project, after checking with the owners of that namespace. RBAC stays the same.
3. Its own account with `apiKey`, or a project role, with one line: `p, <role>, applications, sync, shop/shop-staging, allow`, and `get` to read the result. Not an admin token.

</details>

## 🎯 8. Interview Questions

**Q1. What is the difference between a project and RBAC in Argo CD?**

A project limits what Applications may deploy and where. RBAC limits what people may do in Argo CD.

**Q2. Why shouldn't teams use the `default` project?**

It allows every repository, every namespace and every kind of object.

**Q3. Argo CD needs access to a private repository. What do you choose?**

A GitHub App or a read-only deploy key. Not the personal token of an employee: it can do more than needed, and it stops working when the person leaves.

## 📚 9. Official References

- [Projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)
- [RBAC](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/) and [user management](https://argo-cd.readthedocs.io/en/stable/operator-manual/user-management/)
- [Private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/)

➡️ **Next:** [App of apps and ApplicationSets](07-App-of-Apps-and-ApplicationSets.md)
