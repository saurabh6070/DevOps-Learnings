# 🎬 cert-manager, Part 2: Apna CA, Poora Lab — Manuscript

> **Source:** [56-Inompleted-Lab-Vault-Certs-Manager-Integration.md](../56-Inompleted-Lab-Vault-Certs-Manager-Integration.md), "no pre-requisite" explanation se aakhir tak

> **Pehle dekho:** [Part 1](56-Inompleted-Lab-Vault-Certs-Manager-Integration-Part-1.md)

> 🎤 **Cue:** Original lab adhoora tha. Yahan uske chhoote hue hisse jode gaye hain, har jagah bataya hai. Record karne se pehle ek baar apne cluster par chala kar dekho.

## 🎬 Hook

Hey everyone! Welcome to my channel. Paytm ke andar soch lo: payment service, wallet service, notification service. Sab andar hi andar HTTPS mein baat karte hain. Kya har ek ke liye Let's Encrypt jaayenge? Nahi! Unka **apna CA** hai.

Aaj aap bhi apne laptop par apna CA khologe. Poora lab, ek ek step.

## 💡 Core Concept (What)

Zero se. Analogy: **college ka ID card office**.

- **Vault:** ID card office. Card chhaapta aur mohar lagata hai.
- **cert-manager:** class monitor, sabke form jama karke cards laata hai.
- **Issuer:** office ka pata aur monitor ka authority letter.
- **Certificate:** bhara hua form.
- **Secret:** aapki jeb, jahan card aaya.

College ka card college ke andar chalta hai, airport par nahi. Vault ka certificate bhi aisa hi hai: andar bharosa, public browser par nahi.

Aur Vault sirf yahi nahi karta: API keys aur passwords rakhna, aur policies se control, wo bhi.

## 🤔 Why: Let's Encrypt kyun nahi?

- Wo public hai. Andar ke naam, jaise `service.example.local`, ka certificate deta hi nahi.
- Vault private hai: poora control, auto-renewal, zero trust.
- cert-manager dono support karta hai. Bahar Let's Encrypt, andar Vault.

## 🧬 Variations

Kaam ka flow ek line mein:

```text
cert-manager → Vault se maanga → Vault ne sign kiya → Secret mein rakha → app ne use kiya
```

Kaam tabhi hoga jab teen cheezein sahi: **role, policy, authentication**. Lab mein sabse zyada galti inhi mein hoti hai!

## 🏗️ Architecture / Deep Dive

### 1. Chhota version, samajhne ke liye

**Vault ko CA banao:**

```bash
vault secrets enable pki
vault write pki/root/generate/internal common_name=mycompany.com ttl=8760h
```

`8760h` matlab ek saal.

**ClusterIssuer, Vault ka pata:** `server`, `path` jaise `pki_int/sign/my-team`, `caBundle`, aur login.

**Certificate:**

```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: web-cert
spec:
  secretName: web-cert-secret
  commonName: web.mycompany.com
  dnsNames:
    - web.mycompany.com
  issuerRef:
    name: vault-issuer
    kind: ClusterIssuer
```

Note mein sirf `commonName` hai. Browsers `dnsNames` dekhte hain, isliye dono likho.

**Ingress mein:**

```yaml
tls:
  - hosts:
      - web.mycompany.com
    secretName: web-cert-secret
```

Ab asli lab!

### 2. Step 1: Vault lagao

K3s, Minikube, koi bhi lab cluster:

```bash
helm repo add hashicorp https://helm.releases.hashicorp.com
helm repo update

helm install vault hashicorp/vault \
  --set "server.dev.enabled=false" \
  --set "injector.enabled=false"

kubectl get pods
```

`vault-0` `0/1` dikhega. Normal hai! Tijori abhi **sealed** hai.

**Kholo:**

```bash
kubectl exec vault-0 -- vault operator init -key-shares=1 -key-threshold=1 -format=json > init.json
VAULT_UNSEAL_KEY=$(jq -r '.unseal_keys_b64[0]' init.json)
VAULT_ROOT_TOKEN=$(jq -r .root_token init.json)

kubectl exec vault-0 -- vault operator unseal "$VAULT_UNSEAL_KEY"
kubectl exec vault-0 -- vault login "$VAULT_ROOT_TOKEN"
```

> 🎤 **Cue:** Note ye sab Pod ke andar karta hai, `/init.json` mein likh kar aur `jq` se. Vault ki image mein na `jq` hai, na `/` mein likhne ki permission. Isliye yahan laptop par, wahan `jq` chahiye.

⚠️ `init.json` mein poore Vault ki chaabi hai! Git mein kabhi nahi, lab ke baad delete. Ek hi key share sirf lab mein, production mein 5 mein se 3.

**CA banao:**

```bash
kubectl exec -it vault-0 -- sh
```

Ab Pod ke andar:

```bash
vault secrets enable pki
vault secrets tune -max-lease-ttl=87600h pki
vault write pki/root/generate/internal common_name="example.local" ttl=87600h
vault write pki/config/urls \
  issuing_certificates="http://vault.default:8200/v1/pki/ca" \
  crl_distribution_points="http://vault.default:8200/v1/pki/crl"
vault write pki/roles/pki-role \
  allowed_domains="example.local" allow_subdomains=true \
  require_cn=false max_ttl="72h"
```

- PKI engine on.
- 10 saal tak ki ijaazat.
- Root CA bana. Private key Vault ke **andar** hi, isliye `internal`.
- CA aur CRL ke pate.
- Role: sirf `example.local` ke andar ke naam, zyada se zyada 72 ghante.

`require_cn=false` maine joda hai, kyunki hamare Certificate mein sirf `dnsNames` honge. Aur production mein root se seedha sign nahi karte, intermediate CA rakhte hain.

**Policy, jo note mein bani hi nahi:**

```bash
vault policy write pki - <<EOF
path "pki/sign/pki-role" {
  capabilities = ["create", "update"]
}
EOF
```

Role `policies=pki` bolta hai, par `pki` naam ki policy thi hi nahi! Iske bina "permission denied". Yahi is lab ka chhupa hua khalnaayak tha.

### 3. Step 2: Kubernetes auth

Abhi bhi Pod ke andar:

```bash
vault auth enable kubernetes
vault write auth/kubernetes/config \
  kubernetes_host="https://${KUBERNETES_PORT_443_TCP_ADDR}:443"

vault write auth/kubernetes/role/cert-manager-role \
  bound_service_account_names=cert-manager \
  bound_service_account_namespaces=cert-manager \
  audience="vault://vault-issuer" \
  policies=pki \
  ttl=20m
exit
```

Matlab: "sirf `cert-manager` namespace ka `cert-manager` ServiceAccount, aur use sirf `pki` policy, 20 minute ke liye."

> 🎤 **Cue:** Note mein `token_reviewer_jwt` aur `kubernetes_ca_cert` bhi haath se diye hain. Vault cluster ke andar ho toh ye khud padhta hai, aur haath se diya token expire ho jaata hai. `audience` cert-manager ke token ke saath match hona chahiye: `vault://` plus ClusterIssuer ka naam.

🗣️ `default` namespace ka koi Pod isi role se login kar payega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi, namespace aur ServiceAccount dono match hone chahiye.

### 4. Step 3: cert-manager

```bash
helm repo add jetstack https://charts.jetstack.io
helm repo update
helm install cert-manager jetstack/cert-manager \
  --namespace cert-manager --create-namespace \
  --set crds.enabled=true

kubectl wait -n cert-manager --for=condition=Available deployment --all --timeout=180s
```

Ek chhoti permission, jo note mein nahi hai: cert-manager ko us ServiceAccount ka token banane do.

```bash
kubectl create role vault-token -n cert-manager \
  --verb=create --resource=serviceaccounts/token --resource-name=cert-manager
kubectl create rolebinding vault-token -n cert-manager \
  --role=vault-token --serviceaccount=cert-manager:cert-manager
```

### 5. Step 4: ClusterIssuer

CA certificate nikaalo:

```bash
kubectl exec vault-0 -- vault read -field=certificate pki/cert/ca > vault-ca.crt
kubectl create secret generic vault-ca-cert \
  --namespace cert-manager \
  --from-file=ca.crt=vault-ca.crt
```

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: vault-issuer
spec:
  vault:
    server: http://vault.default:8200
    path: pki/sign/pki-role
    auth:
      kubernetes:
        mountPath: /v1/auth/kubernetes
        role: cert-manager-role
        serviceAccountRef:
          name: cert-manager
```

```bash
kubectl apply -f cluster-issuer.yaml
kubectl get clusterissuer
kubectl describe clusterissuer vault-issuer
```

`Ready True`, "Vault verified".

> 🎤 **Cue:** Note mein `caBundleSecretRef` bhi hai. Wo Vault ke **HTTPS** server ko check karne ke liye hai. Hamara lab `http` par hai, toh zaroorat nahi. Wo CA file apps ke kaam aayegi, certificate par bharosa karne ke liye. Note mein path `pki/ca` hai; `vault read` ke liye `pki/cert/ca`. ⚠️ Production mein hamesha `https`.

### 6. Step 5: Certificate maango

```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: example-tls
  namespace: default
spec:
  secretName: example-tls-secret
  duration: 48h
  renewBefore: 16h
  dnsNames:
    - service.example.local
  issuerRef:
    name: vault-issuer
    kind: ClusterIssuer
```

```bash
kubectl apply -f certificate.yaml
```

`duration` kyun? cert-manager default 90 din maangta hai, par hamara role sirf 72 ghante deta hai. 48 maango, 16 bache toh naya lao.

### 7. Step 6: Saboot

```bash
kubectl get certificate example-tls
kubectl describe certificate example-tls
kubectl get secret example-tls-secret -o yaml
```

Secret mein `tls.crt` aur `tls.key`. ID card jeb mein!

Atke? Upar se neeche: ClusterIssuer Ready? Certificate events? `kubectl describe certificaterequest`? cert-manager logs? "permission denied" matlab policy ya role.

### 8. Bada sawaal: Cluster ke apne certificates?

"Ab kya API server, etcd ke certificates bhi khud renew honge?" Jawab: **nahi!**

Wo `/etc/kubernetes/pki` mein hain, cert-manager unhe chhoota bhi nahi. Socho, cert-manager khud API server par chalta hai. API server ka certificate mara, toh use theek kaun karega?

**kubeadm:**

```bash
sudo kubeadm certs check-expiration
sudo kubeadm certs renew all
sudo systemctl restart kubelet
```

> 🎤 **Cue:** Sirf kubelet restart kaafi nahi. API server, controller-manager, scheduler aur etcd static Pods ko bhi restart karna padta hai: unke manifest thodi der `/etc/kubernetes/manifests/` se bahar rakho, phir wapas. Aur `kubeadm upgrade` har baar certificates khud renew karta hai. Regular upgrade karne wale ko ye dard nahi hota.

**Kubelet:** apna client certificate khud badalta hai, `rotateCertificates: true`, folder `/var/lib/kubelet/pki`. Purane style mein flags `--rotate-certificates=true` aur `--cert-dir`.

**Vault se control plane automate?** Ho sakta hai, par certificates badlo, sab components ko naya CA samjhao, HA plan banao. Ek galti, poora control plane down. Isliye aam taur par koi nahi karta. K3s apne certificates khud sambhaalta hai.

**Rule yaad rakho:**

- API server, etcd: kubeadm ya cloud provider.
- Kubelet: khud.
- Ingress aur apps: cert-manager.

## 💻 Practical / Terminal Touch

Certificate khol kar dekho, aur renew karao:

```bash
kubectl get secret example-tls-secret -o jsonpath='{.data.tls\.crt}' | base64 -d \
  | openssl x509 -noout -issuer -serial -enddate -ext subjectAltName

# Zabardasti naya: Secret hatao
kubectl delete secret example-tls-secret
sleep 5
kubectl get secret example-tls-secret -o jsonpath='{.data.tls\.crt}' | base64 -d \
  | openssl x509 -noout -serial

# Safai
kubectl delete certificate example-tls
kubectl delete secret example-tls-secret
kubectl delete clusterissuer vault-issuer
helm uninstall cert-manager -n cert-manager
helm uninstall vault
kubectl delete pvc data-vault-0
rm init.json vault-ca.crt
```

⚠️ `delete pvc` se Vault ka saara data jaata hai, sirf lab mein.

Expected result: issuer `CN = example.local`, yaani **aapka apna CA**! Aur doosri baar serial number alag. Naya certificate, bina ek form bhare.

## 🎯 Summary & Outro

Quick recap question: etcd ka certificate expire ho raha hai. cert-manager ya kubeadm? Type in the chat!

> 🎤 **Cue:** Answer: kubeadm.

Aaj humne Vault CA, policy, Kubernetes auth, ClusterIssuer aur control plane certificates cover kar liya hai.

**Tutorial copy karna aasaan hai. Adhoora tutorial poora karna engineering hai.**

Agle do videos poori series ka revision: roz ke commands aur CKA cheat sheet. Milte hain!
