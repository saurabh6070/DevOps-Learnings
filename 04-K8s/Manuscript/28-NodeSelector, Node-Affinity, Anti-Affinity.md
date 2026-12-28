# 🎬 nodeSelector, Node Affinity aur Pod Anti-Affinity — Manuscript

> **Source:** [28-NodeSelector, Node-Affinity, Anti-Affinity.md](<../28-NodeSelector, Node-Affinity, Anti-Affinity.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. IRCTC par ticket book karte waqt aap likhte ho: "Lower berth **preferred**." Mil gayi toh achha, nahi mili toh bhi safar hoga. Par "Only AC coach"? Wo pakki shart hai!

Kubernetes mein bhi Pod apni seat ke liye preference ya shart de sakta hai. Aaj wahi seekhenge.

## 💡 Core Concept (What)

Railway wali analogy chalate hain:

- **Node** ek coach hai, us par **labels** lage hain: AC, sleeper.
- **nodeSelector:** "Sirf AC coach."
- **Node Affinity:** "AC ya chair car chalega, window ho toh behtar."
- **Pod Affinity:** "Mere dost ke paas baithna hai."
- **Pod Anti-Affinity:** "Us bandhe se door!"

## 🤔 Why

- Database ko SSD wala node chahiye.
- App aur cache paas honge toh fast.
- Teen replicas ek hi node par? Node gira, sab gaya. Alag rakho!

## 🧬 Variations: Hard aur Soft

- **Hard, `required`:** shart. Match nahi toh Pod **Pending**.
- **Soft, `preferred`:** pasand. Match nahi toh kahin aur chala jayega.

nodeSelector sirf hard hota hai. Baaki teeno mein dono.

## 🏗️ Architecture / Deep Dive

### 1. Pehle labels lagao

```bash
kubectl label nodes node-1 disktype=ssd
kubectl label nodes node-2 environment=production
kubectl get nodes --show-labels
```

Label hi nahi toh rule kis par chalega? Kai labels pehle se hote hain, jaise `kubernetes.io/hostname`, aur cloud par zone bhi.

### 2. nodeSelector: Simple shart

> 🖥️ **Screen:** [28-node-selection.gif](../images/28-node-selection.gif)

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx-ssd
spec:
  containers:
  - name: nginx
    image: nginx
  nodeSelector:
    disktype: ssd
```

Do line, kaam khatam. Fayda: likhna aasaan. Kami: "ya" nahi bol sakte, "ye nahi" nahi bol sakte, aur soft nahi hai.

### 3. Node Affinity: Samajhdaar shart

Naam lamba hai, darna mat. Tod kar padho:

`requiredDuringScheduling` + `IgnoredDuringExecution`

Matlab: seat dete waqt shart **pakki**. Par Pod chalne laga, aur baad mein node ka label badla, toh use **uthaya nahi jayega**.

**Hard rule:**

```yaml
spec:
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
        - matchExpressions:
          - key: disktype
            operator: In
            values:
            - ssd
            - nvme
```

SSD **ya** NVMe. Yahi "ya" nodeSelector mein nahi tha.

Interview trap: `nodeSelectorTerms` mein kai terms, toh **koi ek** match kare. Ek hi term ke andar kai expressions, toh **sab** match karein.

**Soft rule:**

```yaml
spec:
  affinity:
    nodeAffinity:
      preferredDuringSchedulingIgnoredDuringExecution:
      - weight: 80
        preference:
          matchExpressions:
          - key: environment
            operator: In
            values:
            - production
```

`weight` 1 se 100. Kai pasand hain toh zyada weight wali zyada maayne rakhti hai. Aur dhyan do: yahan `preference` hai, `nodeSelectorTerms` nahi.

**Operators:**

- `In`: list mein ho.
- `NotIn`: list mein na ho.
- `Exists`: key ho, value kuch bhi.
- `DoesNotExist`: key hi na ho.
- `Gt` aur `Lt`: number bada ya chhota. Ye do sirf node ke rules mein.

### 4. Pod Affinity: Dost ke paas

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web-app
spec:
  affinity:
    podAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
      - labelSelector:
          matchExpressions:
          - key: app
            operator: In
            values:
            - cache
        topologyKey: kubernetes.io/hostname
  containers:
  - name: web-app
    image: nginx
```

Yahan node ka label nahi, **doosre Pod** ka label dekha ja raha hai: `app=cache`.

`topologyKey` batata hai "paas" ka matlab kya:

- `kubernetes.io/hostname`: same node, ek hi coach.
- `topology.kubernetes.io/zone`: same zone, ek hi train.

Cache Pod maujood hi nahi? Toh hard rule mein web-app Pending.

### 5. Pod Anti-Affinity: Door door baitho

> 🖥️ **Screen:** [28-pod-anti-affinity.png](../images/28-pod-anti-affinity.png)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - web-app
            topologyKey: kubernetes.io/hostname
      containers:
      - name: web-app
        image: nginx
```

Pod khud apne hi label se door bhaag raha hai. Smart! Isse ek node par ek hi replica.

🗣️ 3 replicas, hard anti-affinity, par worker nodes sirf 2. Kya hoga? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: do Running, teesra Pending.

⚠️ Aur ek trap: 3 replicas, 3 nodes, sab bhare. Rolling update mein naya Pod kahan jayega? Kahin nahi, update atak jayega! `maxUnavailable: 1` aur `maxSurge: 0` rakho, ya soft rule use karo.

**Soft version:**

```yaml
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - web-app
              topologyKey: topology.kubernetes.io/zone
```

Alag zones mein baithne ki koshish, par majboori ho toh saath bhi. Dhyan: soft mein `podAffinityTerm` ka ek extra level aata hai.

### 6. Cheat sheet

> 🖥️ **Screen:** table dikhao

- nodeSelector: `spec.nodeSelector`, node labels, sirf hard.
- Node Affinity: `spec.affinity.nodeAffinity`, node labels, dono.
- Pod Affinity: `spec.affinity.podAffinity`, Pod labels, dono.
- Pod Anti-Affinity: `spec.affinity.podAntiAffinity`, Pod labels, dono.

### 7. Commands

```bash
kubectl label nodes <node-name> key=value
kubectl label nodes <node-name> key-
kubectl get nodes --show-labels
kubectl describe pod <pod-name>
kubectl get events --field-selector involvedObject.name=<pod-name>
```

`key-`, minus ke saath, label hatata hai. Aur aakhri do Pending ka raaz kholte hain.

### 8. Best practices

- Jab tak majboori na ho, `preferred`.
- Replicas ko anti-affinity se phailao.
- Simple match se aage, node affinity.
- Chhote cluster mein hard anti-affinity soch kar.
- Hamesha `describe pod` se verify.

Naye designs mein replicas phailane ke liye `topologySpreadConstraints` bhi dekho, wo barabar baantne ke liye bana hai.

## 💻 Practical / Terminal Touch

```bash
# 1. Bina label wala rule
kubectl run nginx-ssd --image=nginx --overrides='{"spec":{"nodeSelector":{"disktype":"ssd"}}}'
kubectl get pod nginx-ssd
kubectl describe pod nginx-ssd | tail -5

# 2. Kisi ek node par label lagao
kubectl label nodes <node-name> disktype=ssd
kubectl get pod nginx-ssd -o wide -w      # Ctrl+C se bahar

# 3. Safai
kubectl delete pod nginx-ssd
kubectl label nodes <node-name> disktype-
```

Expected result: pehle `Pending`, events mein "didn't match Pod's node affinity/selector". Label lagte hi Pod usi node par Running. Seat confirm!

## 🎯 Summary & Outro

Quick recap question: Pod chal raha hai, aapne node ka label hata diya. Pod hatega? Type in the chat!

> 🎤 **Cue:** Answer: nahi, IgnoredDuringExecution.

Aaj humne nodeSelector, node affinity, pod affinity aur anti-affinity cover kar liya hai.

**Saare ande ek tokri mein mat rakho, aur saare Pods ek node par.**

Ye toh Pod ki pasand thi. Agle video mein node ki pasand: Taints aur Tolerations. Milte hain!
