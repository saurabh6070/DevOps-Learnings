# 🎬 Minikube Setup: Aapka Pehla Kubernetes Cluster — Manuscript

> **Source:** [03-Setting-Minikube.md](../03-Setting-Minikube.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Car seekhne ke liye koi seedha highway par nahi jaata. Pehle khaali ground mein practice karte hain. Kubernetes ke liye wo khaali ground hai **Minikube**.

Netflix ke paas hazaaron nodes honge. Aapko shuru karne ke liye sirf ek chahiye. Agle 15 minute mein aapka apna cluster chal raha hoga. Terminal khol lo!

## 💡 Core Concept (What)

Minikube ek halka Kubernetes hai jo aapki machine par **single-node cluster** chalata hai. Ek hi node par dimaag bhi aur muscle bhi.

Ise ek **driving simulator** samjho. Steering wahi, brake wahi, gear wahi. Par galti karoge toh kisi ka nuksaan nahi hoga. Reset karo, phir se chalao.

> 🖥️ **Screen:** [03-minikube-layout.png](../images/03-minikube-layout.png)

Docker driver ke saath poora cluster ek hi container ke andar chalta hai. Hai na mazedaar?

## 🤔 Why

- **Free:** apne laptop par koi bill nahi.
- **Fast:** kuch minute mein ready.
- **Safe:** toot gaya toh delete karke naya bana lo.
- **Asli `kubectl`:** jo yahan seekhoge, wahi EKS par chalega.

Production ke liye ye nahi hai. Wahan EKS, GKE ya kubeadm cluster lagta hai.

## 🏗️ Architecture / Deep Dive

### 1. Kya kya chahiye?

- Ek AWS EC2 Ubuntu VM, t2.medium ya usse bada
- Security group mein SSH, yaani port 22, sirf aapke IP ke liye
- Kam se kam 2 CPU aur 4 GB RAM

⚠️ Ruko! t2.medium free tier mein nahi hai, iska paisa lagta hai. Kaam khatam hote hi instance stop ya terminate karna. Aapke laptop mein 4 GB RAM khaali hai, toh wahin chala lo, bilkul free.

### 2. Dependencies install karo

```bash
sudo apt update -y
sudo apt install -y curl wget apt-transport-https ca-certificates software-properties-common
sudo apt install -y docker.io
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker $USER && newgrp docker
```

Ek ek karke. Pehle package list update. Phir zaroori tools. Phir Docker. `enable` matlab reboot ke baad khud chalega, `start` matlab abhi chalu karo.

Aakhri line dhyan se: ye aapko docker group mein daalti hai, taaki har baar `sudo` na lagana pade. `newgrp docker` se ye turant lagu ho jaata hai. ⚠️ Docker group ka member lagbhag root jitna powerful hota hai, toh shared server par soch samajhkar.

### 3. Minikube install karo

```bash
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
minikube version
```

Download karo, sahi jagah rakho, aur version check karo. Version dikha? Perfect. ARM machine hai toh `arm64` wali file lena.

### 4. kubectl install karo

Minikube simulator hai, toh `kubectl` uska steering hai.

```bash
curl -LO "https://dl.k8s.io/release/$(curl -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
kubectl version --client
```

Pehli line khud latest stable version dhoondti hai. `chmod +x` se file chalne layak banti hai. `mv` se wo PATH mein aa jaati hai.

> 🎤 **Cue:** Note mein `kubectl version --client --short` hai. `--short` flag naye kubectl mein hata diya gaya hai, isliye bina uske chalao.

### 5. Ignition on!

```bash
minikube start --driver=docker
```

Pehli baar thoda time lagega, kyunki image download hoti hai. Chai pi lo.

> 🖥️ **Screen:** minikube start ka live output dikhao

Ab check karo:

```bash
kubectl get nodes
kubectl get pods -n kube-system
```

Ek node dikhna chahiye, status `Ready`. Aur `kube-system` mein apiserver, etcd, scheduler, controller-manager, coredns. Pichle video mein jo log padhe the, aaj wo saamne khade hain!

🗣️ Aapke node ka STATUS kya aa raha hai? Type in the chat!

> 🎤 **Cue:** `NotReady` kehne walon ko bolo: ek minute ruko, phir `minikube status` aur `minikube logs` dekho.

### 6. Addons: Extra features

```bash
minikube addons enable dashboard
minikube addons enable ingress
```

`dashboard` browser wala UI hai. `ingress` se ek hi entry point par multiple apps chalengi. Dashboard kholne ke liye:

```bash
minikube dashboard
```

EC2 par ho toh wahan browser nahi hai. Tab `minikube dashboard --url` se URL lo, aur SSH port forwarding se apne laptop par kholo. Dashboard ko seedha internet par open mat karna!

### 7. Auto-start: Reboot ke baad khud chale

⚠️ VM band hui, toh Minikube bhi band. Reboot ke baad khud start karna padta hai. Isko automate karne ke liye ek systemd service banate hain:

```bash
sudo tee /etc/systemd/system/minikube.service <<EOF
[Unit]
Description=Minikube Kubernetes Cluster
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/bin/minikube start --driver=docker
ExecStop=/usr/local/bin/minikube stop
User=ubuntu

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable minikube
sudo systemctl start minikube
```

`After` aur `Requires` bolte hain, pehle Docker chalega. `User=ubuntu` kyunki Docker driver ko root se chalana mana hai.

Aur `Type=oneshot` kyun? Kyunki `minikube start` apna kaam karke band ho jaata hai. Note mein `Restart=always` hai. Uske saath systemd sochega ki service mar gayi, aur use baar baar start karta rahega. `oneshot` aur `RemainAfterExit` se ye problem nahi aati.

## 💻 Practical / Terminal Touch

Ab apni pehli app chalao:

```bash
kubectl create deployment hello --image=nginx
kubectl expose deployment hello --port=80 --type=NodePort
minikube service hello --url
```

Expected result: ek URL milega. VM par doosra terminal kholkar `curl` karo us URL par, "Welcome to nginx!" aayega. 🎉

Safai bhi seekho:

```bash
minikube stop      # cluster band, data safe
minikube delete    # cluster poora khatam
```

⚠️ `delete` ke baad cluster ka sab kuch chala jaata hai. Aur EC2 use kiya hai toh instance bhi band karna, warna bill chalta rahega!

## 🎯 Summary & Outro

Quick recap question: `minikube stop` aur `minikube delete` mein kya fark hai? Comment karo.

Aaj humne Docker, Minikube, kubectl, addons aur auto-start, sab cover kar liya hai.

**Simulator ab aapke paas hai. Jitna crash karoge, utna seekhoge.**

Agle video mein asli gaadi: kubeadm se manual cluster, master aur worker ke saath. Subscribe karo, milte hain!
