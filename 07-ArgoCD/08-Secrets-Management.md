# 🤫 Secrets Management in GitOps

GitOps says: everything is in Git. Security says: never put passwords in Git. This lesson shows how to follow both rules.

## ❌ 1. Why Not a Normal Secret?

```bash
echo 'bXktcGFzc3dvcmQ=' | base64 -d        # my-password
```

A Kubernetes Secret is only **encoded**, not encrypted. Anyone who can read the repository can read the password, including from old commits.

> ⚠️ If a secret was ever pushed, **change it first**. Removing it from Git comes afterwards, because copies may already exist.

## ⚖️ 2. Three Ways

| | Sealed Secrets | External Secrets Operator | Plugin inside Argo CD |
|---|---|---|---|
| In Git | The encrypted value | Only a *reference* | A placeholder |
| The real value is in | The cluster | Vault, AWS, Azure or another store | Vault or another store |
| Needs an external store | No | Yes | Yes |
| Changing a password | New commit | In the store; the cluster follows | In the store, then a new sync |
| Recommended by Argo CD | Yes | Yes | **No** |

Argo CD advises against the third way: the plain secret ends up in Argo CD's cache, and Argo CD itself needs access to the store.

**Choose:** External Secrets if you have a secret store or several clusters. Sealed Secrets for small setups without one.

## 🔒 3. Sealed Secrets

![Animated flow: kubeseal encrypts a Secret with the cluster's public key, the encrypted file goes to Git, Argo CD applies it, and the controller in the cluster decrypts it into a normal Secret](images/08-sealed-secrets-flow.gif)

*Encrypted in Git, decrypted only in the cluster*

1. `kubeseal` encrypts the Secret with the cluster's public key.
2. You commit the encrypted file.
3. Argo CD applies it as a SealedSecret.
4. The controller decrypts it and creates a normal Secret.

It works like a letterbox: anyone can put something in, but only the owner has the key.

### 🔹 Install

```bash
kubectl apply -f https://github.com/bitnami-labs/sealed-secrets/releases/download/v0.41.2/controller.yaml
kubectl rollout status deployment/sealed-secrets-controller -n kube-system

brew install kubeseal          # Linux: see the release page
```

### 🔹 Create a sealed secret

```bash
kubectl create secret generic db-login \
  --namespace gitops-demo \
  --from-literal=username=shop \
  --from-literal=password='EXAMPLE-change-me' \
  --dry-run=client -o yaml \
  | kubeseal --format yaml > app/db-login-sealed.yaml

git add app/db-login-sealed.yaml
git commit -m "Add sealed database login"
git push
```

- `--dry-run=client` creates only the text. Nothing is sent to the cluster, and no plain file is written to your disk.
- Your shell may save the command in its history. For real passwords use `--from-file`, and delete the file afterwards.

**Verify** after the sync:

```bash
kubectl get sealedsecret,secret -n gitops-demo
kubectl get secret db-login -n gitops-demo -o jsonpath='{.data.username}' | base64 -d; echo
```

> ⚠️ **Name and namespace are part of the encryption.** If you rename the SealedSecret or move it to another namespace, it can't be decrypted. This is a protection: nobody can copy it into their own namespace to read it.

### 🔹 Back up the private key

Without the key, nobody can open your sealed secrets in a new cluster:

```bash
kubectl get secret -n kube-system \
  -l sealedsecrets.bitnami.com/sealed-secrets-key \
  -o yaml > sealed-secrets-key-backup.yaml
```

> 🔐 This file opens **every** sealed secret. Keep it in a password manager or vault, never in Git, and delete the local copy. The controller makes a new key every 30 days and keeps the old ones, so repeat the backup.

## 🔗 4. External Secrets Operator

Here Git contains only the *name* of the secret. The operator gets the value from a store and creates a normal Secret.

![Architecture diagram: Git holds a reference, Argo CD applies an ExternalSecret, the operator reads the value from a secret store and creates the Kubernetes Secret used by the application](images/08-external-secrets.png)

*Only the reference is in Git*

A cluster administrator connects the store once. This example uses AWS Secrets Manager:

```yaml
apiVersion: external-secrets.io/v1
kind: SecretStore
metadata:
  name: aws
  namespace: shop-production
spec:
  provider:
    aws:
      service: SecretsManager
      region: ap-south-1
      auth:
        jwt:
          serviceAccountRef:
            name: shop-secrets      # A ServiceAccount with an IAM role
```

The team commits this:

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: db-login
  namespace: shop-production
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: aws
    kind: SecretStore
  target:
    name: db-login                  # The Kubernetes Secret to create
  data:
    - secretKey: password           # Key in the Kubernetes Secret
      remoteRef:
        key: shop/production/db     # Name in AWS
        property: password          # Field in the JSON value
```

Installation and the other stores are described in the [official documentation](https://external-secrets.io/). See also [Vault](../05-Terraform/04-Vault-Dynamic-Secrets.md).

> 💰 Cloud secret stores cost a small amount for each secret and for requests.

## 🔄 5. The Application Must Notice a Change

When a Secret changes, running Pods don't restart. Variables from a Secret are read only at start.

- Mount the Secret as a file, if the application reads the file again. The file is updated after a short time.
- Or restart the Pods: `kubectl rollout restart deployment web -n gitops-demo`.
- Or install a tool such as *Reloader*, which does this automatically.

## 🧱 6. Basic Protection

- The created Secret is still a normal Kubernetes Secret. Limit who can read it with [RBAC](../04-K8s/31-RBAC-Roles%2C%20ClusterRoles%2C%20Bindings.md), and turn on encryption at rest for etcd.
- Use a scanner such as gitleaks as a pre-commit hook and in the pipeline. See [DevSecOps in Git](../01-Git/README.md).
- Different secrets for each environment.

## 🚑 7. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `no key could decrypt secret` | Name or namespace changed, or a new cluster without the old key | Seal it again, or restore the key |
| `cannot get sealed secret service` | Controller missing, or another name or namespace | `--controller-name` and `--controller-namespace` |
| `SecretSyncedError` on an ExternalSecret | Missing rights, or wrong name | `kubectl describe externalsecret` |
| The application uses the old password | Pods weren't restarted | Section 5 |

## 🧪 8. Practice

1. Seal a secret for `gitops-demo`, then change the namespace in the file to `default` and apply it. What happens?
2. A colleague encodes a password with base64 twice "for more security". Your answer?
3. 5 clusters need the same database password, and it changes every month. Which solution?

<details>
<summary>Solutions</summary>

1. No Secret is created. `kubectl describe sealedsecret` shows `no key could decrypt secret`.
2. Encoding has no key, so anyone can undo it, no matter how often it is repeated.
3. External Secrets: change it once in the store. With Sealed Secrets you would need five new encrypted files every month.

</details>

## 🎯 9. Interview Questions

**Q1. How do you handle secrets with GitOps?**

Only references or encrypted values in Git: External Secrets with a central store, or Sealed Secrets. Never plain Secrets.

**Q2. Your cluster is lost. Can you restore Sealed Secrets?**

Only with a backup of the controller's private keys. Otherwise every secret must be sealed again.

**Q3. Why should secrets not go through Argo CD plugins?**

Argo CD then sees the plain values, and keeps the rendered manifests in its cache.

## 📚 10. Official References

- [Argo CD: secret management](https://argo-cd.readthedocs.io/en/stable/operator-manual/secret-management/)
- [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets)
- [External Secrets Operator](https://external-secrets.io/)

➡️ **Next:** [Full pipeline with Jenkins and Argo CD](09-Full-Pipeline-Jenkins-and-Argo-CD.md)
