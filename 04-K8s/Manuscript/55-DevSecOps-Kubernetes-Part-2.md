# 🎬 DevSecOps Kubernetes, Part 2: Inspector, Wardi aur Tijori — Manuscript

> **Source:** [55-DevSecOps-Kubernetes.md](../55-DevSecOps-Kubernetes.md), sections 5 se 10

> **Pehle dekho:** [Part 1](55-DevSecOps-Kubernetes-Part-1.md) aur [16, Part 2](<16-ConfigMaps, Secrets, SecretManager, Vault-Part-2.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Airport yaad karo. Ticket hai, ID hai, phir bhi security check hota hai. Bag mein chaaku? Ticket ho ya na ho, andar nahi jaoge.

RBAC sirf ticket check karta hai. Bag kaun check karega? Aaj ka hero: **Kyverno**.

## 💡 Core Concept (What)

Part 1 mein qile ki deewarein bani. Ab airport ki tarah **har cheez ki talaashi**.

- **Admission control:** etcd mein likhne se pehle aakhri check.
- **Kyverno:** wo inspector, jiske niyam YAML mein likhe hain.

## 🤔 Why

- Developer ko deploy ki permission hai, par `latest` image ya root container bhi daal sakta hai.
- Document mein likhe rules koi nahi padhta. Code mein likhe rules sab maante hain!

## 🧬 Variations: Kyverno ke chaar kaam

- **Validate:** galat hai, wapas jao.
- **Mutate:** label bhool gaye? Main laga deta hoon.
- **Generate:** naya namespace? NetworkPolicy saath mein free.
- **Verify images:** Cosign signature check.

## 🏗️ Architecture / Deep Dive

### 1. Request ka safar

> 🖥️ **Screen:** [55-admission-flow.gif](../images/55-admission-flow.gif)

`kubectl apply`, authentication, authorisation, **mutating** webhooks, phir **validating** webhooks, phir etcd. Pehle theek karo, phir check karo. Order yaad rakhna, interview mein aata hai!

### 2. Install

```bash
helm repo add kyverno https://kyverno.github.io/kyverno/
helm repo update

helm install kyverno kyverno/kyverno \
  --namespace kyverno \
  --create-namespace

kubectl get pods -n kyverno
kubectl get crds | grep kyverno
```

> 🎤 **Cue:** Hum `ClusterPolicy` use karenge, jo note mein hai. Naye Kyverno mein CEL par bani nayi policy types aa gayi hain aur `ClusterPolicy` dheere dheere hat rahi hai. `validationFailureAction` bhi ab rule ke andar `failureAction` ban gaya hai. Apne version ke docs dekho.

### 3. Validate: `latest` band

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: disallow-latest-tag
  annotations:
    policies.kyverno.io/title: Disallow Latest Tag
    policies.kyverno.io/severity: high
spec:
  validationFailureAction: Enforce
  background: true
  rules:
  - name: require-image-tag
    match:
      any:
      - resources:
          kinds:
          - Pod
    validate:
      message: "Image tag 'latest' is not allowed. Specify an explicit version tag (e.g., nginx:1.25.3)."
      pattern:
        spec:
          containers:
          - image: "!*:latest & *:*"
          =(initContainers):
          - image: "!*:latest & *:*"
```

- `Enforce`: roko. `Audit`: bas likh lo. ⚠️ Naye rule ko **pehle Audit** mein daalo, warna sabke deploy ruk jayenge.
- `!*:latest`: latest nahi.

> 🎤 **Cue:** Note ke pattern mein do kami thi. `nginx`, bina tag, bhi latest hota hai par pakda nahi jaata, isliye `*:*` joda. Aur `initContainers` ko optional banaya, `=( )` se, warna bina initContainer wale Pods bhi ruk jaate.

```bash
kubectl apply -f kyverno-block-latest-tag.yaml
kubectl run test --image=nginx:latest -n payment-ns
```

```text
Error: admission webhook "validate.kyverno.svc-fail" denied the request
```

Chaaku pakda gaya!

### 4. Mutate: Label khud lagao

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: add-default-labels
spec:
  rules:
  - name: add-team-label
    match:
      any:
      - resources:
          kinds:
          - Pod
    mutate:
      patchStrategicMerge:
        metadata:
          labels:
            +(managed-by): "kyverno"
            +(environment): "production"
```

`+( )` matlab "nahi hai toh jodo", hai toh mat chhedo.

```bash
kubectl apply -f kyverno-mutate-add-labels.yaml
kubectl run auto-labeled --image=nginx:1.25 -n payment-ns
kubectl get pod auto-labeled -n payment-ns --show-labels
```

> 🎤 **Cue:** Agar `payment-ns` par `restricted` label hai toh ye nginx Pod reject hoga. Demo doosre namespace mein karo, jaise `score-ns`.

### 5. Generate: Naya namespace, taala saath mein

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: add-default-networkpolicy
spec:
  rules:
  - name: default-deny-on-new-namespace
    match:
      any:
      - resources:
          kinds:
          - Namespace
    generate:
      apiVersion: networking.k8s.io/v1
      kind: NetworkPolicy
      name: default-deny-all
      namespace: "{{request.object.metadata.name}}"
      synchronize: true
      data:
        spec:
          podSelector: {}
          policyTypes:
          - Ingress
          - Egress
```

```bash
kubectl apply -f kyverno-generate-networkpolicy.yaml
kubectl create ns new-team-ns
kubectl get networkpolicy -n new-team-ns
```

`synchronize: true`: koi delete kare toh Kyverno wapas bana dega. Taala todna mana hai! ⚠️ Naya namespace bilkul band milega, DNS bhi. Team ko pehle batao.

### 6. Do aur policies

**Privileged band:**

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: disallow-privileged-containers
spec:
  validationFailureAction: Enforce
  rules:
  - name: check-privileged
    match:
      any:
      - resources:
          kinds: [Pod]
    validate:
      message: "Privileged containers are not allowed."
      pattern:
        spec:
          containers:
          - =(securityContext):
              =(privileged): "false"
```

**Limits zaroori:**

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-resource-limits
spec:
  validationFailureAction: Enforce
  rules:
  - name: check-container-resources
    match:
      any:
      - resources:
          kinds: [Pod]
    validate:
      message: "CPU and memory limits are required on all containers."
      pattern:
        spec:
          containers:
          - resources:
              limits:
                cpu: "?*"
                memory: "?*"
```

`?*` matlab "kuch toh likho". Report:

```bash
kubectl get policyreport -A
kubectl describe policyreport -n payment-ns
```

### 7. SecurityContext: Sipahi ki wardi

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: secure-payments-pod
  namespace: payment-ns
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    runAsGroup: 3000
    fsGroup: 2000
    seccompProfile:
      type: RuntimeDefault
  serviceAccountName: payments-sa
  automountServiceAccountToken: false
  containers:
  - name: payments
    image: payments-app:1.2.3
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop: ["ALL"]
        add: ["NET_BIND_SERVICE"]
    resources:
      requests:
        cpu: "100m"
        memory: "128Mi"
      limits:
        cpu: "500m"
        memory: "256Mi"
    ports:
    - containerPort: 3000
    volumeMounts:
    - name: tmp-volume
      mountPath: /tmp
  volumes:
  - name: tmp-volume
    emptyDir: {}
```

- `runAsNonRoot`, `runAsUser`: root nahi.
- `fsGroup`: volume ki files ka group.
- `seccompProfile`: khatarnak system calls band.
- `allowPrivilegeEscalation: false`: andar jaakar bada nahi ban sakta.
- `readOnlyRootFilesystem`: virus likhega kahan?
- `drop ALL`: saari Linux shaktiyan cheeno, zaroori wapas do. App 3000 par hai, toh `NET_BIND_SERVICE` ki asal mein zaroorat nahi, wo 1024 se chhote port ke liye hai.
- `/tmp`: bas yahan likh sakta hai.

```bash
kubectl apply -f secure-pod.yaml
kubectl describe pod secure-payments-pod -n payment-ns
```

`payments-app` udaharan image hai, apni image daalna.

### 8. PSA: Built-in guard

Kyverno ke bina bhi Kubernetes mein guard hai, v1.25 se stable. Teen level:

- `privileged`: sab chalega. System ke liye.
- `baseline`: jaane maane khatre band.
- `restricted`: sabse sakht.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: payment-ns
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/enforce-version: latest
    pod-security.kubernetes.io/warn: restricted
    pod-security.kubernetes.io/warn-version: latest
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/audit-version: latest
```

`enforce` rokta hai, `warn` warning deta hai, `audit` diary mein likhta hai.

```bash
kubectl apply -f namespace-with-psa.yaml

kubectl run priv-test --image=nginx:1.25 \
  --overrides='{"spec":{"containers":[{"name":"priv-test","image":"nginx:1.25","securityContext":{"privileged":true}}]}}' \
  -n payment-ns
```

Reject. Aur error mein poori list ki kya kya galat hai!

🗣️ Namespace par `enforce` lagaya. Pehle se chal rahe root Pods marenge? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi, sirf naye Pods check hote hain. Restart par atkenge.

### 9. Secrets: Khuli tijori

```bash
kubectl create secret generic db-creds \
  --from-literal=password=SuperSecret123 \
  -n payment-ns

kubectl get secret db-creds -n payment-ns -o jsonpath='{.data.password}' | base64 -d
```

Do second mein password saamne. Base64 taala nahi, bas ulti likhawat hai.

Chhe kamiyan: encrypted nahi, etcd backup mein khula, namespace share ho toh RBAC kam padta hai, Git mein nahi daal sakte, khud rotate nahi hote, aur kisne padha ye tabhi dikhega jab API audit logging on ho.

### 10. ESO aur Vault: Asli tijori

> 🖥️ **Screen:** [16-eso-sync-flow.gif](../images/16-eso-sync-flow.gif)

Detail lesson 16 mein. Yahan payment team ke liye poora flow. Git mein sirf parchi, "tijori number 5", asli cheez nahi.

**Step 1, ESO:**

```bash
helm repo add external-secrets https://charts.external-secrets.io
helm repo update

helm install external-secrets external-secrets/external-secrets \
  --namespace external-secrets \
  --create-namespace

kubectl get pods -n external-secrets
kubectl get crds | grep external-secrets
```

**Step 2, Vault mein rakho:**

```bash
vault secrets enable -path=secret kv-v2

vault kv put secret/payment-app/db-creds \
  password="SuperSecret123" \
  username="payments_user"

vault kv get secret/payment-app/db-creds
```

Dev mode mein `secret/` pehle se hota hai, pehli command error degi, aage badho. ⚠️ Asli password terminal mein mat likho, shell history mein reh jaata hai.

**Step 3, policy aur role:**

```bash
vault policy write eso-payment-policy - <<EOF
path "secret/data/payment-app/*" {
  capabilities = ["read"]
}
EOF

vault write auth/kubernetes/role/eso-payment-role \
  bound_service_account_names=payments-sa \
  bound_service_account_namespaces=payment-ns \
  policies=eso-payment-policy \
  ttl=1h
```

> 🎤 **Cue:** Doosri command note mein nahi hai, par SecretStore isi role ko maangta hai. Aur usse pehle Vault mein Kubernetes auth on hona chahiye, lesson 16 dekho.

**Step 4, SecretStore:**

```yaml
apiVersion: external-secrets.io/v1
kind: SecretStore
metadata:
  name: vault-backend
  namespace: payment-ns
spec:
  provider:
    vault:
      server: "http://<VAULT_IP>:8200"
      path: "secret"
      version: "v2"
      auth:
        kubernetes:
          mountPath: "kubernetes"
          role: "eso-payment-role"
          serviceAccountRef:
            name: payments-sa
```

```bash
kubectl apply -f secretstore-vault.yaml
kubectl get secretstore -n payment-ns
```

Note mein `v1beta1` hai, naye ESO mein `v1`. Production mein `https`.

**Step 5, ExternalSecret, Git mein daalne layak:**

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: db-credentials
  namespace: payment-ns
spec:
  refreshInterval: "1h"
  secretStoreRef:
    name: vault-backend
    kind: SecretStore
  target:
    name: db-creds-secret
    creationPolicy: Owner
  data:
  - secretKey: password
    remoteRef:
      key: payment-app/db-creds
      property: password
  - secretKey: username
    remoteRef:
      key: payment-app/db-creds
      property: username
```

```bash
kubectl apply -f externalsecret-db-creds.yaml
kubectl get externalsecret -n payment-ns
kubectl get secret db-creds-secret -n payment-ns
```

`SecretSynced` aana chahiye.

**Step 6, Pod mein:**

```yaml
spec:
  containers:
  - name: payments
    image: payments-app:1.2.3
    env:
    - name: DB_PASSWORD
      valueFrom:
        secretKeyRef:
          name: db-creds-secret
          key: password
    - name: DB_USERNAME
      valueFrom:
        secretKeyRef:
          name: db-creds-secret
          key: username
```

Do sach: Vault mein badla toh Secret ek ghante mein badlega, par env wala Pod **restart** par hi naya dekhega. Aur aakhir mein ye normal Kubernetes Secret hi hai, isliye etcd encryption phir bhi chahiye.

### 11. CI/CD: Airport se pehle hi check

> 🖥️ **Screen:** [55-secure-pipeline.gif](../images/55-secure-pipeline.gif)

```yaml
name: K8s Secure Deployment Pipeline
on: [push, pull_request]
jobs:
  k8s-security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      - name: Checkov K8s Scan
        run: |
          pip install checkov
          checkov -d ./k8s --framework kubernetes --output cli
      - name: Trivy Manifest Scan
        uses: aquasecurity/trivy-action@<commit-sha>
        with:
          scan-type: config
          scan-ref: ./k8s
          severity: CRITICAL,HIGH
          exit-code: 1
      - name: Kyverno Policy Test
        run: ./kyverno apply ./policies/ --resource ./k8s/
      - name: Deploy to EKS
        if: github.event_name == 'push' && github.ref == 'refs/heads/main'
        run: |
          aws eks update-kubeconfig --region us-east-1 --name my-cluster
          kubectl apply -f ./k8s/
```

Paanch gate, phir deploy:

1. Checkout.
2. **GitLeaks:** password toh nahi?
3. **Checkov:** galat settings?
4. **Trivy:** config ki galtiyan. HIGH mila toh pipeline fail.
5. **Kyverno CLI:** apne niyam, cluster se pehle.

> 🎤 **Cue:** Note se chaar badlaav. (1) `if` ke bina har pull request bhi production par deploy ho jaata. (2) `@master` ki jagah commit SHA, taaki action chupke se badle nahi. (3) `scan-type: config` galat settings pakadta hai, CVE nahi; image ke CVE ke liye `scan-type: image`. (4) Kyverno CLI ka download link release page se lo, note wala file naam wahan nahi milta. Aur AWS login ke liye OIDC step bhi chahiye.

### 12. Das parat ka qila

> 🖥️ **Screen:** defence in depth table

1. Namespaces aur quota.
2. RBAC.
3. NetworkPolicy.
4. Kyverno.
5. SecurityContext.
6. PSA.
7. ESO aur Vault.
8. Trivy aur Checkov.
9. **Audit logging:** kisne kya kiya, poori diary.
10. **Dependabot:** dependencies aur image versions ke update ka PR. Cluster ka version khud nahi badhata, wo aapka kaam hai.

Ek toota, nau khade.

## 💻 Practical / Terminal Touch

```bash
kubectl create ns taala
kubectl label ns taala pod-security.kubernetes.io/enforce=restricted

kubectl run root-wala --image=nginx:1.25 -n taala
```

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: safe-wala
  namespace: taala
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: busybox:1.36
    command: ["sleep", "3600"]
    securityContext:
      allowPrivilegeEscalation: false
      capabilities:
        drop: ["ALL"]
```

```bash
kubectl apply -f safe.yaml
kubectl exec -n taala safe-wala -- id
kubectl delete ns taala
```

Expected result: pehla `Forbidden`, poori wajah ke saath. Doosra chalega, aur `id` dega `uid=1000`. Root nahi!

## 🎯 Summary & Outro

Quick recap question: mutating pehle ya validating? Type in the chat!

> 🎤 **Cue:** Answer: mutating.

Aaj humne, do videos milakar, namespaces se lekar Vault aur CI/CD tak, Kubernetes security cover kar liya hai.

**Security ek feature nahi jo aakhir mein jodo. Aadat hai jo pehle din se daalo.**

Agle video mein HTTPS certificates khud renew honge: cert-manager aur Vault. Like, subscribe, milte hain!
