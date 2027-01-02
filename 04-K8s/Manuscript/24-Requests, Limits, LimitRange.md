# 🎬 Requests, Limits aur LimitRange — Manuscript

> **Source:** [24-Requests, Limits, LimitRange.md](<../24-Requests, Limits, LimitRange.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Shaadi ke buffet mein ek uncle poora paneer apni plate mein daal lete hain. Peeche line mein khade logon ke liye sirf gravy! 😄

Kubernetes node bhi ek buffet hai. CPU aur memory limited hai. Agar aapne rules nahi lagaye, toh ek Pod "uncle" ban jayega. Rules ke naam: **requests** aur **limits**.

## 💡 Core Concept (What)

Buffet wali analogy ko pakde rakho:

- **Request:** aapke naam ki pakki plate. Itna toh milega hi.
- **Limit:** isse zyada plate nahi bhar sakte.
- **LimitRange:** shaadi ghar ka default rule, unke liye jinhone kuch bola hi nahi.

> 🖥️ **Screen:** [24-requests-limits-flow.gif](../images/24-requests-limits-flow.gif)

Sabse important line: **request se faisla hota hai ki Pod kahan jayega. Limit se faisla hota hai ki wahan jaakar kitna khayega.**

## 🤔 Why

- Bina request ke scheduler andaze se node chunta hai.
- Bina limit ke ek memory leak poore node ko hila sakta hai.
- HPA aur quota, dono requests par depend karte hain.
- Sahi numbers matlab kam cloud bill.

## 🧬 Variations: Limit cross kari toh?

- **CPU:** throttle. Gaadi slow hogi, band nahi.
- **Memory:** `OOMKilled`. Seedha out! Phir restartPolicy ke hisaab se restart.

Kyun alag? CPU ko dheere de sakte ho. Memory ek baar de di, toh wapas maang nahi sakte.

## 🏗️ Architecture / Deep Dive

### 1. YAML

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: webapp-color
spec:
  containers:
    - name: webapp-color
      image: kodekloud/webapp-color
      resources:
        requests:
          memory: "1Gi"
          cpu: "1"
        limits:
          memory: "2Gi"
          cpu: "2"
```

`resources` har **container** ke andar hota hai. Pod ka total uske containers ka jod hai.

Scheduler sirf request dekhta hai, asli usage nahi! Node 10% busy hai par requests se bhara hai? Naya Pod Pending rahega.

### 2. CPU ki ginti

`1` CPU matlab `1000m`, yaani millicores. `0.5` matlab `500m`. `0.1` matlab `100m`.

Note kehta hai minimum `100m` hai. Asal mein `1m` tak likh sakte ho. `100m` ek achha shuruaati number hai, limit nahi.

### 3. Memory ki ginti

> 🖥️ **Screen:** units ki table

- `1G`, `1M`, `1K`: hazaar wale. 1 Gigabyte matlab 1,000,000,000 bytes.
- `1Gi`, `1Mi`, `1Ki`: 1024 wale. 1 Gibibyte matlab 1,073,741,824 bytes.

`256Mi` matlab 268,435,456 bytes, lagbhag 268M. Yaani `256M` aur `256Mi` **same nahi** hain!

⚠️ Aur ek mazedaar trap: memory mein chhota `m` mat likhna. `256m` ka matlab milli-bytes, yaani ek byte se bhi kam!

### 4. Chaar cases

> 🖥️ **Screen:** chaaron cases ek ek karke

**Case 1: na request, na limit.** Uncle mode on. Ek Pod poora node kha sakta hai. Aur memory kam padi toh ye Pod sabse pehle nikaala jayega.

**Case 2: sirf limit.** Kubernetes khud request ko limit ke barabar kar deta hai.

**Case 3: dono.** Node khaali ho tab bhi limit se upar nahi.

**Case 4: request, bina limit.** Khaali ho toh zyada le lo, bheed ho toh apna hissa pakka.

Note case 4 ko best practice kehta hai. CPU ke liye bohot teams yahi maanti hain. Par **memory** ke liye nahi! CPU wapas liya ja sakta hai, memory nahi. Bina memory limit ke leak hua toh node par OOM aayega aur doosre Pods bhi mar sakte hain. Mera suggestion: memory ki limit hamesha lagao.

🗣️ Pod baar baar `OOMKilled` ho raha hai. Request badhaoge ya limit? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: limit, par pehle dekho ki memory leak toh nahi. Request bhi usage ke hisaab se theek karo.

### 5. LimitRange: Default rule

Har developer thodi yaad rakhega. LimitRange **namespace** level par lagta hai.

> 🖥️ **Screen:** [24-limitrange-defaults.gif](../images/24-limitrange-defaults.gif)

Pod aaya, resources nahi likhe. LimitRange ne khaali jagah bhari, min aur max check kiya, phir Pod bana.

```yaml
apiVersion: v1
kind: LimitRange
metadata:
  name: cpu-resource-constraint
  namespace: dev
spec:
  limits:
    - type: Container
      default:
        cpu: "500m"
      defaultRequest:
        cpu: "300m"
      max:
        cpu: "1"
      min:
        cpu: "100m"
```

- `default`: default **limit**. Naam confusing hai, dhyan se!
- `defaultRequest`: default request.
- `max`: limit isse upar nahi.
- `min`: request isse neeche nahi.

Memory ke liye wahi structure, naam `memory-resource-constraint`: default `512Mi`, defaultRequest `256Mi`, max `1Gi`, min `128Mi`.

⚠️ Ye sirf Pod **bante waqt** lagta hai. LimitRange badla, toh chalte hue Pods par koi asar nahi.

### 6. Chalte Pod ko edit karna

Pod mein sirf kuch hi fields badal sakte ho: container ka `image`, init container ka `image`, `activeDeadlineSeconds`, aur `tolerations` jo sirf **jod** sakte ho. Resources normal edit se nahi badalte.

**Raasta 1:**

```bash
kubectl edit pod webapp
# Save fail hoga, par aapki file /tmp mein bach jayegi
kubectl delete pod webapp
kubectl create -f /tmp/kubectl-edit-ccvrq.yaml
```

File ka naam aapke yahan alag hoga, error message mein likha aata hai.

**Raasta 2, zyada saaf:**

```bash
kubectl get pod webapp -o yaml > my-new-pod.yaml
vi my-new-pod.yaml
kubectl delete pod webapp
kubectl create -f my-new-pod.yaml
```

⚠️ Delete aur create ke beech app band rahegi. Aur CKA exam mein `kubectl replace --force -f file.yaml` time bachata hai.

**Raasta 3, asli zindagi:** Deployment use karo!

```bash
kubectl edit deployment my-deployment
```

Template badla, aur Deployment khud naye Pods laata hai, purane hatata hai, rolling update se.

> 🎤 **Cue:** Bonus: naye Kubernetes versions mein bina restart ke resources badalne ka feature aa gaya hai, `kubectl patch pod ... --subresource resize`. Bolo ki apne version ke docs mein status check karein.

## 💻 Practical / Terminal Touch

```bash
kubectl create namespace dev
kubectl apply -f limitrange-cpu.yaml

# Bina resources wala Pod
kubectl run test --image=nginx -n dev
kubectl get pod test -n dev -o jsonpath='{.spec.containers[0].resources}'

# Limit se zyada maango
kubectl run lalchi --image=nginx -n dev --overrides='{"spec":{"containers":[{"name":"lalchi","image":"nginx","resources":{"limits":{"cpu":"3"}}}]}}'

# Deployment mein change
kubectl create deployment web --image=nginx -n dev
kubectl set resources deployment web -n dev --requests=cpu=200m,memory=128Mi --limits=memory=256Mi
kubectl rollout status deployment/web -n dev

kubectl delete namespace dev
```

Expected result: `test` mein apne aap request 300m aur limit 500m. `lalchi` ko Forbidden, "maximum cpu usage per Container is 1". Uncle ko gate par hi rok diya!

## 🎯 Summary & Outro

Quick recap question: scheduler node chunte waqt request dekhta hai ya limit? Type in the chat!

> 🎤 **Cue:** Answer: request.

Aaj humne requests, limits, units, chaar cases, LimitRange aur Pod editing cover kar liya hai.

**Resources maangna sharam ki baat nahi. Bina bataye sab kha jaana hai.**

Ye limit ek container ki thi. Poori team ka budget kaise lagate hain? Agla video: ResourceQuota. Milte hain!
