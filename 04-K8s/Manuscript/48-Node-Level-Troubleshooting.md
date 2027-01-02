# 🎬 Node Troubleshooting: Jab Machine Hi Thak Jaye — Manuscript

> **Source:** [48-Node-Level-Troubleshooting.md](../48-Node-Level-Troubleshooting.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Phone mein "Storage almost full". Photo nahi khichti, WhatsApp nahi khulta, phone hang. Aap app ko gaali dete ho, par galti app ki nahi, **phone** ki hai.

Kubernetes mein bhi yahi hota hai. DNS fail, Pod gayab, network slow. Sab network ko kos rahe hain, aur node ka disk full pada hai!

## 💡 Core Concept (What)

Aaj ki analogy: **lifeboat**. Naav mein limited jagah hai. Zyada log chadhe toh captain, yaani **kubelet**, kuch logon ko utaarta hai, warna poori naav doobegi.

- Naav par jagah kam: **pressure condition**.
- Logon ko utaarna: **eviction**.

## 🤔 Why

- Pods `Evicted` ya `Pending`, par app mein koi error nahi.
- Node achanak `NotReady`.
- Network ki problem jo asal mein network ki hai hi nahi.

## 🧬 Variations: Kya dab sakta hai, kya nahi

- **CPU compressible hai:** kam mila toh sab dheere chalenge. Koi marta nahi.
- **Memory aur disk nahi:** khatam matlab khatam. Kisi ko jaana padega.

## 🏗️ Architecture / Deep Dive

### 1. Captain kaise dekhta hai

> 🖥️ **Screen:** [48-node-eviction.gif](../images/48-node-eviction.gif)

```bash
kubectl describe node <node-name>
```

`Conditions` mein: `MemoryPressure`, `DiskPressure`, `PIDPressure`, `Ready`. Ulta logic dhyan rakho: pehle teen `False` hon toh achha, `Ready` `True` ho toh achha.

> 🎤 **Cue:** Note "Node Problem Detector / eviction manager" ek saath likhta hai. Eviction manager kubelet ke andar hai. Node Problem Detector alag se install hone wala tool hai.

### 2. 💻 CPU pressure

Asli condition nahi hai, `CPUPressure` naam ka kuch nahi. Par problem asli hai: apps slow, throttling, node 100 percent.

```bash
kubectl top node <node-name>
kubectl top pod --all-namespaces --sort-by=cpu
```

**Wajah:** requests nahi, ek hi node par bheed, chhoti machine, ya infinite loop.
**Ilaaj:** requests aur limits, ResourceQuota aur LimitRange, HPA, Cluster Autoscaler, aur bhaari apps ko alag nodes.

### 3. 🧮 Memory pressure

Default hadd: `memory.available < 100Mi`.

```bash
kubectl describe node <node-name> | grep -A5 "MemoryPressure"
kubectl top node <node-name>
free -h
```

`free` node par login karke.

Ab utarega kaun?

1. Naye **BestEffort** Pods aana band.
2. Pehle wo jo apne **request se zyada** kha rahe hain. BestEffort ne kuch maanga hi nahi tha, toh wo aksar sabse pehle.
3. Request ke andar rehne wale, jaise Guaranteed, aakhir mein. Pod priority bhi ginti hai.

Do cheezein mix mat karna: **Evicted** matlab captain ne utaara, poora Pod gaya. **OOMKilled** matlab container apni limit paar kar gaya, ya node ki memory khatam thi, aur Linux kernel ne maara.

**Wajah:** memory leak, limits nahi, chhoti machine par bheed, bade cache.
**Ilaaj:** requests aur limits, VPA, leak dhoondo, bade nodes, LimitRange.

🗣️ Teen Pods: BestEffort, Burstable jo request se zyada le raha hai, Guaranteed. Sabse aakhir mein kaun jayega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: Guaranteed.

### 4. 💾 Disk pressure

Default hadd:

- `nodefs.available < 10%`
- `imagefs.available < 15%`
- `nodefs.inodesFree < 5%`

```bash
kubectl describe node <node-name> | grep -A5 "DiskPressure"
df -h
df -i
du -sh /var/lib/kubelet/*
du -sh /var/lib/docker/*
```

containerd ho toh `/var/lib/containerd/*`. Aur `df -i` kyun? Kabhi GB khaali hote hain, par **inodes** khatam, yaani laakhon chhoti files. Interview gold!

**Nishaani:** naye Pods nahi aate, image pull fail, "Ephemeral storage usage exceeds the limit".

**Wajah:** purani images, bina rotation ke logs, bade emptyDir, core dumps, chhoti disk.

**Ilaaj:**

- Kubelet ka image garbage collection: `--image-gc-high-threshold`, `--image-gc-low-threshold`. Ab kubelet config file mein likhte hain.
- Log rotation: `containerLogMaxSize`, `containerLogMaxFiles`.
- `resources.limits.ephemeral-storage`.
- Purani images saaf: `crictl rmi --prune`, ya Docker par `docker image prune`.
- Zyada likhne wale apps ko PersistentVolume, ya badi disk.

⚠️ `/var/lib` mein haath se `rm -rf` kabhi nahi!

### 5. 🧩 PID pressure

Process number khatam. Aksar fork bomb.

```bash
kubectl describe node <node-name> | grep -A5 "PIDPressure"
```

Ilaaj: kubelet ki PID limit, `podPidsLimit`, yaani `--pod-max-pids`.

### 6. Jaanch ka order

> 🖥️ **Screen:** 7 step checklist

```bash
kubectl get nodes
kubectl describe node <node-name>
kubectl top node <node-name>
kubectl get pods --all-namespaces -o wide --field-selector spec.nodeName=<node-name>
kubectl get events --field-selector involvedObject.kind=Node --all-namespaces

# Ab node par login karke
top
free -h
df -h && df -i
journalctl -u kubelet -f
systemctl status kubelet
crictl ps
crictl info
systemctl status containerd
```

Bahar se andar: cluster, node, OS, runtime. Jaise doctor pehle bukhaar dekhta hai, seedha operation nahi karta.

### 7. `describe node` padhna

- **Conditions:** `Ready` ke alawa kuch `True`?
- **Capacity vs Allocatable:** total, aur Pods ke liye kitna.
- **Allocated resources:** requests se kitna bhar gaya.
- **Events:** `NodeHasDiskPressure`, `ImageGCFailed`.
- **Taints:** khud lage hue.

Memory, disk, PID pressure par `NoSchedule` taint: naye log nahi chadhenge. `not-ready` aur `unreachable` par `NoExecute`: jo hain wo bhi, default 5 minute baad, utrenge.

### 8. Network ka bhes

- **Disk bhari:** CNI ki image ya config nahi aayi. Pod `ContainerCreating` mein atka.
- **Memory kam:** Calico ya kube-proxy mar gaya. Connection aata jaata rehta hai.
- **CPU busy:** kube-proxy rules late likh raha hai. Traffic mare hue Pod par.
- **PID khatam:** sidecar naye threads nahi bana paata.

Rule: DNS aur CNI mein ghusne se pehle ek baar `kubectl describe node`. Do minute, do ghante bachenge.

### 9. Cheat sheet

```bash
kubectl get nodes -o wide
kubectl top node
kubectl get nodes -o json | jq '.items[].status.conditions'
kubectl describe node <node-name> | grep -E "Pressure|Ready"

kubectl get pods --all-namespaces --field-selector=status.phase=Failed
kubectl get pods --all-namespaces | grep Evicted

# ⚠️ Saare Failed Pods delete karta hai
kubectl get pods --all-namespaces --field-selector=status.phase=Failed \
  -o json | kubectl delete -f -

cat /var/lib/kubelet/config.yaml | grep -A10 evictionHard
df -h; df -i; free -h; top
journalctl -u kubelet -n 100 --no-pager
```

⚠️ Delete wali command sirf Evicted nahi, **har** Failed Pod uda degi, Jobs ke bhi. Pehle list dekho, wajah samjho, phir hatao. Aur `evictionHard` config mein na mile toh defaults chal rahe hain.

### 10. Chhe galtiyan

1. CPU ko memory jaisa samajhna.
2. Requests aur limits na lagana.
3. Evicted Pods ka dher chhod dena.
4. `NotReady` ko seedha network ki galti maanna.
5. metrics-server ke bina `kubectl top` chalana.
6. Soft aur hard eviction mix karna. Soft mein mohlat, hard mein turant.

## 💻 Practical / Terminal Touch

```bash
minikube start -p naav
minikube addons enable metrics-server -p naav
kubectl describe node naav | grep -E "Pressure|Ready"
kubectl describe node naav | grep -A8 "Allocated resources"
minikube ssh -p naav -- "df -h /var; df -i /var; free -h"
kubectl top node
minikube delete -p naav
```

Expected result: teeno Pressure `False`, `Ready` `True`. `top` ek minute baad number dega. Aapka node swasth hai!

## 🎯 Summary & Outro

Quick recap question: disk 40 percent khaali hai, phir bhi "no space left on device". Kya check karoge? Type in the chat!

> 🎤 **Cue:** Answer: inodes, `df -i`.

Aaj humne conditions, eviction, disk, memory, CPU, PID aur poora jaanch ka order cover kar liya hai.

**Naav doob rahi ho toh yaatriyon ko mat dosho. Pehle naav dekho.**

Agle video mein captain khud bimaar hai: kubelet troubleshooting. Milte hain!
