# 🎬 Kubernetes Ports aur CNI Check: CKA Quick Revision — Manuscript

> **Source:** [38-Ports-and-CNI-Inspection.md](../38-Ports-and-CNI-Inspection.md)
> **Pehle dekho:** [36-Container-Network-Interface.md](36-Container-Network-Interface.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Naya worker node join karna hai. `kubeadm join` chalaya, aur bas latka hua hai. Error: connection timed out. Do ghante baad pata chala: firewall mein ek port band tha! 🤦

Aaj wo saare ports yaad kar lenge, aur aisi trick se ki exam mein bhoolna mushkil ho.

## 💡 Core Concept (What)

Port matlab darwaze ka number. Aaj ki analogy: **ek badi building**, jahan har department ka apna gate number hai. Galat gate khatkhatao, koi nahi kholega.

> 🖥️ **Screen:** [38-component-ports.png](../images/38-component-ports.png)

## 🤔 Why

- Firewall aur security group mein yahi kholne hain.
- Timeout errors ka pehla shak yahi.
- CKA mein seedhe sawaal.

## 🧬 Variations: Gate numbers

**Control plane:**

- `6443`: **kube-apiserver**. Main gate, sab yahin se.
- `2379`: **etcd** clients ke liye, yaani API server.
- `2380`: **etcd** members aapas mein.
- `10250`: **kubelet**. kubeadm control plane par bhi kubelet hota hai.
- `10259`: **kube-scheduler**.
- `10257`: **kube-controller-manager**.

**Worker:**

- `10250`: **kubelet**.
- `30000` se `32767`: **NodePort**.

Yaad karne ki trick: 10250 kubelet, 10257 controller, 10259 scheduler. Alphabetical nahi, par badhte order mein **K, C, S**: "Kaam Chalta Sabka!" 😄

🗣️ Load balancer se `kubectl` ka traffic control plane par bhejna hai. Kaunsa port? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: 6443.

⚠️ etcd ke 2379 aur 2380, aur kubelet ka 10250, internet par **kabhi mat kholo**. etcd khula matlab poora cluster khula! Aur CNI ke apne ports bhi hote hain, unke docs dekho.

## 🏗️ Architecture / Deep Dive

### 1. Linux ke chhe hathiyaar

```bash
ip link
ip addr
ip addr add 192.168.1.10/24 dev eth0
ip route
arp
netstat -plnt
```

33 mein detail thi, yahan ek line:

- `ip link`: interface UP hai ya DOWN?
- `ip addr`: IP kya hai?
- `ip addr add`: IP do. ⚠️ Sirf lab mein.
- `ip route`: raasta kahan?
- `arp`: IP kis MAC par?
- `netstat -plnt`: kaunsa process kis port par sun raha hai?

`-plnt` tod kar: `p` process, `l` listening, `n` numbers, `t` TCP. "PLNT", plant! 🌱 `netstat` na ho toh `ss -plnt`, same flags.

### 2. Component chal raha hai?

```bash
ps -aux | grep -i kubelet
ps -aux | grep -i kube-scheduler
ps -aux | grep -i kube-proxy
ps -aux | grep -i kube-api
```

Kab kaam aata hai? Jab `kubectl` hi na chale. Ya cluster bina kubeadm ke bana ho, tab components seedhe Linux services hote hain, Pods nahi.

Aur ek galatfehmi: output mein `grep` wali line khud bhi dikhti hai. Sirf wahi dikhi, toh component **nahi** chal raha!

### 3. CNI: Do folders

> 🖥️ **Screen:** [38-cni-directories.png](../images/38-cni-directories.png)

```bash
ls /opt/cni/bin/
ls /etc/cni/net.d/
```

- `/opt/cni/bin/`: **toolbox**, saare plugins. bridge, macvlan, host-local, flannel, portmap, bandwidth, firewall.
- `/etc/cni/net.d/`: **aaj kaunsa tool use ho raha hai**.

File ka naam hi bata deta hai: `10-flannel.conflist` matlab Flannel, `10-weave.conflist` matlab Weave.

### 4. Config ke andar

```bash
cat /etc/cni/net.d/10-flannel.conflist
```

```json
{
  "name": "cbr0",
  "cniVersion": "0.3.1",
  "plugins": [
    {
      "type": "flannel",
      "delegate": {
        "hairpinMode": true,
        "isDefaultGateway": true
      }
    },
    {
      "type": "portmap",
      "capabilities": {
        "portMappings": true
      }
    }
  ]
}
```

- `name`: network ka naam.
- `cniVersion`: contract ka version.
- `plugins[0].type`: **asli jawab**, Flannel.
- `hairpinMode`: Pod apni hi Service ke through khud tak pahunch sake.
- `isDefaultGateway`: bridge hi bahar ka gate.
- `portmap`: `hostPort` ka kaam.

Dekho `plugins` ek **list** hai. `.conflist` matlab chain. Pehle Flannel network deta hai, phir portmap ports jodta hai. Assembly line jaisa.

## 💻 Practical / Terminal Touch

Exam mode! Timer lagao, 3 minute. Apne node par:

```bash
sudo ss -plnt | grep -E '6443|2379|2380|10250|10257|10259'
sudo ls /etc/cni/net.d/
sudo cat /etc/cni/net.d/* | grep '"type"'
```

Sawaal: 1. Kaunsa CNI hai? 2. Scheduler kis port par? 3. Kya etcd bahar ke liye khula hai?

Expected result: pehli `type` line mein CNI ka naam. Scheduler `127.0.0.1:10259`, yaani sirf usi machine se, jo sahi hai. etcd `127.0.0.1` aur node ke IP par, isliye firewall zaroori.

## 🎯 Summary & Outro

Rapid fire, 3 second har sawaal: API server? **6443.** kubelet? **10250.** etcd peer? **2380.** NodePort? **30000 se 32767.** Active CNI config? **`/etc/cni/net.d`.**

> 🎤 **Cue:** Har sawaal ke baad 3 second pause, phir answer.

Quick recap question: inme se kaunse do ports sirf control plane ke andar rehne chahiye, internet par kabhi nahi? Comment karo.

> 🎤 **Cue:** Answer: 2379 aur 2380.

Aaj humne ports, Linux commands aur CNI inspection cover kar liya hai.

**Sahi darwaza pata ho, toh aadhi problem khud khul jaati hai.**

Agle video mein darwaze band karna seekhenge: Network Policies. Subscribe, milte hain!
