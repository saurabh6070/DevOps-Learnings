# 🎬 Init Containers, Sidecars aur Images — Manuscript

> **Source:** [10-Containers-and-Images.md](../10-Containers-and-Images.md)
> **Pehle dekho:** [Part 1](01-Introduction-Part-1.md) (Pod, lifecycle, CRI) aur [Part 2](01-Introduction-Part-2.md) (image pull policy). Aaj ka focus init containers aur sidecars par hai.

## 🎬 Hook

Hey everyone! Welcome to my channel. Zomato par order kiya aur delivery partner restaurant pahunch gaya, par khaana abhi bana hi nahi. Kya karega? Wait karega.

Apps ke saath bhi yahi hota hai. App start ho gayi, par database abhi ready nahi. App crash! Phir restart, phir crash. Iska elegant solution Kubernetes mein pehle se hai: **init containers**.

## 💡 Core Concept (What)

Aaj ki analogy: **ek theatre show**.

- **Pod** stage hai.
- **Init containers** backstage crew hai. Set lagaya, light check ki, aur chale gaye.
- **Main container** hero hai. Show khatam hone tak stage par.
- **Sidecar** sound engineer hai. Hero ke saath saath poora show kaam karta hai.

Bas. Init container ka kaam **khatam** hota hai, sidecar ka kaam **chalta rehta** hai.

## 🤔 Why

- Setup ka code main image mein bharne ki zaroorat nahi, image chhoti aur saaf rehti hai.
- Database ready hone se pehle app start hi nahi hogi.
- Logging ya proxy app ka code badle bina jud jaata hai.

## 🧬 Variations: Pod mein teen tarah ke containers

- **Main container:** aapki app.
- **Init container:** pehle chalta hai, kaam poora karke exit.
- **Sidecar:** saath mein chalta hai, jaise log collector ya Envoy proxy.

## 🏗️ Architecture / Deep Dive

### 1. Containers ka fast revision

> 🎤 **Cue:** Ye 60 second mein niptao, detail Part 1 mein hai.

Container mein app ka code, runtime, libraries aur config ek saath pack hote hain. Paanch fayde: portability, isolation, efficiency, fast startup, immutability.

Aur Kubernetes mein container hamesha **Pod** ke andar hota hai. Ek Pod ke containers same network share karte hain, isliye `localhost` par baat. Same volumes share kar sakte hain. Aur hamesha same node par rehte hain.

> 🖥️ **Screen:** [10-pod-shared-resources.png](../images/10-pod-shared-resources.png)

Lifecycle ke chhe stages: image pull, init containers, container start, probes, running, termination. Restart policies teen: `Always`, `OnFailure`, `Never`. Aur probes teen: liveness restart karta hai, readiness traffic rokta hai, startup baaki dono ko hold karta hai.

Runtime **CRI** socket ke through judta hai:

```text
kubectl → kube-apiserver → kubelet → CRI → containerd → container
```

Isliye containerd ho, gVisor ho ya Kata Containers, Kubernetes ka code same rehta hai.

### 2. Init container: Backstage crew

Do classic use cases:

- Repository se code ya binary laana, sirf ek baar.
- Kisi service ya database ke aane ka wait karna.

> 🖥️ **Screen:** [10-init-containers.gif](../images/10-init-containers.gif)

Rules bohot simple hain:

1. Init containers `initContainers` section mein likhte hain.
2. Ek ke baad ek chalte hain, usi order mein jisme likhe hain.
3. Har ek ko **successfully** khatam hona zaroori hai.
4. Sab ho gaye, tab main containers start hote hain.
5. Koi fail hua toh kubelet use phir se chalata hai, jab tak pass na ho. Agar Pod ka `restartPolicy: Never` hai, toh dobara nahi chalega, Pod seedha Failed.

Kaam ke baad init container `terminated` state mein chala jaata hai. Isliye `READY` column mein `1/1` dikhega, ginti mein init containers nahi aate.

### 3. YAML dekhte hain

> 🖥️ **Screen:** ye YAML dikhao, `initContainers` ko highlight karo

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: myapp-pod
  labels:
    app: myapp
spec:
  containers:
  - name: myapp-container
    image: busybox:1.28
    command: ['sh', '-c', 'echo The app is running! && sleep 3600']
  initContainers:
  - name: init-myservice
    image: busybox:1.28
    command: ['sh', '-c', 'until nslookup myservice; do echo waiting for myservice; sleep 2; done;']
  - name: init-mydb
    image: busybox:1.28
    command: ['sh', '-c', 'until nslookup mydb; do echo waiting for mydb; sleep 2; done;']
```

File mein `containers` pehle likha hai, par chalega `initContainers` pehle. Likhne ka order yahan matter nahi karta.

`until nslookup myservice` ka matlab: jab tak `myservice` ka naam DNS mein na mile, do second ruko aur phir try karo. Mil gaya toh loop khatam, container khatam. Phir `init-mydb` ki baari. Phir app.

Ek baat pro level ki: DNS naam milne ka matlab sirf ye hai ki Service object ban gaya. Database sach mein connection le raha hai, ye guarantee nahi. Asli project mein port ya health check karo.

🗣️ Do init containers hain, pehla atak gaya. Kya doosra chalega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi. Pehla poora hoga tabhi doosra.

### 4. Sidecar: Poora show saath

```yaml
spec:
  containers:
  - name: app
    image: my-app:1.0
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  - name: log-shipper
    image: fluentd:latest
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  volumes:
  - name: logs
    emptyDir: {}
```

App logs likhti hai, log-shipper wahi folder padhkar aage bhejta hai. Dono mein **same volume mount** hona zaroori hai. Note ke example mein app wala mount missing hai, usse log-shipper ko khaali folder milega.

Ek container crash hua toh kya poora Pod restart hoga? Nahi. Sirf wahi container restart hota hai. Par Pod `READY 1/2` dikhega, aur Service usko traffic bhejna band kar degi.

Naye Kubernetes mein ek aur improvement hai: native sidecar. Init container mein `restartPolicy: Always` likho, toh wo main app se pehle start hota hai aur saath chalta rehta hai. Use karne se pehle apne version ke docs dekh lena.

### 5. Images: Paanch line ka revision

- **Pull policy:** `Always`, `IfNotPresent`, `Never`.
- **Tag** badal sakta hai: `nginx:1.21`. **Digest** nahi badalta: `nginx@sha256:abc123...`.
- Tag nahi likha? Toh `:latest`, aur policy `Always`.
- Tag aur digest dono likhe? Digest jeetta hai.
- Production mein `:latest` nahi. Fixed tag ya digest. Stable app par `IfNotPresent`.

## 💻 Practical / Terminal Touch

Upar wala YAML `init-demo.yaml` mein save karo aur maza dekho:

```bash
# 1. Pod banao
kubectl apply -f init-demo.yaml
kubectl get pod myapp-pod

# 2. Pehle init container ke logs
kubectl logs myapp-pod -c init-myservice

# 3. Ab dono Services banao
kubectl create service clusterip myservice --tcp=80:80
kubectl create service clusterip mydb --tcp=3306:3306

# 4. Live dekho, Ctrl+C se bahar
kubectl get pod myapp-pod -w

# 5. Safai
kubectl delete -f init-demo.yaml
kubectl delete svc myservice mydb
```

Expected result: step 1 mein status `Init:0/2`. Logs mein "waiting for myservice". Services bante hi `Init:1/2`, phir `PodInitializing`, phir `Running`. Theatre ka parda khul gaya!

## 🎯 Summary & Outro

Quick recap question: `Init:1/2` ka kya matlab hai? Comment karo.

> 🎤 **Cue:** Answer: do mein se ek init container poora ho chuka hai.

Aaj humne init containers, sidecars aur images ke rules cover kar liya hai.

**Accha show stage par nahi, backstage mein jeeta jaata hai.**

Agle video mein probes: Kubernetes ko kaise pata chalta hai ki aapki app zinda hai? Like, subscribe, milte hain!
