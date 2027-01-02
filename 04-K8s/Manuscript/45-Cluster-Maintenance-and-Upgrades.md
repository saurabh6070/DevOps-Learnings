# 🎬 Cluster Maintenance aur Upgrades — Manuscript

> **Source:** [45-Cluster-Maintenance-and-Upgrades.md](../45-Cluster-Maintenance-and-Upgrades.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Raat ko UPI kholo, kabhi kabhi message aata hai: "Scheduled maintenance". Par Amazon ya Netflix par aisa message aapne aakhri baar kab dekha?

Unke servers bhi patch hote hain, reboot hote hain, upgrade hote hain. Bas aapko pata nahi chalta! Aaj wahi kala seekhte hain: chalte cluster ki servicing.

## 💡 Core Concept (What)

Aaj ki analogy: **highway ki marammat**. Poora highway band nahi karte. Ek lane band ki, traffic doosri lane mein bheja, sadak theek ki, lane khol di. Phir agli lane.

- **Cordon:** lane ke aage cone laga do. Nayi gaadi nahi aayegi.
- **Drain:** cone lagao **aur** jo gaadiyan hain unhe bhi hatao.
- **Uncordon:** cone hatao.

## 🤔 Why

- Security patches aur kernel update ke liye reboot chahiye.
- Purane Kubernetes version ko updates milna band ho jaate hain.
- Aur users ko kuch pata nahi chalna chahiye.

## 🧬 Variations: Do tarah ka kaam

- **Node ka OS upgrade:** drain, reboot, uncordon.
- **Kubernetes ka version upgrade:** pehle control plane, phir workers.

## 🏗️ Architecture / Deep Dive

### 1. Node achanak mar jaye toh?

Default: control plane lagbhag **5 minute** rukta hai, phir Pods ko gaya hua maan kar doosri jagah banwata hai. Ye pod eviction timeout hai.

Kam rakho toh chhoti si network hichki par bhi Pods bhaagne lagenge. Zyada rakho toh recovery late.

> 🎤 **Cue:** Aaj kal ye 5 minute har Pod par `not-ready` aur `unreachable` taint ki toleration, 300 second, se aate hain. Purana controller-manager flag ab istemaal nahi hota.

### 2. OS upgrade: Drain aur Cordon

> 🖥️ **Screen:** [29-drain-uncordon.gif](../images/29-drain-uncordon.gif)

Pehle do sawaal: kya saare Pods kisi controller ke hain? Aur kya unki copies doosre nodes par bhi hain?

```bash
# Saare Pods hatao, naye bhi band
kubectl drain node01

# Sirf naye band, purane rehne do
kubectl cordon node01

# --- OS upgrade, reboot ---

# Wapas khol do
kubectl uncordon node01
```

`drain` khud pehle cordon karta hai, isliye dono alag chalane ki zaroorat nahi.

Aur ek chaunkane wali baat: uncordon ke baad purane Pods **wapas nahi aate**. Node khaali dikhega, ghabrana nahi. Naye Pods aayenge.

### 3. Drain ke errors

**Error 1:**

```text
cannot delete DaemonSet-managed Pods (use --ignore-daemonsets to ignore)
```

```bash
kubectl drain node01 --ignore-daemonsets
```

DaemonSet ke Pods wahin rehte hain. Hata bhi do toh wapas aa jayenge.

**Error 2:**

```text
cannot delete Pods declare no controller (use --force to override): default/hr-app
```

`hr-app` akela Pod hai, koi maalik nahi.

```bash
kubectl drain node01 --ignore-daemonsets --force
```

⚠️ `--force` se wo Pod **hamesha ke liye** gaya. Pehle YAML bacha lo!

Kabhi teesra error bhi milega: emptyDir wala Pod. Uske liye `--delete-emptydir-data`, aur ⚠️ us folder ka data chala jayega.

🗣️ Cordon kiya, drain nahi. Purane Pods ka kya hoga? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: chalte rahenge, sirf naye nahi aayenge.

### 4. Version number padhna

`v1.11.3`:

- `1`: major.
- `11`: minor, naye features. Beta APIs isi mein hat bhi sakte hain, release notes padho.
- `3`: patch, bug aur security fix.

### 5. Kaun kitna peeche reh sakta hai?

Cluster ke saath version share karte hain: apiserver, controller-manager, scheduler, kubelet, kube-proxy, kubectl. Alag version: **etcd** aur **CoreDNS**.

Golden rule: **API server se aage koi component nahi.** Boss sabse aage.

- API server: `X`.
- Controller manager, scheduler: `X` ya `X-1`.
- Kubelet, kube-proxy: note mein `X-2` tak. Kubernetes 1.28 se ye **`X-3`** tak hai.
- `kubectl`: ek aage, barabar, ya ek peeche.

### 6. Support aur chhalaang

Sirf **latest teen minor versions** supported. Aur minor version **skip nahi** karna: 1.12 se 1.14 jaana hai? 1.12, 1.13, 1.14. Seedhi hai, lift nahi.

### 7. Control plane upgrade: Purani kitaab

> 🎤 **Cue:** Ye commands Kubernetes 1.12 zamaane ki hain. Screen par history ki tarah dikhao, chalane ke liye agla episode hai.

```bash
cat /etc/release
apt-get upgrade -y kubeadm=1.12.0-00
kubeadm upgrade apply v1.13.4
kubectl node list
apt-get upgrade -y kubelet=1.12.0-00
systemctl restart kubelet
kubeadm upgrade apply v1.12.0
kubeadm upgrade plan
```

Isme kya badal gaya, dhyan se:

- `/etc/release` nahi, `/etc/os-release`.
- `apt-get upgrade` nahi, `apt-get install -y kubeadm='1.xx.y-*'`.
- `kubectl node list` koi command nahi hai. Sahi: `kubectl get nodes`.
- kubeadm 1.12 se 1.13.4 apply nahi hota, dono ka version match karo.
- `upgrade plan` **pehle**, apply baad mein.

Par soch wahi hai: kubeadm, plan, apply, kubelet, restart. `upgrade plan` kubeadm, control plane, etcd aur CoreDNS ke versions dikhata hai.

### 8. Worker upgrade

> 🖥️ **Screen:** [45-worker-upgrade.gif](../images/45-worker-upgrade.gif)

Purana tareeka, note se:

```bash
kubectl drain node-01
apt-get upgrade -y kubeadm=1.12.0-00
apt-get upgrade -y kubelet=1.12.0-00
kubeadm upgrade node config --kubelet-version v1.12.0
systemctl restart kubelet
kubectl uncordon node-01
```

Aaj ka tareeka:

```bash
# Control plane se
kubectl drain node-01 --ignore-daemonsets

# node-01 par
sudo apt-mark unhold kubeadm
sudo apt-get update && sudo apt-get install -y kubeadm='<version>-*'
sudo apt-mark hold kubeadm
sudo kubeadm upgrade node
sudo apt-mark unhold kubelet kubectl
sudo apt-get install -y kubelet='<version>-*' kubectl='<version>-*'
sudo apt-mark hold kubelet kubectl
sudo systemctl daemon-reload
sudo systemctl restart kubelet

# Control plane se
kubectl uncordon node-01
```

Ek lane. Phir agli lane. Kabhi saare ek saath nahi!

### 9. Check aur ginti

```bash
kubectl get nodes
```

Saare nodes ka VERSION same? Upgrade poora. Ye column kubelet ka version hai.

"Cluster mein kitni applications hain?" Interview wala sawaal. Deployments, StatefulSets, DaemonSets gino. Pods mat gino, warna double. Aur Deployment ke banaye ReplicaSets bhi mat gino, sirf wo jo akele hain.

### 10. Upgrade se pehle

```bash
sudo kubeadm upgrade plan
kubectl get all --all-namespaces -o yaml > Backup_all_namespaces.yaml
```

⚠️ Naam mein `all` hai, par sab kuch nahi aata! ConfigMaps, Secrets, PVCs, Ingress, RBAC chhoot jaate hain. Asli backup: **etcd snapshot**, pichhla episode, aur manifests Git mein.

## 💻 Practical / Terminal Touch

```bash
minikube start -p highway --nodes 3
kubectl create deployment web --image=nginx --replicas=4
kubectl get pods -o wide

kubectl drain highway-m02 --ignore-daemonsets
kubectl get nodes
kubectl get pods -o wide

kubectl uncordon highway-m02
kubectl get pods -o wide
minikube delete -p highway
```

Expected result: drain ke baad `highway-m02` par `SchedulingDisabled`, aur uske Pods doosre nodes par. Uncordon ke baad bhi Pods wahin hain. Highway kabhi band nahi hua!

## 🎯 Summary & Outro

Quick recap question: v1.30 se v1.33 jaane mein kitne upgrades? Type in the chat!

> 🎤 **Cue:** Answer: teen. 1.31, 1.32, 1.33.

Aaj humne drain, cordon, version skew, upgrade ka order aur backup cover kar liya hai.

**Achhi maintenance wo hai jiska kisi ko pata hi na chale.**

Agle video mein control plane ka upgrade, ek ek command, asli output ke saath. Milte hain!
