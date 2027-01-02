# 🎬 Secrets Part 2: AWS Secrets Manager, External Secrets aur Vault — Manuscript

> **Source:** [16-ConfigMaps, Secrets, SecretManager, Vault.md](<../16-ConfigMaps, Secrets, SecretManager, Vault.md>), sections 5 to 8
> **Previous episode:** [Part 1](<16-ConfigMaps, Secrets, SecretManager, Vault-Part-1.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Aap apna sona ghar ki almari mein rakhte ho ya bank ke locker mein? Zyada hai toh locker!

Pichle video mein humne dekha ki Kubernetes Secret ek almari hai jiska taala kamzor hai. PhonePe ya bank jaisi companies production ke passwords wahan akele nahi chhodti. Aaj hum bank locker kholenge: **AWS Secrets Manager** aur **HashiCorp Vault**. Aur ek delivery wala bhi milega, jo locker se cheez laakar cluster tak pahunchata hai.

## 💡 Core Concept (What)

- **AWS Secrets Manager:** AWS ka managed locker.
- **HashiCorp Vault:** apna khud ka super locker, kisi bhi cloud par.
- **ESO, External Secrets Operator:** bharosemand delivery wala. Locker se value laata hai, aur Kubernetes Secret bana deta hai.

## 🤔 Why

- Git mein sirf **raasta** jaata hai, password nahi. GitOps problem solved!
- Password locker mein badla, cluster mein khud update.
- Kisne kab liya, uska record.
- Ek hi jagah se saare clusters ko secrets.

## 🧬 Variations: Kaunsa locker?

> 🖥️ **Screen:** comparison table

- **Kubernetes Secrets:** free, par default mein encryption nahi, rotation nahi. Sirf RBAC.
- **AWS Secrets Manager:** KMS encryption, supported services ka auto rotation, CloudTrail audit, IAM control. Par AWS ka hai, aur har secret ka paisa lagta hai.
- **Vault:** encryption, audit, path-based policies, kahin bhi chalega. Aur iski superpower: **dynamic secrets**. Note ise open source kehta hai; aajkal iska licence source-available (BSL) hai, terms dekh lena. Aur ise chalana aapki zimmedari hai.

Dynamic secret kya hai? Hotel ka key card. Check-in par naya banta hai, check-out par khud band. Permanent chaabi hai hi nahi, toh chori kya hogi?

## 🏗️ Architecture / Deep Dive

### 1. ESO ka poora flow

> 🖥️ **Screen:** [16-eso-sync-flow.gif](../images/16-eso-sync-flow.gif)

1. Git mein `ExternalSecret` hai. Isme sirf likha hai ki secret **kahan** hai.
2. ESO ise dekhta hai.
3. `SecretStore` se pata chalta hai kaise login karna hai.
4. Locker se asli value aati hai.
5. ESO normal Kubernetes Secret bana deta hai, aur har `refreshInterval` par check karta hai.
6. Pod use normal Secret ki tarah use karta hai.

Do naam yaad rakho. **SecretStore:** kaunsa locker aur login kaise. **ExternalSecret:** us locker se kya laana hai.

ESO AWS aur Vault ke alawa GCP Secret Manager aur Azure Key Vault se bhi judta hai.

### 2. ESO install karo

```bash
helm repo add external-secrets https://charts.external-secrets.io
helm repo update

helm install external-secrets external-secrets/external-secrets \
  --namespace external-secrets \
  --create-namespace \
  --set installCRDs=true

kubectl get pods -n external-secrets
kubectl get crds | grep external-secrets.io
```

Helm Kubernetes ka app store hai, uska episode aage aayega. `installCRDs=true` naye object types add karta hai, jaise `SecretStore`.

> 🎤 **Cue:** Zaroor bolo: note ke YAML mein `external-secrets.io/v1beta1` hai. Naye ESO versions `external-secrets.io/v1` use karte hain aur v1beta1 hata chuke hain. `kubectl api-resources | grep external-secrets` se check karo, phir YAML mein wahi likho.

### 3. AWS se jodna

**Option A, IAM role. Recommended.** ESO ke ServiceAccount ko IAM role milta hai. Koi key kahin store nahi.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: eso-sa
  namespace: default
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::123456789012:role/ESO-SecretsManager-Role
---
apiVersion: external-secrets.io/v1
kind: SecretStore
metadata:
  name: aws-secrets-manager
  namespace: default
spec:
  provider:
    aws:
      service: SecretsManager
      region: us-east-1
      auth:
        jwt:
          serviceAccountRef:
            name: eso-sa
```

Annotation mein IAM role ka ARN hai. Account number yahan example hai, apna daalna. IAM role mein sirf zaroori secrets padhne ki permission do.

**Option B, access keys. Sirf testing!** `aws-credentials` naam ka Secret banao, aur `auth` mein `secretRef` se us ko point karo:

```yaml
      auth:
        secretRef:
          accessKeyIDSecretRef:
            name: aws-credentials
            key: access-key
          secretAccessKeySecretRef:
            name: aws-credentials
            key: secret-access-key
```

Socho, locker ki chaabi phir se usi almari mein rakh di! Isliye production mein nahi.

```bash
kubectl apply -f serviceaccount-eso.yaml
kubectl apply -f secretstore-aws.yaml
kubectl get secretstore -n default
```

Status `Valid` aana chahiye. Nahi aaya toh `kubectl describe secretstore` karo.

### 4. AWS se secret laao

⚠️ Secrets Manager mein har secret ka monthly charge hota hai. Test ke baad delete karna.

```bash
aws secretsmanager create-secret \
  --name "payment-app/db-credentials" \
  --region us-east-1 \
  --secret-string '{"username":"payments_user","password":"SuperSecret123!"}'
```

Ab order slip, yaani ExternalSecret:

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: db-credentials-aws
  namespace: default
spec:
  refreshInterval: "1h"
  secretStoreRef:
    name: aws-secrets-manager
    kind: SecretStore
  target:
    name: db-credentials-k8s
    creationPolicy: Owner
  data:
  - secretKey: DB_USERNAME
    remoteRef:
      key: payment-app/db-credentials
      property: username
  - secretKey: DB_PASSWORD
    remoteRef:
      key: payment-app/db-credentials
      property: password
```

Order se samjho. `refreshInterval`: har ghante sync. `secretStoreRef`: kis locker se. `target`: kis naam ka Kubernetes Secret banega. `secretKey`: us Secret mein key ka naam. `remoteRef.key`: AWS mein secret ka naam. `property`: JSON ke andar ka field.

Poori file mein password hai? Nahi! Git mein bindaas daalo.

```bash
kubectl apply -f externalsecret-aws.yaml
kubectl get externalsecret -n default
kubectl get secret db-credentials-k8s -n default
kubectl get secret db-credentials-k8s -o jsonpath='{.data.DB_PASSWORD}' | base64 -d
```

🗣️ Agar AWS mein password badla, toh cluster mein kitni der mein aayega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: is example mein zyada se zyada 1 ghanta. Par env variable use kiya hai toh Pod restart bhi chahiye.

### 5. Vault: Super locker

Chhe kaam karta hai:

- Static secrets rakhna
- **Dynamic secrets** banana: thodi der ke DB users ya AWS credentials
- Encryption as a service
- PKI: khud certificate authority banna
- Path-based policies
- Har access ka audit log, jab aap audit device on karo

**Kubernetes par, dev mode mein:**

```bash
helm repo add hashicorp https://helm.releases.hashicorp.com
helm repo update

helm install vault hashicorp/vault \
  --namespace vault \
  --create-namespace \
  --set "server.dev.enabled=true"

kubectl get pods -n vault
kubectl get svc -n vault
```

**Ya EC2 par:**

```bash
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install vault
vault server -dev -dev-root-token-id="root"
```

⚠️ Dev mode mein sab kuch RAM mein hai. Restart, aur sab gayab! Root token bhi "root" hai. Sirf seekhne ke liye. Production mein Raft storage, TLS aur HA.

### 6. Vault configure karo: Aath steps

> 🎤 **Cue:** Har step ke baad output dikhao, jaldi mat karo.

Helm wale Vault mein ye commands Pod ke andar chalao: `kubectl exec -it vault-0 -n vault -- sh`.

```bash
# 1. Address aur login
export VAULT_ADDR='http://127.0.0.1:8200'
vault login root

# 2. Secrets rakhne ka engine
vault secrets enable -path=secret kv-v2

# 3. Secret rakho
vault kv put secret/payment-app/db-credentials \
  username="payments_user" \
  password="SuperSecret123!"

# 4. Check
vault kv get secret/payment-app/db-credentials

# 5. Kubernetes login chalu karo
vault auth enable kubernetes

# 6. Kubernetes ka address batao
vault write auth/kubernetes/config \
  kubernetes_host="https://$KUBERNETES_PORT_443_TCP_ADDR:443"

# 7. Policy: kya padh sakte ho
vault policy write eso-payment-policy - <<EOF
path "secret/data/payment-app/*" {
  capabilities = ["read"]
}
EOF

# 8. Role: kaun padh sakta hai
vault write auth/kubernetes/role/eso-payment-role \
  bound_service_account_names=eso-sa \
  bound_service_account_namespaces=default \
  policies=eso-payment-policy \
  ttl=1h
```

Teen baatein dhyan se:

- Dev mode mein `secret/` engine pehle se hota hai. Step 2 "path is already in use" bole, toh aage badho.
- Step 6 ka variable sirf Pod ke **andar** hota hai.
- Policy mein `secret/data/` hai, par command mein `secret/`. KV version 2 mein beech mein `data` aata hai. Yahan sabse zyada log atakte hain!

### 7. Vault bharosa kaise karta hai?

> 🖥️ **Screen:** [16-vault-kubernetes-auth.gif](../images/16-vault-kubernetes-auth.gif)

ESO apna ServiceAccount token dikhata hai, jaise Aadhaar card. Vault Kubernetes API server se poochta hai, "Asli hai?" Jawab haan. Vault role check karke thodi der ka token deta hai. Usse secret milta hai. Kahin password store nahi hua!

### 8. ESO ko Vault se jodo

```yaml
apiVersion: external-secrets.io/v1
kind: SecretStore
metadata:
  name: vault-backend
  namespace: default
spec:
  provider:
    vault:
      server: "http://vault.vault.svc.cluster.local:8200"
      path: "secret"
      version: "v2"
      auth:
        kubernetes:
          mountPath: "kubernetes"
          role: "eso-payment-role"
          serviceAccountRef:
            name: eso-sa
```

`server` mein Vault ki Service ka DNS naam. `role` wahi jo step 8 mein banaya. `eso-sa` ServiceAccount maujood hona chahiye. Production mein `https`.

ExternalSecret AWS jaisa hi hai. Naam `db-credentials-vault`, aur `secretStoreRef.name` ab `vault-backend`. Bas! `remoteRef.key` mein `secret/data/` **nahi** likhna, sirf `payment-app/db-credentials`. AWS wala ExternalSecret hata dena, warna dono ek hi target Secret par ladenge.

```bash
kubectl apply -f secretstore-vault.yaml
kubectl get secretstore vault-backend
kubectl apply -f externalsecret-vault.yaml
kubectl get externalsecret db-credentials-vault
kubectl get secret db-credentials-k8s
```

### 9. Pod mein use karo

ESO ne jo banaya wo **normal** Kubernetes Secret hai. Toh Part 1 ki sab tricks chalengi:

```yaml
    envFrom:
    - secretRef:
        name: db-credentials-k8s
    volumeMounts:
    - name: db-creds-volume
      mountPath: /app/secrets
      readOnly: true
  volumes:
  - name: db-creds-volume
    secret:
      secretName: db-credentials-k8s
```

```bash
kubectl apply -f pod-with-vault-secret.yaml
kubectl exec -it payments-pod -- env | grep DB_
kubectl exec -it payments-pod -- cat /app/secrets/DB_PASSWORD
```

Vault se ESO, ESO se Secret, Secret se Pod. Chain complete!

Par yaad rakhna: aakhir mein cluster mein ek normal Secret bana hai. Isliye RBAC aur encryption at rest phir bhi zaroori hain.

### 10. Defence in Depth: Das deewarein

> 🖥️ **Screen:** das layers ek ek karke laao

1. `.gitignore` aur `.dockerignore`: secret files Git ya image mein na jaayein.
2. **GitLeaks** pre-commit: hardcoded secret pakdo.
3. Kubernetes Secret use karo, ConfigMap nahi.
4. **RBAC:** sirf zaroorat walon ko access.
5. **Encryption at rest:** etcd mein taala.
6. **AWS Secrets Manager:** managed aur rotated.
7. **Vault:** short-lived credentials.
8. **ESO:** Git mein sirf reference.
9. **Auto rotation:** purana password bekaar.
10. **Audit logging:** kisne kab padha.

Kile ki tarah socho. Ek deewar tooti, toh nau aur khadi hain.

## 💻 Practical / Terminal Touch

Free mein, bina cluster ke, laptop par Vault dev mode chalao:

```bash
# Terminal 1
vault server -dev -dev-root-token-id="root"

# Terminal 2
export VAULT_ADDR='http://127.0.0.1:8200'
vault login root
vault kv put secret/demo password="chai123"
vault kv put secret/demo password="coffee456"
vault kv get secret/demo
vault kv get -version=1 secret/demo
```

Expected result: pehla `get` `coffee456` dega, aur `-version=1` purana `chai123`. Versioning live! Ctrl+C dabao, sab gayab.

AWS mein secret banaya tha? Safai:

```bash
aws secretsmanager delete-secret --secret-id "payment-app/db-credentials" --region us-east-1
```

⚠️ Default mein turant delete nahi hota, recovery window milti hai.

## 🎯 Summary & Outro

Quick recap question: SecretStore aur ExternalSecret mein kya fark hai? Comment karo.

> 🎤 **Cue:** Answer: SecretStore kaunsa locker aur login, ExternalSecret kya laana hai.

Aaj humne AWS Secrets Manager, ESO, Vault aur defence in depth cover kar liya hai.

**Sabse surakshit password wo hai jo Git mein kabhi gaya hi nahi, aur jo kal khud badal jayega.**

Agle videos mein storage: container mara toh data kahan gaya? Like, subscribe, milte hain!
