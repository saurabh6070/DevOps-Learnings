# 🎬 Control Plane Upgrade: Step by Step — Manuscript

> **Source:** [46-Control-Plane-Upgrade.md](../46-Control-Plane-Upgrade.md)

> **Pehle dekho:** [45-Cluster-Maintenance-and-Upgrades.md](45-Cluster-Maintenance-and-Upgrades.md) mein drain, skew aur worker upgrade hai.

## 🎬 Hook

Hey everyone! Welcome to my channel. Phone par notification: "Software update available." Aap kya karte ho? "Remind me tomorrow". Roz. Do saal se. 😄

Cluster mein ye nahi chalega. Aaj hum `v1.28.0` se `v1.28.7` jaayenge, live, ek ek step. CKA ka pakka sawaal!

## 💡 Core Concept (What)

Aaj ki analogy: **udte jahaaz ka pilot badalna**. Pehle naya pilot aata hai, phir checklist padhta hai, phir control leta hai. Passengers so rahe hain.

- `kubeadm`: naya pilot.
- `upgrade plan`: checklist.
- `upgrade apply`: control lena.

Upgrade ke dauraan aapki apps chalti rehti hain. Bas API server thodi der ke liye gayab ho sakta hai.

## 🤔 Why

- Control plane **hamesha** workers se pehle.
- Ek baar mein ek minor version.
- `kubeadm` sabse pehle, kyunki wahi baaki sabko upgrade karta hai.

## 🧬 Variations: Do methods

- **Method 1:** poora walkthrough, aaj ka asli tareeka.
- **Method 2:** purani chhoti checklist, history ke liye.

## 🏗️ Architecture / Deep Dive

> 🖥️ **Screen:** [46-control-plane-upgrade.gif](../images/46-control-plane-upgrade.gif)

⚠️ Shuru karne se pehle: etcd snapshot, aur release notes. Taiyaari mein teen cheezein: OS kaunsa hai, kaunse versions available hain, aur packages hold par hain.

### 1. List refresh karo

```bash
sudo apt update
```

### 2. Kaunse versions hain?

```bash
sudo apt-cache madison kubeadm
```

`1.28.7-1.1`, `1.28.6-1.1`, aise list aayegi.

> 🎤 **Cue:** Bada trap: `pkgs.k8s.io` mein har minor version ki **alag repo** hai. Note ka setup v1.28 ki repo par hai. 1.29 par jaana ho toh `/etc/apt/sources.list.d/kubernetes.list` mein `v1.28` ko `v1.29` karo, warna naya version dikhega hi nahi. Aur 1.28 khud ab support se bahar hai, sirf udaharan hai.

### 3. kubeadm: Kholo, lagao, taala

```bash
sudo apt-mark unhold kubeadm && \
sudo apt-get update && sudo apt-get install -y kubeadm='1.28.7-*' && \
sudo apt-mark hold kubeadm
```

`hold` kyun? Taaki kisi din `apt upgrade` chalaya aur cluster apne aap aadha upgrade na ho jaye!

### 4. Pilot aaya?

```bash
kubeadm version
```

`GitVersion:"v1.28.7"`. Aa gaya.

### 5. Checklist

```bash
sudo kubeadm upgrade plan
```

> 🖥️ **Screen:** note ka plan output, CURRENT aur TARGET columns highlight karo

Teen cheezein padho:

1. Control plane, kube-proxy, CoreDNS, etcd: kahan se kahan.
2. **Kubelet haath se** upgrade karna hoga. Ye line sab miss karte hain!
3. Config versions, aur "manual upgrade required"? Yahan `No`.

Naya minor maujood ho toh bhi ye aapke kubeadm ke hisaab se hi target dega.

🗣️ `upgrade apply` ke baad `kubectl get nodes` kaunsa version dikhayega: naya ya purana? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: purana! Wo kubelet ka version hai. Do step baad dikhega.

### 6. Control lo

```bash
sudo kubeadm upgrade apply v1.28.7
```

Kuch minute. Images aati hain, static Pods ek ek karke badalte hain. Ant mein "SUCCESS!".

Kai control plane nodes hain? `apply` sirf **pehle** par. Baaki par `sudo kubeadm upgrade node`.

### 7. Node dekho

```bash
kubectl get nodes
```

```text
controlplane   Ready,SchedulingDisabled   control-plane   38m   v1.28.0
node01         Ready                      <none>          37m   v1.28.0
```

Version purana, jaisa quiz mein tha. Aur `SchedulingDisabled`?

> 🎤 **Cue:** Note kehta hai kubeadm khud cordon karta hai. Asal mein nahi karta. Ye node drain kiya gaya tha. Isliye kubelet se pehle khud drain karo:

```bash
kubectl drain controlplane --ignore-daemonsets
```

### 8. Kubelet aur kubectl

```bash
sudo apt-mark unhold kubelet kubectl && \
sudo apt-get update && sudo apt-get install -y kubelet='1.28.7-*' kubectl='1.28.7-*' && \
sudo apt-mark hold kubelet kubectl
```

Teeno ka version same. Yahi golden habit hai.

### 9. Restart

```bash
sudo systemctl daemon-reload
sudo systemctl restart kubelet
```

`daemon-reload` bhool gaye toh systemd purani service file se hi chalata rahega.

### 10. Phir dekho

```bash
kubectl get nodes
```

`NotReady,SchedulingDisabled`, version `v1.28.7`. NotReady dekh kar ghabrao mat! Kubelet abhi utha hai. Ek minute do. Phir bhi NotReady? `journalctl -u kubelet`.

### 11. Cone hatao

```bash
kubectl uncordon controlplane
kubectl get nodes
```

```text
controlplane   Ready    control-plane   39m   v1.28.7
node01         Ready    <none>          39m   v1.28.0
```

Control plane naya, worker purana. Bilkul allowed! Ab worker ki baari, pichhle episode ke steps se.

### 12. Method 2: Purani checklist

```bash
cat /etc/release
```

> 🖥️ **Screen:** strikethrough ke saath dikhao, ye 1.12 ke zamaane ki hai

```text
apt-get upgrade -y kubeadm=1.12.0-00   → apt-get install -y kubeadm='<version>-*'
kubeadm upgrade apply v1.13.4          → wahi version jo kubeadm ka hai
kubectl node list                      → kubectl get nodes
apt-get upgrade -y kubelet=1.12.0-00   → apt-get install -y kubelet='<version>-*'
systemctl restart kubelet              → sahi hai
kubeadm upgrade apply v1.12.0          → dobara zaroorat nahi
kubeadm upgrade plan                   → ye sabse pehle hona chahiye
```

Left purana, right sahi. `/etc/release` ki jagah `/etc/os-release`.

## 💻 Practical / Terminal Touch

Killercoda jaise free kubeadm playground mein:

```bash
kubectl get nodes
sudo apt-cache madison kubeadm | head -5
sudo kubeadm upgrade plan
```

Ab Method 1 ke steps 3 se 11 karo, apne plan ke target version ke saath.

Expected result: control plane naye version par `Ready`, worker purane par `Ready`. CKA ke 7 minute yahin bachte hain!

## 🎯 Summary & Outro

Order ratt lo: **kubeadm, plan, apply, drain, kubelet, restart, uncordon.**

Quick recap question: `apply` control plane ko upgrade karta hai, par kis ek cheez ko haath se karna padta hai? Comment karo.

> 🎤 **Cue:** Answer: kubelet, aur saath mein kubectl.

Aaj humne poora control plane upgrade, commands aur unke output ke saath, cover kar liya hai.

**Upgrade se darr tab lagta hai jab plan na ho. Kubernetes toh plan ki command hi deta hai.**

Agle video mein Pods bimaar padenge, aur hum doctor banenge. Subscribe, milte hain!
