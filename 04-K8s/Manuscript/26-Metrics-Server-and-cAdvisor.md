# 🎬 Metrics Server aur cAdvisor: Kaun Kitna Kha Raha Hai? — Manuscript

> **Source:** [26-Metrics-Server-and-cAdvisor.md](<../26-Metrics-Server-and-cAdvisor.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Phone slow ho raha hai. Aap kya karte ho? Settings, Battery usage, aur dekhte ho kaunsi app sab kha rahi hai. Aha, Instagram!

Kubernetes mein ye screen kahan hai? Surprise: default mein hai hi nahi! `kubectl top` chalao toh error. Aaj ise chalu karte hain.

## 💡 Core Concept (What)

**Metrics Server** ek add-on hai jo batata hai ki abhi kaun kitna CPU aur memory use kar raha hai.

Aaj ki analogy: **car ka speedometer**. Abhi ki speed dikhata hai. Kal subah 9 baje kitni thi? Nahi pata. Uske liye dashcam chahiye, yaani Prometheus.

## 🤔 Why

- `kubectl top` isi se chalta hai.
- HPA, jo Pods badhata ghatata hai, isi se data leta hai.
- Halka hai, bas memory mein rehta hai.

## 🧬 Variations: Monitoring ke tools

- **Metrics Server:** halka, sirf abhi ka data.
- **Prometheus:** history aur alerts, open source.
- **Elastic Stack:** logs ka king.
- **Datadog** aur **Dynatrace:** paid, sab kuch taiyaar.

Speedometer aur dashcam, dono ka kaam alag. Ek doosre ki jagah nahi lete.

## 🏗️ Architecture / Deep Dive

### 1. Data ka safar

> 🖥️ **Screen:** [26-metrics-flow.gif](../images/26-metrics-flow.gif)

1. **cAdvisor**, yaani Container Advisor, kubelet ke andar baitha hai. Container ka CPU aur memory naapta hai.
2. Metrics Server har 15 second mein har kubelet se poochta hai. Dhyan do, wo khud **maangta** hai.
3. Sirf latest value memory mein rakhta hai. Disk par kuch nahi.
4. Aapne `kubectl top` chalaya, request API server par gayi.
5. API server ne Metrics Server se poocha.
6. Jawab aapke terminal par.

cAdvisor alag se install nahi karna, wo pehle se hai.

🗣️ Metrics Server restart hua. Purana data milega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi, sab memory mein tha.

### 2. Install karna

**Minikube:**

```bash
minikube addons enable metrics-server
```

**Baaki clusters, official tareeka:**

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

Note mein do Git repos hain:

```bash
git clone https://github.com/kubernetes-incubator/metrics-server
```

```bash
git clone https://github.com/kodekloudhub/kubernetes-metrics-server.git
cd kubernetes-metrics-server
kubectl create -f .
```

Pehla repo purana hai, project ab `kubernetes-sigs` mein hai. Doosra KodeKloud ke lab ke liye hai. Apne cluster mein official wala use karo.

> 🎤 **Cue:** Kind ya kubeadm lab mein Pod Ready nahi hota aur logs mein certificate error aata hai. Tab lab ke liye ye flag jodo, production mein nahi:

```bash
kubectl patch deployment metrics-server -n kube-system --type=json \
  -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
```

### 3. kubectl top

```bash
kubectl top node
kubectl top pods
```

Install ke turant baad:

```text
error: metrics not available yet
```

Ghabrao mat! Speedometer abhi on hua hai. Ek minute ruko, phir:

```text
NAME           CPU(cores)   CPU%   MEMORY(bytes)   MEMORY%
controlplane   324m         0%     1146Mi          0%
node01         263m         0%     295Mi           0%
```

```text
NAME       CPU(cores)   MEMORY(bytes)
elephant   15m          31Mi
lion       1m           18Mi
rabbit     112m         252Mi
```

Kaun sabse zyada kha raha hai? Rabbit! Naam chhota, bhookh badi. 😄

Kaam ke extra options:

```bash
kubectl top pods -A --sort-by=memory
kubectl top pods --containers
```

Pehla poore cluster mein sabse bhookhe Pods upar. Doosra har container alag.

### 4. Interview round

Sawaal poochta hoon, 3 second mein jawab socho.

**Q1. Kubernetes mein monitoring built-in hai?** Nahi. Add-on chahiye.

**Q2. Metrics Server purana data kyun nahi dikhata?** Sirf memory mein rakhta hai, disk par nahi.

**Q3. cAdvisor kya hai, kahan chalta hai?** Container metrics naapta hai, har node ke kubelet ke andar.

**Q4. Node aur Pod usage ki commands?** `kubectl top node` aur `kubectl top pods`.

**Q5. Install ke turant baad `top` fail kyun?** Pehla data collect hone mein thoda time lagta hai.

> 🎤 **Cue:** Har sawaal ke baad 3 second pause.

## 💻 Practical / Terminal Touch

```bash
kubectl run bhookha --image=busybox:1.36 --restart=Never -- sh -c 'while true; do :; done'
sleep 60
kubectl top pods --sort-by=cpu
kubectl delete pod bhookha
```

Expected result: `bhookha` sabse upar, lagbhag 1000m, kyunki wo ek poora core jala raha hai. ⚠️ Delete karna mat bhoolna, laptop ka fan ud jayega!

## 🎯 Summary & Outro

Quick recap question: pichle hafte ka CPU graph chahiye. Metrics Server ya Prometheus? Type in the chat!

> 🎤 **Cue:** Answer: Prometheus.

Aaj humne Metrics Server, cAdvisor aur `kubectl top` cover kar liya hai.

**Jo cheez naapi nahi, use sudhaar bhi nahi sakte.**

Agle video mein is data ka asli jaadu: HPA, jo traffic ke saath Pods khud badhata hai. Milte hain!
