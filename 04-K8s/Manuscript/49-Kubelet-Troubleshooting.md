# 🎬 Kubelet Troubleshooting: Jab Captain Hi Chup Ho — Manuscript

> **Source:** [49-Kubelet-Troubleshooting.md](../49-Kubelet-Troubleshooting.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Aapne Zomato ka restaurant call kiya. Koi phone nahi utha raha. Restaurant band hai? Khaana jal raha hai? Ya bas phone ka wire nikla hai?

`kubectl get nodes`, aur ek node: `NotReady`. Bilkul wahi haal! Aaj pata karenge ki wire kahan nikla hai.

## 💡 Core Concept (What)

Kubelet har node ka **restaurant manager** hai.

- Head office, yaani API server, se order leta hai.
- Kitchen, yaani container runtime, ko bolta hai "banao".
- Head office ko report karta hai "sab theek hai".

Manager aur kitchen ke beech ek **intercom** hai: **CRI socket**. Aaj ka hero yahi hai.

## 🤔 Why

- Node `NotReady`.
- Pods `ContainerCreating` mein atke.
- `kubectl` khud kaam nahi kar raha.

Teeno mein raasta kubelet se hokar jaata hai.

## 🧬 Variations: Cluster kaise bana tha?

> 🖥️ **Screen:** [49-control-plane-as-pods-or-services.png](../images/49-control-plane-as-pods-or-services.png)

- **kubeadm:** control plane static Pods mein. `kubectl logs` ya `crictl`.
- **Haath se:** Linux services. `systemctl` aur `journalctl`.

Pehle ye pata karo, warna galat jagah dhoondte rahoge. Aur kubelet **dono** mein Linux service hota hai.

## 🏗️ Architecture / Deep Dive

### 1. Control plane Pods mein hai

```bash
kubectl get pods -n kube-system
kubectl logs kube-apiserver-master -n kube-system
```

Naam ke end mein node ka naam hota hai, apna wala dekho. Logs mein certificate, port, ya etcd ke errors milenge.

Par API server hi mara ho toh `kubectl` bhi mara! Tab node par:

```bash
sudo crictl ps -a | grep kube-apiserver
sudo crictl logs <container-id>
```

Ya `/var/log/pods/` mein files.

### 2. Control plane services mein hai

Master par:

```bash
service kube-apiserver status
service kube-controller-manager status
service kube-scheduler status
```

Worker par:

```bash
service kubelet status
service kube-proxy status
```

kubeadm cluster mein kube-proxy service nahi, **DaemonSet** hota hai. "Unit not found" aaye toh ghabrana nahi.

### 3. journalctl: Manager ki diary

```bash
sudo journalctl -u kube-apiserver
sudo journalctl -u kubelet
sudo journalctl -u kube-proxy
sudo journalctl -u kube-controller-manager
sudo journalctl -u kube-scheduler
```

- `-u`: kiski diary.
- `-f`: live dekho.
- `--since "10 min ago"`: sirf abhi abhi ki.

Tip: aakhri error nahi, **pehla** error dhoondo. Baaki aksar uske bachche hote hain.

🗣️ API server down hai. `kubectl logs` chalega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi. Node par jaakar `crictl` ya `journalctl`.

### 4. 🔌 Intercom toota: CRI socket

> 🖥️ **Screen:** [49-kubelet-runtime-socket.gif](../images/49-kubelet-runtime-socket.gif)

**Nishaani, diary mein:**

- `Failed to connect to container runtime`
- `context deadline exceeded`
- `rpc error: code = Unavailable`

**Kaunse runtime ka kaunsa socket:**

- containerd: `unix:///run/containerd/containerd.sock`
- CRI-O: `unix:///var/run/crio/crio.sock`
- cri-dockerd: `unix:///run/cri-dockerd.sock`

**Jaanch:**

```bash
cat /var/lib/kubelet/kubeadm-flags.env
sudo systemctl status kubelet
sudo journalctl -u kubelet -f
ls -l /run/containerd/containerd.sock
sudo systemctl status containerd
```

Paanch sawaal: kubelet kaunsa number mila raha hai? Kubelet zinda? Kya keh raha hai? Socket file hai? Kitchen khula hai?

> 🎤 **Cue:** Naye versions mein socket ka path `/var/lib/kubelet/config.yaml` ke `containerRuntimeEndpoint` mein bhi ho sakta hai. Dono dekho.

**Ilaaj:**

```bash
sudo systemctl restart containerd
sudo systemctl restart kubelet
```

Order: pehle kitchen, phir manager. Chalte containers aam taur par containerd restart se nahi marte.

Phir bhi nahi? Teen cheezein:

- `--container-runtime-endpoint` ka path galat.
- Socket ki permission, ya purani bachi hui file.
- **cgroup driver mismatch:** kubelet `systemd` bole, containerd `cgroupfs`. Do managers, do alag register. Dono same karo.

### 5. Checklist

- `kubectl get nodes`: `Ready`?
- `kubectl get pods -n kube-system`: sab `Running`?
- `systemctl status kubelet`: active?
- `journalctl -u kubelet -f`: ek hi error baar baar?
- `systemctl status containerd`: swasth?
- Socket path match?
- **Certificate expire** toh nahi? kubeadm mein `kubeadm certs check-expiration`. Saal bhar purane cluster ka classic!

Aur ek chhupa rustam: **swap**. Reboot ke baad swap on ho gaya, toh default settings mein kubelet start nahi hota.

## 💻 Practical / Terminal Touch

Intercom khud todo:

```bash
minikube start -p kitchen --container-runtime=containerd
minikube ssh -p kitchen -- "sudo systemctl stop kubelet"
sleep 60
kubectl get nodes

minikube ssh -p kitchen -- "sudo systemctl status kubelet --no-pager | head -5"
minikube ssh -p kitchen -- "sudo systemctl start kubelet"
sleep 20
kubectl get nodes
minikube ssh -p kitchen -- "sudo journalctl -u kubelet -n 5 --no-pager"

minikube delete -p kitchen
```

Expected result: ek minute mein `NotReady`. Start karte hi `Ready`. Aur maze ki baat: manager gaya tha, phir bhi kitchen ke containers chal rahe the, isliye `kubectl` kaam karta raha!

## 🎯 Summary & Outro

Quick recap question: node `NotReady`, kubelet active hai. Agla kise check karoge? Type in the chat!

> 🎤 **Cue:** Answer: container runtime aur uska socket, saath mein kubelet ke logs.

Aaj humne Pods vs services, journalctl, CRI socket aur poori checklist cover kar liya hai.

**`kubectl` jahan khatam hota hai, asli troubleshooting wahin se shuru hoti hai.**

Agle video mein scheduler ka dimaag khol kar dekhenge. Like, subscribe, milte hain!
