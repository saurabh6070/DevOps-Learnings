# 🎬 Pod Troubleshooting: Teen Mashhoor Bimaariyan — Manuscript

> **Source:** [47-Pod-Troubleshooting.md](../47-Pod-Troubleshooting.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Swiggy par order kiya. Teen cheezein galat ho sakti hain:

1. Rider hi nahi mila.
2. Rider restaurant pahuncha, dish hai hi nahi.
3. Khaana aaya, par har baar dabba khulte hi gir gaya.

Yahi Kubernetes ki teen mashhoor errors hain: **Pending, ImagePullBackOff, CrashLoopBackOff**. Aaj teeno ka ilaaj!

## 💡 Core Concept (What)

> 🖥️ **Screen:** [47-where-pods-fail.png](../images/47-where-pods-fail.png)

Pod ka safar: node mila, image aayi, container chala. Status batata hai **kis stage** par gaadi ruki.

- **Pending:** rider nahi mila, node nahi mila.
- **ImagePullBackOff:** dish nahi mili, image nahi aayi.
- **CrashLoopBackOff:** aaya, par baar baar gir raha hai.

## 🤔 Why

- Naukri mein roz ka kaam yahi hai.
- Har interview mein "Pod Pending hai, kya karoge?"
- Status samajh aa gaya, toh aadha kaam ho gaya.

## 🧬 Variations: Kaunsa sabse pehle?

Status `BackOff` par khatam ho, matlab "main ruk ruk kar dobara try kar raha hoon". BackOff bimaari nahi, **intezaar** hai. Asli wajah Events ya logs mein hai.

## 🏗️ Architecture / Deep Dive

### 1. Hamesha yahan se shuru

```bash
kubectl get pods -n <namespace>
kubectl describe pod <pod-name> -n <namespace>
kubectl logs <pod-name> -n <namespace>
kubectl logs <pod-name> -n <namespace> --previous
```

- `get`: status kya hai?
- `describe`: neeche **Events** padho. 80 percent jawab wahin.
- `logs`: app khud kya bol rahi hai.
- `logs --previous`: jo container **mar gaya**, uske aakhri shabd.

Yaad rakho: Pending ya ImagePull mein logs nahi honge. Container chala hi nahi toh bolega kaun?

### 2. 🖼️ ImagePullBackOff

**Wajah:**

- Image hai hi nahi.
- Typo: `latst` instead of `latest`. Sabse common!
- Private registry, credentials nahi.
- Node registry tak pahunch nahi raha.
- Docker Hub rate limit.

**Jaanch:** `describe` ke Events mein message padho. `manifest unknown` matlab tag galat. `unauthorized` matlab login chahiye, ya image hai hi nahi.

```bash
docker pull <image-name>:<tag>
kubectl get secret <secret-name> -n <namespace>
```

Pehli apne laptop par. Node par docker aksar nahi hota, wahan `crictl pull`. Secret Pod wale **usi namespace** mein hona chahiye, aur Pod mein juda hua:

```yaml
spec:
  imagePullSecrets:
    - name: my-registry-secret
```

**Ilaaj:** naam ya tag theek karo, secret jodo, image push karo, ya network aur rate limit suljhao.

### 3. 🔁 CrashLoopBackOff

> 🖥️ **Screen:** [47-crashloop-backoff.gif](../images/47-crashloop-backoff.gif)

Container utha, gira. 10 second ruko. Utha, gira. 20 second. Phir 40, 80... zyada se zyada 5 minute.

**Wajah:**

- App ka bug ya galat config.
- **OOMKilled:** memory limit se zyada khaya.
- Galat command.
- Environment variable, ConfigMap ya Secret nahi.
- Liveness probe baar baar maar rahi hai.

```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name> --previous
```

`Last State` aur `Exit Code` dekho:

- **0:** kaam khatam karke chala gaya. Koi lambi chalne wali process nahi thi.
- **1:** app ka error, logs dekho.
- **137:** kisi ne maar diya. Aksar OOMKilled, `Reason` se pakka karo.

🗣️ Exit code 137, reason OOMKilled. CPU limit badhaoge ya memory? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: memory limit. Par memory leak ho toh limit badhana sirf maut ko taalna hai.

```yaml
resources:
  requests:
    memory: "128Mi"
    cpu: "250m"
  limits:
    memory: "256Mi"
    cpu: "500m"
```

**Ilaaj:** memory limit sahi karo, bug theek karo, config jodo, aur probe ko saans lene do: `initialDelaySeconds`, `timeoutSeconds`, `failureThreshold`.

### 4. ⏳ Pending

API server ne maan liya, par abhi node nahi mila.

**Wajah:**

- Kisi node par jagah nahi, `FailedScheduling`.
- `nodeSelector`, affinity ya taint match nahi.
- PVC bound nahi.
- Saare nodes cordon hain, ya naya node aa raha hai.

```bash
kubectl describe pod <pod-name>
kubectl describe nodes
kubectl top nodes
kubectl get pvc -n <namespace>
```

`0/3 nodes are available: 3 Insufficient cpu`. Scheduler ne khud wajah likh di!

Trap: `kubectl top` mein CPU khaali dikhta hai, phir bhi Pending? Kyunki scheduler **requests** ginta hai, asli usage nahi. `describe nodes` mein `Allocated resources` dekho.

**Ilaaj:** requests ghatao ya node badhao, labels aur tolerations theek karo, PVC theek karo, uncordon karo.

### 5. Ek nazar mein

> 🖥️ **Screen:** note ki quick reference table

- ImagePull: naam ya registry.
- CrashLoop: app ya memory.
- Pending: jagah ya rules.

## 💻 Practical / Terminal Touch

Teeno bimaariyan khud banao!

```bash
kubectl run pull --image=nginx:latst
kubectl run crash --image=busybox:1.36 -- sh -c "echo Config nahi mila; exit 1"
kubectl run pend --image=nginx --overrides='{"spec":{"nodeSelector":{"disk":"chaand"}}}'

kubectl get pods
kubectl describe pod pull | tail -5
kubectl logs crash --previous
kubectl describe pod pend | tail -3

kubectl delete pod pull crash pend
```

Expected result: ek `ImagePullBackOff` ya `ErrImagePull`, ek `CrashLoopBackOff`, ek `Pending`. Aur logs mein "Config nahi mila". Ek minute do, crash wale ko do teen baar girna hai.

## 🎯 Summary & Outro

Quick recap question: mare hue container ke logs kaise dekhte hain? Type in the chat!

> 🎤 **Cue:** Answer: `kubectl logs <pod> --previous`.

Aaj humne Pending, ImagePullBackOff aur CrashLoopBackOff, wajah se ilaaj tak, cover kar liya hai.

**Beginner error dekh kar Google karta hai. Engineer pehle `describe` karta hai.**

Kabhi bimaar Pod nahi, poora node hota hai. Agla video wahi. Milte hain!
