# 🎬 HPA: Pods Khud Badhte Ghatte Hain — Manuscript

> **Source:** [27-HPA.md](<../27-HPA.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Flipkart Big Billion Day, raat 12 baje. Ek minute pehle hazaar log, ek minute baad lakhon. Kya koi engineer baith kar haath se servers badha raha hai? Nahi! System khud dekhta hai, khud badhata hai.

Aur subah 4 baje jab sab so gaye, tab khud ghata bhi deta hai, taaki bill na aaye. Kubernetes mein ye kaam karta hai **HPA**, Horizontal Pod Autoscaler.

## 💡 Core Concept (What)

HPA ek controller hai jo metrics dekhkar Pods ki **ginti** badalta hai.

Aaj ki analogy: **supermarket ke billing counters**. Line lambi hui, manager ne do counter aur khol diye. Line khatam, counter band. Manager HPA hai, counters Pods hain.

## 🤔 Why

- Traffic har ghante alag hota hai.
- Zyada Pods: paisa barbaad. Kam Pods: customer gaya.
- Raat ke 12 baje kisi ko jaagna nahi padta.

## 🧬 Variations: Teen autoscalers

> 🖥️ **Screen:** [27-three-autoscalers.png](../images/27-three-autoscalers.png)

- **HPA:** zyada counters. Pods ki ginti.
- **VPA:** counter wale ko bada computer. Ek Pod ke resources, khaas kar requests.
- **Cluster Autoscaler:** dukaan hi badi kar do. Nodes ki ginti, jab Pods ko jagah na mile aur wo Pending hon.

HPA aur Cluster Autoscaler best friends hain. Par HPA aur VPA ko **same metric** par saath mat lagao, dono ladenge.

## 🏗️ Architecture / Deep Dive

### 1. Loop kaise chalta hai

> 🖥️ **Screen:** [27-hpa-loop.gif](../images/27-hpa-loop.gif)

1. Har 15 second mein HPA metrics padhta hai. CPU aur memory Metrics Server se, baaki custom ya external API se.
2. Target se compare karta hai.
3. Formula se ginti nikaalta hai.
4. Deployment ka `replicas` field badalta hai.
5. Deployment Pods banata ya hatata hai.

15 second wala time controller manager ke flag `--horizontal-pod-autoscaler-sync-period` se set hota hai.

### 2. Formula, ghabrao mat

```text
desiredReplicas = ceil( currentReplicas × ( currentMetricValue / desiredMetricValue ) )
```

4 Pods, CPU 80%, target 50%. 4 guna 80 bata 50, yaani 6.4. Upar round karo: **7 Pods**.

Hamesha upar round hota hai. Aur chhota sa fark, lagbhag 10 percent, HPA ignore karta hai.

🗣️ 3 Pods hain, CPU 90%, target 60%. Kitne Pods? Chat mein answer likho!

> 🎤 **Cue:** 15 second ruko. Answer: 3 × 1.5 = 4.5, yaani 5.

### 3. Teen zaroori cheezein

- **Metrics Server**, pichle video wala.
- **Resource requests**, har container mein! 80% kis cheez ka? **Request** ka, node ka nahi. Request nahi, toh percentage nahi, toh HPA `<unknown>` dikhayega.
- Custom metrics ke liye adapter, jaise Prometheus Adapter. Ye optional hai.

### 4. API versions

- `autoscaling/v1`: sirf CPU.
- `autoscaling/v2`: sab kuch. Yahi use karo.
- `autoscaling/v2beta2`: hat chuka hai. Purane tutorial mein dikhe toh `v2` likho.

### 5. YAML

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: webapp-hpa
  namespace: default
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: webapp-deployment
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 60
```

`scaleTargetRef`: kise scale karna hai. `min` aur `max`: do deewarein. `averageUtilization: 60`: saare Pods ka average 60% ke aas paas rakho.

**Do metrics ek saath:** `multi-metric-hpa` mein CPU 70 aur memory 80, 3 se 15 replicas.

```yaml
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80
```

CPU bole 5 Pods, memory bole 8. HPA **8** chunega, hamesha bada number. Dhyan rahe, kai apps memory wapas nahi karti, toh memory par scale down aksar hota hi nahi.

### 6. Metrics ke chaar types

- **Resource:** CPU, memory.
- **Pods:** har Pod ka average, jaise requests per second.
- **Object:** kisi Kubernetes object ka, jaise Ingress ki requests.
- **External:** bahar ka, jaise SQS queue ya Kafka lag.

### 7. Speed control: behavior

```yaml
spec:
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
        - type: Percent
          value: 50
          periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
        - type: Pods
          value: 4
          periodSeconds: 60
```

Badhne mein: turant, par ek minute mein zyada se zyada 4 Pods. Ghatne mein: 5 minute ka data dekho, phir ek minute mein aadhe tak.

Kyun ruke? Line khatam hui aur aapne counter band kiya, agle minute phir bheed! Ye baar baar up-down **flapping** hai.

### 8. Commands

```bash
kubectl autoscale deployment webapp --cpu-percent=60 --min=2 --max=10
kubectl get hpa
kubectl describe hpa webapp-hpa
kubectl get hpa webapp-hpa -o yaml
kubectl top pods

# ⚠️ HPA hatega, Pods jitne hain utne hi rahenge
kubectl delete hpa webapp-hpa
```

`autoscale` se bane HPA ka naam Deployment wala hota hai, yaani `webapp`. Aur naye kubectl mein `--cpu-percent` ki jagah `--cpu` aa raha hai, warning dikhe toh `kubectl autoscale --help` dekho.

`describe` mein kya dekhna hai? Current aur Desired replicas, min aur max, metrics ka current vs target, aur Events mein poori history.

### 9. Best practices

- Requests hamesha.
- Min aur max soch kar. Max itna ki bill na phaade.
- `autoscaling/v2`.
- Cluster Autoscaler saath mein, warna naye Pods Pending.
- Stabilization window.
- Prometheus aur Grafana se nazar.
- Load test karo: `hey`, `k6`, ya Apache Bench.

⚠️ Load test sirf apne system par, kisi aur ki website par nahi!

### 10. Limitations

- StatefulSet scale ho sakta hai, par PVC ka dhyan rakhna padta hai.
- Metrics Server chahiye.
- Achanak spike mein thodi der lagti hai. Metrics, phir decision, phir Pod start. Isliye min thoda upar rakho.
- Zero tak nahi jaata by default.
- Sirf un objects par jinme `scale` subresource hai. DaemonSet par nahi, kyunki uski ginti nodes se hoti hai.

### 11. KEDA: HPA ka superpower

Queue mein 1000 messages? Pods badhao. Queue khaali? **Zero** Pods. Ye **KEDA** karta hai. Kafka, RabbitMQ, SQS jaise 50 se zyada sources. Aur wo HPA ko hatata nahi, andar se HPA hi banata hai.

## 💻 Practical / Terminal Touch

Note ke paanchon practice tasks, ek saath:

```bash
# Terminal 1: app, requests ke saath
kubectl create deployment php --image=registry.k8s.io/hpa-example --port=80
kubectl set resources deployment php --requests=cpu=200m --limits=cpu=500m
kubectl expose deployment php --port=80
kubectl autoscale deployment php --cpu-percent=50 --min=1 --max=5
kubectl get hpa -w
```

```bash
# Terminal 2: load
kubectl run -i --tty load-generator --rm --image=busybox --restart=Never -- /bin/sh -c "while true; do wget -q -O- http://php; done"
```

Load band karne ke liye Ctrl+C. Phir safai:

```bash
kubectl delete hpa,deployment,service php
kubectl delete pod load-generator --ignore-not-found
```

Expected result: `TARGETS` 0% se upar chadhega, `REPLICAS` 1 se 5 tak badhega. Load band karne ke lagbhag 5 minute baad wapas 1. Counter khule, counter band!

## 🎯 Summary & Outro

Quick recap question: HPA `<unknown>/50%` dikha raha hai. Do possible wajah batao! Comment karo.

> 🎤 **Cue:** Answer: Metrics Server nahi hai, ya container mein CPU request nahi hai.

Aaj humne HPA ka loop, formula, YAML, behavior aur KEDA cover kar liya hai.

**Achha system wo nahi jo hamesha bada ho. Achha system wo hai jo zaroorat jitna ho.**

Agle video mein: Pod kis node par jayega, ye hum kaise tay karein? Subscribe, milte hain!
