# 🎬 cert-manager, Part 1: HTTPS Apne Aap — Manuscript

> **Source:** [56-Inompleted-Lab-Vault-Certs-Manager-Integration.md](../56-Inompleted-Lab-Vault-Certs-Manager-Integration.md), shuru se "Why Use Vault as a CA?" tak

## 🎬 Hook

Hey everyone! Welcome to my channel. Kabhi website kholi aur laal screen aayi: "Your connection is not private"? Badi badi companies ke saath ho chuka hai. Hacker ne nahi kiya. Bas kisi ko **certificate renew karna yaad nahi raha**.

Aaj ek robot rakhte hain jo kabhi nahi bhoolta: **cert-manager**.

## 💡 Core Concept (What)

Aaj ki analogy: **PUC certificate**. Gaadi ka pollution certificate har kuch mahine renew karna padta hai.

- **CA**, Certificate Authority: PUC centre, jo jaanch kar certificate deta hai.
- **cert-manager:** aapka driver, jo khud date yaad rakhta hai, centre jaata hai, naya laakar dashboard mein rakh deta hai.

Dhyan se: driver certificate **khud nahi banata**. Wo CA se laata hai. Interview mein log yahin galti karte hain!

## 🤔 Why

- Certificate khud aana aur khud renew hona.
- Kai CA: Let's Encrypt, Vault, self-signed, Venafi.
- Pod se Pod mTLS ke liye bhi.
- Sab CRD, yaani YAML, toh GitOps ke saath fit.

## 🧬 Variations: Do CA

- **Let's Encrypt:** public, free. Har browser bharosa karta hai. Public websites ke liye.
- **HashiCorp Vault:** private, aapka apna. Andar ki services, mTLS, compliance. Browser default mein bharosa nahi karega.

Let's Encrypt poochta hai, "ye domain tumhara hai? Saboot do", yaani ACME challenge. Vault poochta hai, "tum kaun ho? Login karo", yaani Token, AppRole ya Kubernetes auth. Renew dono mein cert-manager karata hai.

## 🏗️ Architecture / Deep Dive

### 1. Poora flow

> 🖥️ **Screen:** [56-cert-manager-vault-flow.gif](../images/56-cert-manager-vault-flow.gif)

1. Aapne **Certificate** banaya: "mujhe is domain ka chahiye".
2. cert-manager ne **Issuer** dekha: kis CA se?
3. Private key banayi, CA ko signing request bheji.
4. CA ne check karke sign kiya.
5. Key aur certificate ek **Secret** mein.
6. Ingress ne wo Secret laga liya. HTTPS on!

`Issuer` ek namespace ka, `ClusterIssuer` poore cluster ka.

### 2. Install

```bash
helm repo add jetstack https://charts.jetstack.io
helm repo update
helm install cert-manager jetstack/cert-manager \
  --namespace cert-manager \
  --create-namespace \
  --set crds.enabled=true

kubectl get pods -n cert-manager
```

Teen Pods: controller, webhook, cainjector.

> 🎤 **Cue:** Note mein `--set installCRDs=true` hai, wo purana naam hai. Ab `crds.enabled=true`.

### 3. Let's Encrypt wala Issuer

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-http
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: your-email@example.com
    privateKeySecretRef:
      name: letsencrypt-http-private-key
    solvers:
    - http01:
        ingress:
          ingressClassName: nginx
```

```bash
kubectl apply -f cluster-issuer.yaml
```

- `server`: Let's Encrypt ka pata.
- `privateKeySecretRef`: aapke account ki chaabi.
- `http01`: Let's Encrypt aapke domain par ek khaas file kholega. Mili, toh domain aapka. Note mein `class: nginx` hai, wo bhi chalta hai.

Isliye port 80 internet se khula hona chahiye. Andar ka cluster ya wildcard `*.example.com` ho toh **DNS-01**.

⚠️ Pehle **staging** server par test karo: `https://acme-staging-v02.api.letsencrypt.org/directory`. Production par baar baar galti ki, toh rate limit, aur ghanton ya dino tak band!

### 4. Certificate maango

```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: myapp-cert
  namespace: default
spec:
  secretName: myapp-tls
  issuerRef:
    name: letsencrypt-http
    kind: ClusterIssuer
  dnsNames:
    - myapp.example.com
```

Domain, kis CA se, aur kahan rakhna hai. Bas teen baatein!

🗣️ Is certificate ki private key kahan milegi? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: Secret `myapp-tls` mein, `tls.key`. Isliye us Secret par RBAC sakht rakho.

### 5. Renewal

Robot baar baar dekhta hai, expiry se pehle naya laata hai, usi Secret ko update karta hai, aur Ingress controller naya utha leta hai. Aapko kuch nahi karna. App khud file padhti ho toh use reload karna padega.

### 6. Atak gaya? Detective chain

```bash
kubectl describe certificate <name>
kubectl describe order <name>
kubectl describe challenge <name>
kubectl logs -l app=cert-manager -n cert-manager
```

Upar se neeche: Certificate, Order, Challenge. Sabse neeche wale mein asli wajah. Order aur Challenge sirf Let's Encrypt jaise ACME mein hote hain.

**Aam galtiyan:**

- DNS record galat.
- Ingress bahar se nahi khulta.
- HTTP-01 fail: port 80 ya path.
- Rate limit: staging use karo.

### 7. Vault se jodna: Kya chahiye

- Vault, jisme **PKI engine** on ho, yaani wo CA ban sake.
- cert-manager installed.
- Vault mein login ka tareeka.
- Ek policy jo sirf signing ki ijaazat de.

### 8. Login tareeka A: AppRole

Username password jaisa, par machines ke liye: `roleId` aur `secretId`.

```bash
vault auth enable approle
vault write -f auth/approle/role/cert-role \
  secret_id_ttl=768h token_policies=pki
```

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: cert-manager-vault-approle
  namespace: sandbox
type: Opaque
data:
  secretId: <base64-of-secretId>
```

> 🎤 **Cue:** Note mein Secret `default` namespace mein hai, par Issuer `sandbox` mein. Issuer sirf apne namespace ka Secret dekhta hai, isliye yahan `sandbox`. ⚠️ `secret_id_ttl` khatam hua toh renewal bhi ruk jayega!

### 9. Login tareeka B: Kubernetes auth

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: vault-cluster-issuer
spec:
  vault:
    server: https://vault.default:8200
    path: pki_int/sign/example-dot-com
    caBundleSecretRef:
      name: vault-ca-cert
      key: ca.crt
    auth:
      kubernetes:
        mountPath: /v1/auth/kubernetes
        role: issuer
        serviceAccountRef:
          name: vault-issuer
```

Koi password store nahi. Pod ki pehchaan hi kaafi. **Yahi behtar tareeka hai.**

> 🎤 **Cue:** Note mein `path` nahi hai, wo zaroori hai. Aur `secretRef` ke saath lamba chalne wala token hai; naya tareeka `serviceAccountRef`, jisme token chhota aur khud banta hai. Part 2 mein iska poora setup.

### 10. AppRole wala Issuer aur Certificate

```yaml
apiVersion: cert-manager.io/v1
kind: Issuer
metadata:
  name: vault-issuer
  namespace: sandbox
spec:
  vault:
    server: https://vault.local
    path: pki_int/sign/example-dot-com
    caBundle: <base64 CA PEM>
    auth:
      appRole:
        path: approle
        roleId: "<role-id>"
        secretRef:
          name: cert-manager-vault-approle
          key: secretId
---
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: demo-example-com
  namespace: sandbox
spec:
  secretName: demo-example-tls
  issuerRef:
    name: vault-issuer
    kind: Issuer
  commonName: demo.example.com
  dnsNames:
    - demo.example.com
```

- `path`: Vault mein kahan sign karana hai. `pki_int` matlab intermediate CA, `example-dot-com` role.
- `caBundle`: Vault asli hai, ye kaise pata chalega.

Check:

```bash
kubectl get issuer vault-issuer -n sandbox -o yaml
kubectl get certificate demo-example-com -n sandbox
kubectl describe certificate demo-example-com -n sandbox
kubectl get secret demo-example-tls -n sandbox -o yaml
```

Dono par `Ready: True`. ⚠️ Aakhri command private key dikhati hai, screen share par mat chalana.

### 11. Best practices

- Kubernetes auth ho sake toh wahi, warna AppRole.
- `secretId` Secret mein, Git mein nahi.
- Vault policy sirf ek role ko sign karne ki.
- Vault ka CA bhi do, taaki TLS check ho.
- cert-manager ke events aur logs par nazar.

**Vault CA kyun?** Ek jagah control: kitne din valid, kis kaam ka, kab radd. Services ke beech andar ka bharosa.

## 💻 Practical / Terminal Touch

Bina domain, bina Vault. Self-signed se robot ko kaam karte dekho:

```yaml
apiVersion: cert-manager.io/v1
kind: Issuer
metadata:
  name: khud
spec:
  selfSigned: {}
---
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: demo-cert
spec:
  secretName: demo-tls
  dnsNames: ["demo.example.com"]
  issuerRef:
    name: khud
```

```bash
kubectl apply -f demo.yaml
kubectl get certificate demo-cert
kubectl get secret demo-tls -o jsonpath='{.data.tls\.crt}' | base64 -d | openssl x509 -noout -ext subjectAltName -dates

# Secret delete karo, robot dekho
kubectl delete secret demo-tls
sleep 5
kubectl get secret demo-tls

kubectl delete -f demo.yaml
kubectl delete secret demo-tls
```

Expected result: `READY True`, `DNS:demo.example.com`, aur dates. Secret delete kiya, paanch second mein naya bana diya! Certificate hatane par Secret default mein bacha rehta hai, isliye alag se delete kiya.

## 🎯 Summary & Outro

Quick recap question: cert-manager khud certificate sign karta hai? Type in the chat!

> 🎤 **Cue:** Answer: aam taur par nahi, CA karta hai. cert-manager maangta, rakhta aur renew karta hai.

Aaj humne cert-manager, Let's Encrypt, Vault, AppRole aur Kubernetes auth cover kar liya hai.

**Jo kaam insaan bhool sakta hai, wo insaan ko mat do.**

Part 2 mein zero se poora lab: K3s, Vault, cert-manager, aur apna CA. Milte hain!
