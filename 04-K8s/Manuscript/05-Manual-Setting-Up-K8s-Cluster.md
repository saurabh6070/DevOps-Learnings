# 🎬 kubeadm se Apna Kubernetes Cluster Banao — Manuscript

> **Source:** [05-Manual-Setting-Up-K8s-Cluster.md](../05-Manual-Setting-Up-K8s-Cluster.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. EKS par ek command do aur cluster ready. Kitna aasaan! Par jis din wo toota, us din kaun theek karega? Wahi, jisne kabhi cluster apne haathon se banaya hai.

UPI jaise systems, banks, aur bohot si companies apne data center mein cluster khud chalati hain. Aur CKA exam bhi aapse yahi maangta hai. Toh aaj hum engine khol kar, ek ek part jodenge.

## 💡 Core Concept (What)

**kubeadm** ek official tool hai jo Kubernetes cluster khada karta hai. VM aap doge, baaki setup wo karega.

Aaj ki analogy: **ek naya ghar banana**.

- Kernel settings: zameen taiyaar karna
- containerd: bijli ka connection
- kubelet, kubeadm, kubectl: mistri aur unke auzaar
- `kubeadm init`: main ghar
- Calico: andar ki sadkein
- `kubeadm join`: naye kamre jodna

> 🖥️ **Screen:** [05-kubeadm-cluster-setup.gif](../images/05-kubeadm-cluster-setup.gif)

Poora order yaad kar lo: **taiyaari, init, network, join.**

## 🤔 Why manual?

- Har part ka role samajh aata hai.
- Toote toh pata hota hai kahan dekhna hai.
- On-premise mein managed service hoti hi nahi.
- CKA exam ki taiyaari.

## 🏗️ Architecture / Deep Dive

### 1. Prerequisites

Master ke liye ek Ubuntu 24.04 EC2 instance, kam se kam 2 CPU aur 2 GB RAM. Workers ke liye alag instances, same VPC aur subnet mein.

Security group mein ye ports:

- **6443:** API server
- **10250:** kubelet
- **30000 se 32767:** NodePort services, master aur worker dono par

Note mein 10255 bhi hai. Wo kubelet ka purana read-only port hai jisme koi login nahi hota. kubeadm ise band rakhta hai, toh aapko kholna nahi chahiye.

Aur do cheezein jodna. Calico ke liye nodes ke beech BGP ka TCP port 179 aur IP-in-IP protocol allow karna. Practice mein aasaan tareeka: security group ko khud apne aap se saara traffic allow kar do. 6443 aur NodePort ko sirf apne IP ke liye kholo.

⚠️ Do ya teen EC2 instances ka bill banta hai. Practice ke baad terminate karna mat bhoolna!

### 2. Zameen taiyaar: Kernel modules aur networking

> 🎤 **Cue:** Bolo: "Steps 2, 3 aur 4 master aur har worker, **dono** par chalane hain."

Shuru karne se pehle swap band honi chahiye, kyunki kubelet default mein swap ke saath start nahi hota. EC2 Ubuntu mein aksar band hi hoti hai: `sudo swapoff -a`.

```bash
sudo modprobe overlay
sudo modprobe br_netfilter

cat <<EOF | sudo tee /etc/modules-load.d/containerd.conf
overlay
br_netfilter
EOF

cat <<EOF | sudo tee /etc/sysctl.d/kubernetes.conf
net.bridge.bridge-nf-call-ip6tables = 1
net.bridge.bridge-nf-call-iptables = 1
net.ipv4.ip_forward = 1
EOF

sudo sysctl --system
```

`overlay` container images ki layers ke liye hai. `br_netfilter` se bridge ka traffic iptables tak jaata hai, warna Service rules kaam nahi karenge. `modprobe` abhi load karta hai, aur file reboot ke baad load karwati hai. `ip_forward` matlab ye machine doosron ke packets aage bhej sakti hai. Aur `sysctl --system` sab settings turant lagu karta hai.

### 3. Bijli ka connection: containerd

```bash
sudo apt install -y curl gnupg2 software-properties-common apt-transport-https ca-certificates
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmour -o /etc/apt/trusted.gpg.d/docker.gpg
sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable"
sudo apt update
sudo apt install -y containerd.io
```

Tools install, phir Docker ki repository ki key, phir repository, phir `containerd.io`. Hum Docker nahi, sirf containerd le rahe hain.

Ab iska config:

```bash
containerd config default | sudo tee /etc/containerd/config.toml >/dev/null 2>&1
sudo sed -i 's/SystemdCgroup \= false/SystemdCgroup \= true/g' /etc/containerd/config.toml
sudo systemctl restart containerd
sudo systemctl enable containerd
```

Ye `sed` wali line sabse zyada log bhoolte hain! kubelet aur containerd, dono ka cgroup driver same hona chahiye: systemd. Ek ghar ke do managers alag alag hisaab likhenge, toh gadbad pakki hai. Pods baar baar restart honge.

Confirm karo:

```bash
grep SystemdCgroup /etc/containerd/config.toml
```

`true` dikhna chahiye.

### 4. Mistri aur auzaar: kubelet, kubeadm, kubectl

```bash
echo "deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.30/deb/ /" | sudo tee /etc/apt/sources.list.d/kubernetes.list
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.30/deb/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
sudo apt update
sudo apt install -y kubelet kubeadm kubectl
sudo apt-mark hold kubelet kubeadm kubectl
```

⚠️ Yahan `v1.30` likha hai, aur ye version ab support se bahar hai. kubernetes.io ke releases page par jaakar supported version dekho, aur **dono** lines mein wahi daalo.

Teeno ka kaam alag hai. `kubeadm` cluster banata hai. `kubelet` har node par Pods chalata hai. `kubectl` se aap baat karte ho.

Aur `apt-mark hold` kyun? Taaki `apt upgrade` galti se Kubernetes ka version na badal de. Cluster upgrade planning se hota hai, surprise se nahi.

### 5. Main ghar: kubeadm init

> 🎤 **Cue:** Zor dekar bolo: "Ye sirf **master** par!"

```bash
sudo kubeadm init --apiserver-advertise-address=<MASTER_PRIVATE_IP> --pod-network-cidr=10.244.0.0/16 --v=5
```

`--apiserver-advertise-address` matlab API server is IP par milega; private IP daalna. `--pod-network-cidr` matlab Pods ko is range se IP milenge. `--v=5` matlab detail mein logs.

Note mein `--ignore-preflight-errors=all` bhi hai. Main ise **nahi** lagane ki salah doonga. Ye saari warnings chhupa deta hai, jaise kam CPU ya swap on. Pehle bina iske chalao, error padho, theek karo.

Output mein sabse neeche ek `kubeadm join` command milegi. **Copy karke rakh lo!** Workers ke liye chahiye. Is token ko password ki tarah sambhaalna.

Ab kubectl ko chaabi do:

```bash
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```

`admin.conf` cluster ki master key hai. Kisi ko mat dena, Git mein mat daalna.

### 6. Check karo

```bash
kubectl get pods -n kube-system
kubectl get nodes
curl http://127.0.0.1:10248/healthz
```

Node `NotReady` dikhega, aur CoreDNS `Pending`. Ghabrao mat, ye normal hai! Andar ki sadkein, yaani network, abhi bani nahi. Aur aakhri command kubelet ki health check hai, `ok` aana chahiye.

🗣️ Node NotReady kyun hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: CNI plugin install nahi hua.

### 7. Andar ki sadkein: Calico

```bash
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.25.0/manifests/calico.yaml
```

v3.25.0 purana hai. Calico ki website par apne Kubernetes version ke saath tested version dekh lena.

Ab CIDR. Calico kubeadm wale cluster mein Pod network range khud pehchaan leta hai. Phir bhi khud set karna ho, toh setting ka naam hai `CALICO_IPV4POOL_CIDR`. Note ise ConfigMap mein dikhata hai, par manifest mein ye `calico-node` DaemonSet ka environment variable hai:

```yaml
- name: CALICO_IPV4POOL_CIDR
  value: "10.244.0.0/16"
```

Ye comment mein hota hai. Manifest download karke, comment hatakar, **apply karne se pehle** badlo. Value wahi, jo `kubeadm init` mein di thi.

### 8. Post-setup checks

```bash
kubectl get pods -n kube-system
kubectl get nodes
netstat -anp | grep kubelet | grep -iv stream
```

Ab sab `Running`, aur node `Ready`. 🎉 Teesri command batati hai kubelet kaunse ports par sun raha hai. `sudo` ke saath chalao. `netstat` nahi mila toh `sudo ss -tlnp | grep kubelet`.

### 9. Naye kamre: Worker nodes

Worker par steps 2, 3 aur 4 dobara karo: kernel modules, containerd, kubelet-kubeadm-kubectl. Bilkul same commands. `kubeadm init` **nahi** karna!

Phir wo copy ki hui command:

```bash
sudo kubeadm join <MASTER_PRIVATE_IP>:6443 --token <TOKEN> \
    --discovery-token-ca-cert-hash sha256:<HASH>
```

Token worker ki entry pass hai. Hash se worker check karta hai ki ye asli master hi hai.

Token kho gaya ya 24 ghante mein expire ho gaya? Master par ye chalao:

```bash
kubeadm token create --print-join-command
```

Phir master par `kubectl get nodes`. Worker dikhega, aur thodi der mein `Ready`.

### 10. Pod ko network kaise milta hai?

> 🖥️ **Screen:** [05-calico-pod-interface.gif](../images/05-calico-pod-interface.gif)

Calico ek CNI plugin hai. Networking bhi deta hai aur network policy bhi. Flow dekho:

1. kubelet ne containerd se bola, Pod ka sandbox banao.
2. containerd ne Calico plugin ko call kiya.
3. Calico ne ek **veth pair** banaya. Ise do siron wali virtual cable samjho.
4. Ek sira Pod ke andar, naam `eth0`. Isko IP mila Pod range se. IP baantne wala hissa IPAM kehlata hai.
5. Doosra sira host par, naam `cali` se shuru.
6. Node par ek route bana: is Pod IP ka traffic is cable par bhejo.

Purani diagrams mein bridge dikhta hai, par Calico default mein bridge use **nahi** karta, seedha routes use karta hai.

Alag nodes ke beech Calico **BGP** se routes share karta hai, aur zaroorat ho toh IP-in-IP ya **VXLAN** ka tunnel banata hai. Aur aap jo NetworkPolicy likhoge, uske ingress aur egress rules bhi Calico hi lagu karega.

Khud dekho:

```bash
kubectl get pods -o wide
ip a
kubectl exec -it <pod> -- ip addr show eth0
```

`-o wide` mein Pod IP. Node par `ip a` mein `cali...` interfaces. Aur Pod ke andar `eth0` par wahi IP.

## 💻 Practical / Terminal Touch

Cluster ka final test:

```bash
kubectl create deployment web --image=nginx --replicas=2
kubectl get pods -o wide
kubectl delete deployment web
```

Expected result: dono Pods `Running`, IP `10.244` se shuru, aur Pods worker par. Master par kyun nahi? Kyunki master par ek taint laga hota hai. Uska poora video aayega!

Setup bigad gaya? Us node par `sudo kubeadm reset` chalakar phir se shuru kar sakte ho. ⚠️ Ye node ka cluster data mita deta hai, isliye sirf practice machine par.

## 🎯 Summary & Outro

Quick recap question: `kubeadm init` kahan chalta hai aur `kubeadm join` kahan? Type in the chat!

> 🎤 **Cue:** Answer: init master par, join worker par.

Aaj humne kernel settings, containerd, kubeadm, Calico aur worker join, poora cluster cover kar liya hai.

**Jo cluster aapne khud banaya, uski error aapko kabhi darayegi nahi.**

Agle video mein iska ulta: AWS sab karega, EKS. Like, subscribe, aur EC2 band karna mat bhoolna!
