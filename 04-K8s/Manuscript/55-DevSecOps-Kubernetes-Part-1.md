# 🎬 DevSecOps Kubernetes, Part 1: Deewarein aur Darwaze — Manuscript

> **Source:** [55-DevSecOps-Kubernetes.md](../55-DevSecOps-Kubernetes.md), sections 1 se 4

> **Pehle dekho:** [25-Resource-Quotas.md](25-Resource-Quotas.md), [31-RBAC-Roles, ClusterRoles, Bindings.md](<31-RBAC-Roles, ClusterRoles, Bindings.md>) aur [39-Network-Policy.md](39-Network-Policy.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Aapke UPI app ka cluster. Ek chhote se blog Pod mein ek purani library. Hacker ghusa. Wahan se payment database tak kitne kadam?

Default cluster mein: **ek**. Chaunk gaye? Aaj ek company ka cluster lete hain, teen teams ke saath, aur use qila banate hain. Poora hands-on, do parts mein.

## 💡 Core Concept (What)

DevSecOps matlab security aakhir mein nahi, har step mein.

Analogy: **qila**. Ek deewar kaafi nahi hoti. Khaai, deewar, darwaza, sipahi, tijori. Ek toota toh doosra khada hai. Isi ko **defence in depth** kehte hain.

Part 1: deewarein, pehchaan patra aur andar ke darwaze. Part 2: gate ka inspector, sipahi ki wardi, tijori aur CI/CD.

## 🤔 Why: Hamla kahan se?

> 🖥️ **Screen:** threat surface table

Aath khule darwaze:

1. **Network:** sab Pods sabse baat karte hain.
2. **RBAC:** zyada permission.
3. **Secrets:** sirf Base64.
4. **Images:** bina scan ki.
5. **Policies:** koi check nahi, kuch bhi deploy.
6. **Pod identity:** root ban kar chal rahe.
7. **Namespaces:** teams alag nahi.
8. **Supply chain:** anjaan Helm charts.

Aur ilaaj ki checklist: Namespaces aur quota, least privilege RBAC, default deny network, Kyverno, non-root, External Secrets, Trivy scan, audit logging.

## 🧬 Variations: Kis darje ki deewar?

- Alag namespace: halki deewar, kamre.
- Alag nodes: majboot.
- Alag cluster: sabse majboot. Dushman tenants ho toh yahi.

## 🏗️ Architecture / Deep Dive

### 1. Namespaces: Teen team, teen kamre

> 🖥️ **Screen:** note ka single cluster tree

Payments, Shipment, Scores. Ek EKS cluster.

```bash
kubectl create ns payment-ns
kubectl create ns shipment-ns
kubectl create ns score-ns
kubectl get namespaces

kubectl create deploy nginx-payments --image=nginx -n payment-ns
kubectl create deploy nginx-shipment --image=nginx -n shipment-ns
kubectl get pods -n payment-ns
kubectl get pods -n shipment-ns
```

Namespace se kya milta hai? RBAC, NetworkPolicy, quota aur Secrets, sabki hadd.

⚠️ Par namespace **khud** deewar nahi hai! Sirf line kheenchi hai. RBAC aur NetworkPolicy lagaoge tabhi deewar khadi hogi.

YAML se:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: payment-ns
  labels:
    team: payments
    environment: production
    pod-security.kubernetes.io/enforce: restricted
```

```bash
kubectl apply -f namespace-payment.yaml
```

> 🎤 **Cue:** `restricted` label ke baad saada `nginx` image ke **naye** Pods reject honge, kyunki wo root se chalti hai. Isliye maine nginx pehle banaya. Part 2 mein poora samjhenge.

### 2. ResourceQuota: Kharche ki hadd

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: payment-ns-quota
  namespace: payment-ns
spec:
  hard:
    requests.cpu: "4"
    requests.memory: "8Gi"
    limits.cpu: "8"
    limits.memory: "16Gi"
    pods: "20"
    services: "10"
    persistentvolumeclaims: "5"
    secrets: "20"
    configmaps: "20"
```

```bash
kubectl apply -f resourcequota-payment.yaml
kubectl describe resourcequota payment-ns-quota -n payment-ns
```

Security mein kyun? Hacker ne crypto mining ke 500 Pods chalane chahe? 20 par ruk gaya!

### 3. LimitRange: Har Pod ka default

```yaml
apiVersion: v1
kind: LimitRange
metadata:
  name: payment-ns-limits
  namespace: payment-ns
spec:
  limits:
  - type: Container
    default:
      cpu: "500m"
      memory: "256Mi"
    defaultRequest:
      cpu: "100m"
      memory: "128Mi"
    max:
      cpu: "2"
      memory: "2Gi"
    min:
      cpu: "50m"
      memory: "64Mi"
```

```bash
kubectl apply -f limitrange-payment.yaml
kubectl describe limitrange payment-ns-limits -n payment-ns
```

Dono saath kyun? Quota laga aur Pod ne limits nahi likhi, toh reject. LimitRange khud bhar deta hai.

### 4. RBAC: Pehchaan patra

> 🖥️ **Screen:** [31-rbac-objects.png](../images/31-rbac-objects.png)

ServiceAccount kaun, Role kya, Binding dono ko jodta hai. Cluster bhar ke liye ClusterRole aur ClusterRoleBinding.

**Apna ServiceAccount:**

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: payments-sa
  namespace: payment-ns
automountServiceAccountToken: false
```

```bash
kubectl apply -f serviceaccount-payments.yaml
kubectl get serviceaccounts -n payment-ns
```

`automountServiceAccountToken: false` matlab, API server se baat nahi karni toh chaabi jeb mein rakho hi mat. Hacker ko milegi kya?

> 🎤 **Cue:** Naye cluster mein `default` ServiceAccount ke paas khaas permission nahi hoti. Khatra tab hai jab koi use permission de deta hai, aur tab us namespace ke **saare** Pods ko mil jaati hai.

**Deployment mein:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payments-app
  namespace: payment-ns
spec:
  replicas: 2
  selector:
    matchLabels:
      app: payments
  template:
    metadata:
      labels:
        app: payments
    spec:
      serviceAccountName: payments-sa
      automountServiceAccountToken: false
      containers:
      - name: payments
        image: payments-app:1.0
        resources:
          requests:
            cpu: "100m"
            memory: "128Mi"
          limits:
            cpu: "500m"
            memory: "256Mi"
```

**Role, sirf dekho:**

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: payments-readonly
  namespace: payment-ns
rules:
  - apiGroups: [""]
    resources: ["pods", "pods/log"]
    verbs: ["get", "list", "watch"]
  - apiGroups: [""]
    resources: ["configmaps"]
    verbs: ["get", "list"]
  - apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["get", "list", "watch"]
```

**Binding:**

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: payments-readonly-binding
  namespace: payment-ns
subjects:
  - kind: ServiceAccount
    name: payments-sa
    namespace: payment-ns
roleRef:
  kind: Role
  name: payments-readonly
  apiGroup: rbac.authorization.k8s.io
```

```bash
kubectl apply -f role-payments-readonly.yaml
kubectl apply -f rolebinding-payments.yaml

kubectl auth can-i get pods --namespace=payment-ns --as=system:serviceaccount:payment-ns:payments-sa
kubectl auth can-i delete pods --namespace=payment-ns --as=system:serviceaccount:payment-ns:payments-sa
```

Pehla `yes`, doosra `no`. `can-i` aapka sabse achha dost!

🗣️ `payments-sa` Secrets padh sakta hai? Role dobara dekho. Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi, list mein secrets hai hi nahi.

### 5. ClusterRole: Monitoring wale ke liye

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: cluster-monitoring-role
rules:
  - apiGroups: [""]
    resources: ["pods", "nodes", "namespaces", "services", "endpoints"]
    verbs: ["get", "list", "watch"]
  - apiGroups: ["metrics.k8s.io"]
    resources: ["pods", "nodes"]
    verbs: ["get", "list"]
```

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: cluster-monitoring-binding
subjects:
  - kind: ServiceAccount
    name: monitoring-sa
    namespace: monitoring-ns
roleRef:
  kind: ClusterRole
  name: cluster-monitoring-role
  apiGroup: rbac.authorization.k8s.io
```

```bash
kubectl apply -f clusterrole-monitoring.yaml
kubectl apply -f clusterrolebinding-monitoring.yaml
kubectl get roles,rolebindings -n payment-ns
kubectl get clusterroles,clusterrolebindings | grep -v system
```

Sirf padhna, par har jagah. `secrets` jaan boojh kar nahi diya!

**RBAC ke chhe niyam:**

1. `default` ServiceAccount use mat karo.
2. Token auto-mount band.
3. Role pehle, ClusterRole majboori mein.
4. `*` kabhi nahi.
5. Audit karte raho: `can-i`, `rbac-lookup`, `KubiScan`.
6. Padhne aur likhne ke roles alag.

### 6. NetworkPolicy: Andar ke darwaze

> 🖥️ **Screen:** [39-policy-check.gif](../images/39-policy-check.gif)

Default: payment Pod, shipment ka Pod, sab ek doosre tak. Basics lesson 39 mein ho chuke hain. Yahan production wala set.

**CNI check:** Calico, Cilium haan. Flannel nahi. GKE, AKS par supported. EKS ka VPC CNI bhi karta hai, par feature **on** karna padta hai, docs dekho.

```bash
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.25.0/manifests/calico.yaml
kubectl get pods -n kube-system | grep calico
```

`v3.25.0` purana hai, current version lo. ⚠️ Jis cluster mein pehle se CNI hai, wahan ye mat chalana.

**Step 1, sab band:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: payment-ns
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
```

```bash
kubectl apply -f networkpolicy-default-deny.yaml
kubectl exec -it <pod-name> -n payment-ns -- curl http://shipment-svc.shipment-ns
```

Yahan atak jayega. DNS bhi band hai, isliye error naam na milne ka bhi ho sakta hai.

**Step 2, database sirf payments ke liye:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-payments-to-db
  namespace: payment-ns
spec:
  podSelector:
    matchLabels:
      app: database
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: payments
    ports:
    - protocol: TCP
      port: 5432
```

**Step 3, DNS:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: payment-ns
spec:
  podSelector: {}
  policyTypes:
  - Egress
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
    ports:
    - protocol: UDP
      port: 53
    - protocol: TCP
      port: 53
```

**Step 4, bahar jaane par nazar:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: payments-restrict-egress
  namespace: payment-ns
spec:
  podSelector:
    matchLabels:
      app: payments
  policyTypes:
  - Egress
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
    ports:
    - protocol: UDP
      port: 53
  - to:
    - podSelector:
        matchLabels:
          app: database
    ports:
    - protocol: TCP
      port: 5432
  - to:
    - ipBlock:
        cidr: 203.0.113.0/24
    ports:
    - protocol: TCP
      port: 443
```

DNS, apna database, aur payment gateway. Bas teen. Hacker data churakar apne server par bhejna chahe? Raasta hi nahi!

```bash
kubectl apply -f networkpolicy-default-deny.yaml
kubectl apply -f networkpolicy-allow-payments-to-db.yaml
kubectl apply -f networkpolicy-allow-dns.yaml
kubectl apply -f networkpolicy-restrict-egress.yaml

kubectl get networkpolicies -n payment-ns
kubectl describe networkpolicy default-deny-all -n payment-ns
```

> 🎤 **Cue:** Note ki list mein `networkpolicy-restrict-egress.yaml` chhoot gayi hai. Uske bina payments database tak nahi pahunchega, kyunki deny-all ne uska egress bhi band kiya hai!

## 💻 Practical / Terminal Touch

```bash
minikube start -p qila --cni calico
kubectl create ns payment-ns
kubectl create ns shipment-ns
kubectl run db --image=nginx --labels=app=database -n payment-ns --port=80 --expose
kubectl wait --for=condition=Ready pod/db -n payment-ns --timeout=120s

kubectl run hacker --image=busybox:1.36 -n shipment-ns --rm -it --restart=Never -- wget -qO- -T 3 http://db.payment-ns
kubectl apply -f networkpolicy-default-deny.yaml
kubectl run hacker --image=busybox:1.36 -n shipment-ns --rm -it --restart=Never -- wget -qO- -T 3 http://db.payment-ns
```

Expected result: pehle hacker ko nginx page mil gaya, doosre namespace se! Policy ke baad `download timed out`. Cluster rakho, Part 2 mein kaam aayega. Band karna ho toh `minikube delete -p qila`.

## 🎯 Summary & Outro

Quick recap question: namespace akela security deta hai? Type in the chat!

> 🎤 **Cue:** Answer: nahi, RBAC aur NetworkPolicy ke saath.

Aaj humne namespaces, quota, LimitRange, RBAC aur NetworkPolicy ki production setup cover kar liya hai.

**Hacker ka ghus jaana haadsa hai. Uska poore ghar mein ghoomna hamari galti.**

Part 2 mein: gate ka inspector Kyverno, tijori, aur secure pipeline. Milte hain!
