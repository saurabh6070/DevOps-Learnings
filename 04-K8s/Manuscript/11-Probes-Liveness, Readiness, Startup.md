# 🎬 Liveness, Readiness aur Startup Probes — Manuscript

> **Source:** [11-Probes-Liveness, Readiness, Startup.md](<../11-Probes-Liveness, Readiness, Startup.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. BookMyShow khola, seat select ki, aur screen atak gayi. Loading, loading, loading. Server chal raha hai, process zinda hai, par app hang hai.

Monitoring bolti hai "Running". Customer bolta hai "Bakwaas app!" Dono mein se sahi kaun? Customer!

Toh Kubernetes ko asli haalat kaise pata chale? Uske liye hain **probes**.

## 💡 Core Concept (What)

Probe matlab health check. kubelet baar baar container se poochta hai, "Bhai, theek ho?"

Aaj ki analogy: **hospital ka duty doctor**.

- **Startup probe:** patient anaesthesia se bahar aaya? Tab tak koi doosra test nahi.
- **Liveness probe:** patient zinda hai? Response nahi, toh emergency, yaani restart.
- **Readiness probe:** patient visitors se mil sakta hai? Nahi, toh bahar board laga do: "Abhi mat aao."

## 🤔 Why

- Process chalna aur app ka kaam karna, do alag baatein hain.
- Deadlock mein phansi app khud nahi marti, use restart chahiye.
- Rolling update mein traffic sirf ready Pods par jana chahiye.
- Slow app ko start hone ka time milna chahiye.

## 🧬 Variations: Check karne ke tareeke

- **HTTP GET:** URL call karo. 200 se 399 tak ka status aaya toh pass.
- **TCP Socket:** port khula hai toh pass.
- **Exec command:** container ke andar command chalao. Exit code `0` toh pass.

Inke alawa gRPC probe bhi hota hai, gRPC apps ke liye. Ek probe mein inme se **sirf ek** tareeka likh sakte ho.

Aur paanch settings:

- `initialDelaySeconds`: pehle check se pehle kitna ruko.
- `periodSeconds`: kitni der mein ek baar.
- `timeoutSeconds`: jawab ke liye kitna wait.
- `failureThreshold`: lagataar kitne fail par action.
- `successThreshold`: kitne pass par wapas theek maano. Liveness aur startup mein ye 1 hi hona chahiye.

## 🏗️ Architecture / Deep Dive

### 1. Liveness probe: Zinda ho?

> 🖥️ **Screen:** [11-liveness-probe.gif](../images/11-liveness-probe.gif)

Fail hua toh container **restart**. Pod wahi rehta hai, container naya.

Simple HTTP example:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: basic-liveness-pod
spec:
  containers:
  - name: myapp
    image: nginx:latest
    ports:
    - containerPort: 80
    livenessProbe:
      httpGet:
        path: /
        port: 80
      initialDelaySeconds: 5
      periodSeconds: 10
```

5 second ruko, phir har 10 second mein `/` ko port 80 par call karo.

Ab thoda advanced, exec wala:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: advanced-liveness-pod
spec:
  containers:
  - name: myapp
    image: busybox:latest
    args:
    - /bin/sh
    - -c
    - "while true; do sleep 30; done"
    livenessProbe:
      exec:
        command:
        - sh
        - -c
        - |
          if [ -f /tmp/healthy ]; then
            exit 0
          else
            exit 1
          fi
      initialDelaySeconds: 10
      periodSeconds: 5
      timeoutSeconds: 2
      failureThreshold: 3
      successThreshold: 1
```

Ye check karta hai ki `/tmp/healthy` file hai ya nahi. Teen baar lagataar nahi mili, toh restart.

🗣️ Dhyan se dekho. Is container mein `/tmp/healthy` file banayi kisne? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: kisi ne nahi! Isliye ye Pod baar baar restart hoga. Ye demo hai ki liveness fail hone par kya hota hai.

⚠️ Ek badi galti mat karna: liveness probe mein database check mat daalna. Database down hua toh saare Pods restart hone lagenge, aur ek problem ki das ban jayengi.

### 2. Readiness probe: Customers ke liye ready ho?

> 🖥️ **Screen:** [11-readiness-probe.gif](../images/11-readiness-probe.gif)

Fail hua toh **restart nahi**. Sirf Service ke endpoints se Pod hat jaata hai, yaani traffic band. Theek hua toh wapas jud jaata hai.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: basic-readiness-pod
spec:
  containers:
  - name: myapp
    image: nginx:latest
    ports:
    - containerPort: 80
    readinessProbe:
      httpGet:
        path: /
        port: 80
      initialDelaySeconds: 5
      periodSeconds: 10
```

Structure liveness jaisa hi hai. Sirf naam badla, aur action badal gaya.

Advanced example mein content bhi check karte hain:

```yaml
    readinessProbe:
      exec:
        command:
        - sh
        - -c
        - |
          if curl -s http://localhost:8080/healthz | grep "ready"; then
            exit 0
          else
            exit 1
          fi
      initialDelaySeconds: 15
      periodSeconds: 5
      timeoutSeconds: 3
      failureThreshold: 5
      successThreshold: 2
```

`/healthz` ke jawab mein "ready" shabd dhoondo. Paanch baar lagataar fail, toh traffic band. Do baar lagataar pass, toh wapas chalu.

> 🎤 **Cue:** Note ke YAML mein `tcpSocket` aur `exec` dono ek hi probe mein hain. Kubernetes ise reject karega. Port check chahiye toh `exec` ki jagah `tcpSocket` likho:

```yaml
    readinessProbe:
      tcpSocket:
        port: 8080
```

Aur image mein `curl` hona chahiye. `busybox` mein curl nahi hota, wahan `wget -qO-` use karo.

### 3. Startup probe: Pehle uthne toh do!

> 🖥️ **Screen:** [11-startup-probe.gif](../images/11-startup-probe.gif)

Purani Java app ko start hone mein 4 minute lagte hain. Liveness 30 second mein bola, "Mar gayi, restart!" Phir start, phir restart. App kabhi uthegi hi nahi.

Startup probe jab tak pass na ho, liveness aur readiness dono **off** rehte hain. Ek baar pass hua, toh dobara nahi chalta.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: basic-startup-pod
spec:
  containers:
  - name: myapp
    image: nginx:latest
    ports:
    - containerPort: 80
    startupProbe:
      httpGet:
        path: /
        port: 80
      failureThreshold: 30
      periodSeconds: 10
```

Hisaab lagao: 30 baar, har 10 second. Matlab 300 second, yaani 5 minute tak ka time. Uske baad bhi nahi utha toh container restart.

Ab lambi initialization wala:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: advanced-startup-pod
spec:
  containers:
  - name: myapp
    image: busybox:latest
    args:
    - /bin/sh
    - -c
    - "sleep 200; touch /tmp/started; tail -f /dev/null"
    startupProbe:
      exec:
        command:
        - sh
        - -c
        - |
          if [ -f /tmp/started ]; then
            exit 0
          else
            exit 1
          fi
      initialDelaySeconds: 5
      periodSeconds: 10
      timeoutSeconds: 3
      failureThreshold: 40
```

App 200 second soti hai, phir `/tmp/started` banati hai. Probe ke paas 40 guna 10, yaani 400 second hain, lagbhag saadhe chhe minute. 200 ke baad file mil jayegi, pass!

### 4. Quick Rule

> 🖥️ **Screen:** teeno lines badi karke dikhao

- **Startup:** boot ho gaya? Tab tak baaki sab ruko.
- **Liveness:** zinda ho? Nahi toh restart.
- **Readiness:** taiyaar ho? Nahi toh traffic roko.

## 💻 Practical / Terminal Touch

Apni aankhon se restart dekho. `advanced-liveness-pod` ko `liveness.yaml` mein save karo:

```bash
kubectl apply -f liveness.yaml
kubectl get pod advanced-liveness-pod -w        # Ctrl+C se bahar
kubectl describe pod advanced-liveness-pod
kubectl delete pod advanced-liveness-pod
```

Expected result: `RESTARTS` ki ginti badhegi. `describe` ke Events mein "Liveness probe failed" dikhega.

Ab patient ko bachao! Pod phir se banao aur turant, 10 second ke andar:

```bash
kubectl exec advanced-liveness-pod -- touch /tmp/healthy
```

File ban gayi, probe pass, restart band.

## 🎯 Summary & Outro

Quick recap question: database slow hai, Pod ko restart nahi karna, sirf traffic rokna hai. Kaunsa probe? Type in the chat!

> 🎤 **Cue:** Answer: readiness.

Aaj humne teeno probes, unke check karne ke tareeke aur paanch settings cover kar liya hai.

**"Running" ka matlab "healthy" nahi hota. Ye fark hi junior aur senior engineer ka fark hai.**

Agle video mein Deployments, ReplicaSets, DaemonSets aur Static Pods. Subscribe karo, milte hain!
