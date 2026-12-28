# 🎬 ResourceQuota: Har Team ka Budget — Manuscript

> **Source:** [25-Resource-Quotas.md](../25-Resource-Quotas.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Ghar mein ek hi WiFi hai, aur chhota bhai 4K mein game download kar raha hai. Aapki meeting atak gayi. "Arre bandwidth chhod!"

Office ke shared cluster mein bhi yahi hota hai. Ek team ne galti se 500 Pods chala diye, aur payment team ke Pods ko jagah nahi mili. Ise **noisy neighbour** kehte hain. Ilaaj: **ResourceQuota**.

## 💡 Core Concept (What)

ResourceQuota ek **namespace** ke **total** kharche par limit lagata hai.

Aaj ki analogy: **family budget**.

- **ResourceQuota:** poore ghar ka mahine ka budget.
- **LimitRange:** har bachche ki pocket money ka rule.

> 🖥️ **Screen:** [25-quota-vs-limitrange.png](../images/25-quota-vs-limitrange.png)

Quota ek Pod ko nahi, **sabke jod** ko dekhta hai.

## 🤔 Why

- Ek team poora cluster na kha jaaye.
- Koi hazaaron Services ya PVC na bana de.
- Sabko barabar hissa.
- Ek namespace ki galti usi namespace tak rahe.

## 🧬 Variations: Kya kya limit ho sakta hai?

- **Compute:** `requests.cpu`, `limits.cpu`, `requests.memory`, `limits.memory`.
- **Storage:** `requests.storage`, `persistentvolumeclaims`, aur StorageClass ke hisaab se.
- **Object ki ginti:** `pods`, `services`, `configmaps`, `secrets`, `replicationcontrollers`, `services.loadbalancers`, `services.nodeports`.
- **Extended:** `requests.nvidia.com/gpu`, yaani GPU bhi!

## 🏗️ Architecture / Deep Dive

### 1. Gate par check kaise hota hai?

> 🖥️ **Screen:** [25-quota-enforcement.gif](../images/25-quota-enforcement.gif)

Aapne Pod banaya. API server ka **admission controller** poochta hai, "Ise allow kiya toh budget paar toh nahi?" Nahi, toh Pod bana aur `used` badh gaya. Haan, toh seedha reject:

```text
Error from server (Forbidden): pods "myapp" is forbidden: exceeded quota:
compute-quota, requested: limits.cpu=500m, used: limits.cpu=2, limited: limits.cpu=2
```

Error khud sab bata raha hai: maanga 500m, use ho raha hai 2, limit hai 2.

⚠️ Do traps:

- Deployment banaoge toh Deployment ban jayega, error nahi dikhega! Pods nahi banenge. Wajah **ReplicaSet** ke events mein milegi.
- Quota lagane se **purane** Pods band nahi hote. Rule sirf naye par.

### 2. Compute quota

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: compute-quota
  namespace: dev
spec:
  hard:
    requests.cpu: "4"
    requests.memory: 8Gi
    limits.cpu: "8"
    limits.memory: 16Gi
```

`hard` matlab pakki deewar. `dev` ke saare Pods milakar 4 CPU se zyada request nahi kar sakte.

```bash
kubectl apply -f compute-quota.yaml
kubectl describe resourcequota compute-quota -n dev
```

### 3. Ginti ka quota

```yaml
spec:
  hard:
    pods: "10"
    services: "5"
    services.loadbalancers: "2"
    services.nodeports: "0"
    configmaps: "10"
    secrets: "10"
    persistentvolumeclaims: "4"
    replicationcontrollers: "5"
```

LoadBalancer par limit kyun? Cloud mein har ek ka bill hai!

Aur ek chhupa hua trap: `services.nodeports: "0"` NodePort band karta hai. Par normal LoadBalancer Service bhi andar se NodePort leti hai! Toh `loadbalancers: "2"` likhne ke baad bhi wo reject ho jayegi. LoadBalancer chahiye toh nodeports ko 0 mat rakho, ya Service mein `allocateLoadBalancerNodePorts: false` do, agar aapka cloud support karta hai.

### 4. "Mera Pod reject kyun hua?"

Compute quota wale namespace mein ye Pod daalo:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: no-limit-pod
  namespace: dev
spec:
  containers:
  - name: nginx
    image: nginx
```

Reject! Kyunki budget wale ghar mein bina bill ke kharcha nahi chalta. Sahi version:

```yaml
    resources:
      requests:
        cpu: "250m"
        memory: "256Mi"
      limits:
        cpu: "500m"
        memory: "512Mi"
```

🗣️ Quota sirf `pods: "10"` ka hai, CPU ka nahi. Kya bina requests wala Pod chalega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: haan. Requests tabhi zaroori hain jab quota compute par ho.

### 5. Storage quota

```yaml
spec:
  hard:
    requests.storage: 50Gi
    persistentvolumeclaims: "10"
    gold.storageclass.storage.k8s.io/requests.storage: 20Gi
    gold.storageclass.storage.k8s.io/persistentvolumeclaims: "4"
    bronze.storageclass.storage.k8s.io/requests.storage: 30Gi
```

Format: `<storage-class-name>.storageclass.storage.k8s.io/<resource>`. Mehngi gold SSD sirf 20Gi, sasti bronze 30Gi. Aur sab milakar 50Gi.

### 6. Scopes: Budget sirf kuch logon par

- `Terminating`: jin Pods mein `activeDeadlineSeconds` hai. Dhyan do, "delete ho raha hai" matlab nahi hai!
- `NotTerminating`: jinme ye nahi hai.
- `BestEffort`: jinme koi request ya limit nahi.
- `NotBestEffort`: jinme kuch toh hai.
- `PriorityClass`: khaas priority wale.
- `CrossNamespacePodAffinity`: jo doosre namespace ke Pods dekhkar apni jagah chunte hain.

**BestEffort par lagaam:**

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: besteffort-quota
  namespace: dev
spec:
  scopes:
  - BestEffort
  hard:
    pods: "5"
```

Bina settings wale Pods, zyada se zyada 5. BestEffort scope mein sirf `pods` ginte hain, kyunki unki CPU ya memory likhi hi nahi hoti.

**NotBestEffort:**

```yaml
spec:
  scopes:
  - NotBestEffort
  hard:
    pods: "20"
    requests.cpu: "10"
    requests.memory: 20Gi
    limits.cpu: "20"
    limits.memory: 40Gi
```

### 7. Priority ke hisaab se: VIP queue

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: high-priority-quota
  namespace: prod
spec:
  hard:
    pods: "10"
    requests.cpu: "10"
    requests.memory: 20Gi
    limits.cpu: "20"
    limits.memory: 40Gi
  scopeSelector:
    matchExpressions:
    - operator: In
      scopeName: PriorityClass
      values: ["high-priority"]
```

Aur `low-priority-quota` mein wahi structure, par chhota budget: 5 Pods, 2 CPU, 4Gi, aur value `low-priority`. Batch jobs seema mein, critical apps ke liye jagah.

`high-priority` naam ki PriorityClass pehle se cluster mein honi chahiye. Aur yaad rakho, quota jagah **reserve** nahi karta, sirf upar ki limit lagata hai.

### 8. GPU quota

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: gpu-quota
  namespace: ml-team
spec:
  hard:
    requests.nvidia.com/gpu: "4"
```

GPU sabse mehnga hai, sabse pehle isi par lagao. Note mein `limits.nvidia.com/gpu` bhi likha hai, par extended resources ke liye quota mein sirf `requests.` chalta hai. GPU mein request aur limit waise bhi barabar hoti hain.

### 9. Kai quotas ek saath

`prod` mein teen alag objects: `compute-resources` CPU aur memory ke liye, `object-counts` ginti ke liye, aur `terminating-quota` time limit wale Pods ke liye.

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: terminating-quota
  namespace: prod
spec:
  scopes:
  - Terminating
  hard:
    pods: "10"
    requests.cpu: "5"
```

Note kehta hai values "sum" hoti hain. Asal mein jod nahi hota: naye Pod ko **har** quota pass karna hota hai. Do quotas mein `pods: 10` aur `pods: 5` hai? Toh asli limit 5.

### 10. Best combo: Quota + LimitRange

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: team-alpha
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-alpha-quota
  namespace: team-alpha
spec:
  hard:
    requests.cpu: "10"
    requests.memory: 20Gi
    limits.cpu: "20"
    limits.memory: 40Gi
    pods: "30"
    services: "10"
    persistentvolumeclaims: "10"
    requests.storage: 100Gi
---
apiVersion: v1
kind: LimitRange
metadata:
  name: team-alpha-limits
  namespace: team-alpha
spec:
  limits:
  - type: Container
    default:
      cpu: "500m"
      memory: "512Mi"
    defaultRequest:
      cpu: "250m"
      memory: "256Mi"
    max:
      cpu: "2"
      memory: "2Gi"
    min:
      cpu: "100m"
      memory: "128Mi"
```

Developer requests likhna bhool gaya? LimitRange chupke se default bhar dega. Phir quota total check karega. Pod reject nahi hua, budget bhi safe. Developer khush, admin bhi khush!

`default` matlab default **limit**, `defaultRequest` matlab default request.

### 11. Status aur commands

```bash
kubectl get resourcequota -n dev
kubectl describe resourcequota compute-quota -n dev
kubectl apply -f quota.yaml
kubectl explain resourcequota.spec

# ⚠️ Quota hatega, limit khatam
kubectl delete resourcequota <name> -n <ns>
```

```text
Resource         Used   Hard
limits.cpu       1500m  8
limits.memory    2Gi    16Gi
requests.cpu     750m   4
requests.memory  1Gi    8Gi
```

Left mein kharch, right mein budget. Simple.

### 12. Saat best practices

1. Quota ke saath LimitRange hamesha.
2. Compute, storage aur ginti ke alag quota objects.
3. Critical kaam ke liye PriorityClass scope.
4. Usage par nazar rakho, limit aane se pehle.
5. Dheela shuru karo, phir kaso. Pehle hi din production mat rok dena!
6. Har team ka apna namespace.
7. Yaad rahe, ek Pod ki limit LimitRange ka kaam hai, quota ka nahi.

## 💻 Practical / Terminal Touch

```bash
kubectl create namespace budget
kubectl create quota chhota --hard=pods=2,requests.cpu=500m -n budget

# Bina request: reject
kubectl run p1 --image=nginx -n budget

# Deployment ka trap
kubectl create deployment web --image=nginx --replicas=3 -n budget
kubectl get deploy -n budget
kubectl describe rs -n budget | tail -5

# Theek karo
kubectl set resources deployment web --requests=cpu=100m -n budget
kubectl get pods -n budget
kubectl describe quota chhota -n budget

kubectl delete namespace budget
```

Expected result: `p1` ko Forbidden. Deployment ban jayega par Pods 0. Requests dene ke baad sirf 2 Pods chalenge, teesra nahi, kyunki `pods=2`. ⚠️ Namespace delete uske andar ka sab kuch hata deta hai.

## 🎯 Summary & Outro

Quick recap question: ek container ko 2 CPU se zyada na mile. ResourceQuota ya LimitRange? Type in the chat!

> 🎤 **Cue:** Answer: LimitRange.

Aaj humne ResourceQuota, scopes, priority, GPU quota aur LimitRange combo cover kar liya hai.

**Aazaadi tabhi tak achhi hai jab tak padosi ki neend na kharab ho.**

Agle video mein monitoring: kaun kitna CPU kha raha hai? Like, subscribe, milte hain!
