# 🎬 ServiceAccounts aur Tokens — Manuscript

> **Source:** [30-ServiceAccounts-and-Tokens.md](<../30-ServiceAccounts-and-Tokens.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Metro mein do tarah ke ticket hain. Ek token, jo aaj hi chalega. Aur socho agar ek aisa token hota jo **kabhi expire na ho**. Kho gaya toh jisko mila, zindagi bhar free ghoomega!

Kubernetes mein pehle exactly aisa hi tha. Pods ke tokens kabhi expire nahi hote the. Aaj dekhenge kya badla, kyun badla, aur aap safe kaise rahoge.

## 💡 Core Concept (What)

**ServiceAccount** Pods aur programs ki pehchaan hai, insaanon ki nahi.

Metro wali analogy:

- **ServiceAccount:** aapka naam, kaun ho.
- **Token:** ticket, jo gate par dikhate ho.
- **RBAC:** kaunse platform par ja sakte ho.
- **API server:** gate.

> 🖥️ **Screen:** [31-rbac-request-check.gif](../images/31-rbac-request-check.gif)

Gate do sawaal poochta hai. "Kaun ho?" Token. "Kya karne ki ijaazat hai?" Role.

## 🤔 Why

- CI/CD tools, monitoring aur operators ko Kubernetes API se baat karni hoti hai.
- Har app ki alag pehchaan, alag permission.
- Token leak Kubernetes ki sabse common security galtiyon mein se hai.

Har namespace mein ek `default` ServiceAccount khud banta hai. Usko apps ke liye use mat karo. Har app ka apna!

## 🧬 Variations: Purana ticket vs naya ticket

> 🖥️ **Screen:** comparison table

- **Legacy Secret token:** kabhi expire nahi. etcd mein Secret ban kar pada hai. Rotation haath se. Leak hua toh bada khatra.
- **Bound token**, 1.24 se default: thodi der ka, lagbhag ek ghanta. Pod se bandha. kubelet khud badalta hai. Kisi khaas audience ke liye.

1.24 ke baad ServiceAccount banane par Secret khud **nahi** banta. Purane tutorial mein "secret dhoondo" likha ho, toh samajh jao ki wo purana hai.

## 🏗️ Architecture / Deep Dive

### 1. Basic commands

```bash
kubectl create serviceaccount my-app-sa -n my-namespace
kubectl get serviceaccounts -n my-namespace
kubectl get sa -n my-namespace
kubectl get sa --all-namespaces
kubectl describe sa my-app-sa -n my-namespace

# ⚠️ Isse chalne wali apps ka access toot jayega
kubectl delete sa my-app-sa -n my-namespace
```

`sa` short form hai. Aadha typing bach gaya!

### 2. Pod ko pehchaan do

```yaml
spec:
  template:
    spec:
      serviceAccountName: my-app-sa
      automountServiceAccountToken: true
      containers:
        - name: app
          image: myregistry/my-app:latest
```

`serviceAccountName` nahi likha? Chupke se `default` lag jayega. Aur agar app ko Kubernetes API se baat hi nahi karni, toh `automountServiceAccountToken: false`. Ticket hi mat do, toh khoyega kya?

### 3. Permission do: Least privilege

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: my-app-sa
  namespace: my-namespace
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: my-app-role
  namespace: my-namespace
rules:
  - apiGroups: [""]
    resources: ["pods", "configmaps"]
    verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: my-app-binding
  namespace: my-namespace
subjects:
  - kind: ServiceAccount
    name: my-app-sa
    namespace: my-namespace
roleRef:
  kind: Role
  name: my-app-role
  apiGroup: rbac.authorization.k8s.io
```

Teen tukde: kaun, kya, aur dono ko jodne wala. RBAC ki poori kahani agle video mein.

Poore cluster ka access chahiye? `my-app-cluster-binding` naam ka ClusterRoleBinding, `view` ClusterRole ke saath:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: my-app-cluster-binding
subjects:
  - kind: ServiceAccount
    name: my-app-sa
    namespace: my-namespace
roleRef:
  kind: ClusterRole
  name: view
  apiGroup: rbac.authorization.k8s.io
```

⚠️ `cluster-admin` mat dena. Wo VIP pass hai, sab kuch khul jaata hai.

```bash
kubectl apply -f rbac.yaml

# Ya seedha command se
kubectl create rolebinding my-app-binding \
  --role=my-app-role \
  --serviceaccount=my-namespace:my-app-sa \
  -n my-namespace
```

Format dhyan se: `namespace:naam`.

### 4. Token rotation: Ticket khud renew

> 🖥️ **Screen:** [30-token-rotation.gif](../images/30-token-rotation.gif)

1. kubelet API server se token maangta hai.
2. Pod ke andar file mein likhta hai.
3. Lagbhag 80 percent time hone par naya token laakar file badal deta hai.
4. App ko file **dobara padhni** hai.

Yahin log phaste hain! App ne start par token padha, memory mein rakh liya, aur ek din `401 Unauthorized`. File toh nayi thi, app ne dekha hi nahi. Official client libraries ye khud sambhaal leti hain.

> 🎤 **Cue:** Ek baareek baat: kai clusters mein default mount wale token ko API server purani apps ki madad ke liye zyada der tak maan leta hai. Us par bharosa mat karo, file dobara padhna hi sahi hai.

### 5. Apni marzi ka token

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-app-pod
  namespace: my-namespace
spec:
  serviceAccountName: my-app-sa
  containers:
    - name: app
      image: myregistry/my-app:latest
      volumeMounts:
        - name: sa-token
          mountPath: /var/run/secrets/tokens
          readOnly: true
  volumes:
    - name: sa-token
      projected:
        sources:
          - serviceAccountToken:
              path: token
              expirationSeconds: 1800
              audience: internal-service
```

- `expirationSeconds`: kitni der. Minimum 600, yaani 10 minute.
- `audience`: kis ke liye. Metro ka ticket bus mein nahi chalega!
- `path`: file ka naam.

API server ka flag `--service-account-max-token-expiration` **maximum** limit lagata hai, default nahi.

App ke andar har baar taaza padho:

```bash
TOKEN_PATH=/var/run/secrets/tokens/token
TOKEN=$(cat "$TOKEN_PATH")
```

### 6. Haath se token banao

Debugging ya CI/CD ke liye, 1.24 se:

```bash
kubectl create token my-app-sa -n my-namespace
kubectl create token my-app-sa -n my-namespace --duration=15m
kubectl create token my-app-sa -n my-namespace --duration=24h
kubectl create token my-app-sa -n my-namespace --audience=vault --duration=15m
```

Pehla default ek ghante ka. Phir apna time. Aakhri sirf Vault ke liye, isse Kubernetes API nahi khulegi. `24h` maanga, par cluster ki limit kam ho toh kam milega.

Test karo:

```bash
TOKEN=$(kubectl create token my-app-sa -n my-namespace)
curl -H "Authorization: Bearer $TOKEN" https://<api-server>/api/v1/namespaces/my-namespace/pods
```

Certificate error aaye toh cluster ka CA do, `--cacert ca.crt`. ⚠️ Token ko video, chat ya Git mein kabhi mat daalna.

🗣️ `--audience=vault` wala token Kubernetes API par bheja. Kya hoga? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: 401. Ticket galat gate ka hai.

### 7. Purana wala, sirf majboori mein

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: my-app-sa-token
  namespace: my-namespace
  annotations:
    kubernetes.io/service-account.name: my-app-sa
type: kubernetes.io/service-account-token
```

`namespace` maine joda hai, kyunki Secret usi namespace mein hona chahiye jahan ServiceAccount hai.

```bash
kubectl apply -f legacy-token-secret.yaml
kubectl get secret my-app-sa-token -n my-namespace -o jsonpath='{.data.token}' | base64 -d
```

⚠️ Chaar khatre: expire nahi hota, etcd mein aasaani se decode hota hai, audit mushkil, aur haath se hatana padta hai.

### 8. Cloud ki chaabi bhi nahi chahiye!

ServiceAccount ka token dekar cloud se short-lived credential lo. Isse **identity federation** kehte hain:

- **AWS:** IRSA, aur naya EKS Pod Identity bhi.
- **GCP:** Workload Identity.
- **Azure:** Workload Identity.
- **Vault:** Kubernetes auth method.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: my-app-sa
  namespace: my-namespace
  annotations:
    iam.gke.io/gcp-service-account: my-gcp-sa@project-id.iam.gserviceaccount.com
```

Pod mein koi AWS key nahi, koi JSON file nahi. Khoobsurat!

### 9. Troubleshooting

> 🖥️ **Screen:** symptoms aur fix ki table

- **401:** token purana ya cache kiya hua. File dobara padho.
- **403:** pehchaan theek, permission nahi. RBAC dekho.
- **Token mount nahi hua:** `automountServiceAccountToken: false` toh nahi?
- **Ek ghante baad app tooti:** rotation handle nahi kiya.
- **Bahar ki service ne mana kiya:** `audience` galat.

Yaad rakho: **401 matlab "kaun ho?" 403 matlab "jaanta hoon, par allowed nahi."**

```bash
kubectl describe sa <name> -n <namespace>
kubectl auth can-i list pods --as=system:serviceaccount:<ns>:<sa>
kubectl get events -n <namespace> --field-selector involvedObject.name=<pod>
```

`auth can-i` aapka best friend hai.

### 10. Best practices aur audit

- Har app ka apna SA, kam se kam permission.
- API nahi chahiye toh auto-mount band.
- Chhota expiry, sahi audience.
- Legacy tokens nahi.
- Bekaar SA aur bindings hatao.
- Audit logs dekhte raho.

```bash
kubectl get sa --all-namespaces
kubectl get rolebinding,clusterrolebinding --all-namespaces -o wide

# Ek SA kahan kahan juda hai
kubectl get rolebinding,clusterrolebinding --all-namespaces -o json | \
  jq '.items[] | select(.subjects[]?.name=="my-app-sa")'
```

## 💻 Practical / Terminal Touch

```bash
kubectl create namespace my-namespace
kubectl create sa my-app-sa -n my-namespace
kubectl create role my-role --verb=get,list --resource=pods -n my-namespace
kubectl create rolebinding my-binding --role=my-role --serviceaccount=my-namespace:my-app-sa -n my-namespace

kubectl auth can-i get pods --as=system:serviceaccount:my-namespace:my-app-sa -n my-namespace
kubectl auth can-i delete pods --as=system:serviceaccount:my-namespace:my-app-sa -n my-namespace
kubectl create token my-app-sa --duration=15m -n my-namespace

kubectl delete namespace my-namespace
```

Expected result: pehla `yes`, doosra `no`, phir ek lamba sa token. `-n` bhool gaye toh jawab `no` aayega, kyunki permission sirf us namespace ki hai.

## 🎯 Summary & Outro

Quick recap question: 401 aur 403 mein kya fark hai? Comment karo.

> 🎤 **Cue:** Answer: 401 pehchaan ki problem, 403 permission ki.

Aaj humne ServiceAccounts, token types, rotation, projected tokens aur cloud identity cover kar liya hai.

**Jo chaabi kabhi expire nahi hoti, wo chaabi nahi, khula darwaza hai.**

Agle video mein RBAC poori detail mein. Like, subscribe, milte hain!
