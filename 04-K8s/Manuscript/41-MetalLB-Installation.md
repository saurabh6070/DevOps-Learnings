# 🎬 MetalLB: Bina Cloud ke LoadBalancer — Manuscript

> **Source:** [41-MetalLB-Installation.md](../41-MetalLB-Installation.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. AWS par `type: LoadBalancer` likha, do minute mein IP mil gaya. Wahi YAML apne office ke server par lagaya... `EXTERNAL-IP: <pending>`. Ek ghanta. Ek din. Pending!

Galti aapki nahi hai. Cloud mein koi hai jo IP deta hai. Aapke paas wo koi nahi hai. Aaj use hire karte hain: **MetalLB**.

## 💡 Core Concept (What)

MetalLB bare-metal, yaani apne hardware wale cluster ko LoadBalancer deta hai.

Aaj ki analogy: **apartment ki parking**.

- **IPAddressPool:** khaali parking slots ki list.
- **Controller:** office wala, jo slot number deta hai.
- **Speaker:** gate par khada aadmi, jo chillata hai, "240 number? Idhar!"

## 🤔 Why

- Cloud nahi, par LoadBalancer Service chahiye.
- NodePort ke ajeeb ports nahi, seedha 80 aur 443.
- Home lab aur data center, dono mein.
- Ingress controller ko asli IP chahiye.

## 🧬 Variations: Do modes

- **Layer 2:** simple, router ko chhedna nahi. Ek IP ka saara traffic **ek hi node** par aata hai, wo mara toh doosra le leta hai. Yaani failover hai, node level ka load balancing nahi. Home lab ke liye best.
- **BGP:** router ke saath baat. Traffic sach mein kai nodes par. Production, par BGP wala router chahiye.

## 🏗️ Architecture / Deep Dive

### 1. Layer 2 ka jaadu

> 🖥️ **Screen:** [41-metallb-layer2.gif](../images/41-metallb-layer2.gif)

1. LoadBalancer Service bani, `pending`.
2. Controller ne pool se `192.168.1.240` diya.
3. Client ne network par poocha, "240 kiska hai?" Ye **ARP** hai.
4. Ek speaker bola, "Mera, ye raha MAC address."
5. Traffic us node par.
6. Node ke rules ne Pod tak pahunchaya.

### 2. Taiyaari

- Bare-metal ya on-prem cluster. Note v1.13+ likhta hai, naye MetalLB ke liye docs ki compatibility dekho.
- LAN ke kuch **khaali** IP, jo DHCP kisi ko na de.
- `kubectl` admin access.
- CNI: Flannel, Calico, Cilium sab chalte hain, docs mein khaas notes dekho.

**kube-proxy IPVS mode mein hai?** Tab strict ARP zaroori:

```bash
kubectl edit configmap -n kube-system kube-proxy
```

`strictARP: true` karo. Ya ek saath:

```bash
kubectl get configmap kube-proxy -n kube-system -o yaml | \
sed -e "s/strictARP: false/strictARP: true/" | \
kubectl apply -f - -n kube-system
```

Kyun? Warna har node bolega "240 mera hai!" Sabke chillane se confusion. iptables mode mein ye step nahi chahiye.

### 3. Install, teen mein se ek

**Manifest:**

```bash
kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/v0.14.8/config/manifests/metallb-native.yaml
```

`v0.14.8` ki jagah current release daalo.

**Helm:**

```bash
helm repo add metallb https://metallb.github.io/metallb
helm repo update
kubectl create namespace metallb-system
helm install metallb metallb/metallb -n metallb-system
```

Pod Security laga ho toh namespace ko `privileged` label dena padta hai, warna speaker start nahi hoga.

**Kustomize:**

```bash
kubectl apply -k "github.com/metallb/metallb/config/native?ref=v0.14.8"
```

Quotes zaroor, warna zsh `?` par naaraz ho jaata hai.

**Check:**

```bash
kubectl get pods -n metallb-system
```

Ek `controller`, aur har node par ek `speaker`.

### 4. Pool banao

```yaml
apiVersion: metallb.io/v1beta1
kind: IPAddressPool
metadata:
  name: first-pool
  namespace: metallb-system
spec:
  addresses:
    - 192.168.1.240-192.168.1.250
```

```bash
kubectl apply -f ipaddresspool.yaml
```

⚠️ Ye IP office ke printer ya kisi laptop ke na hon! Router mein DHCP range se bahar rakho. Do cars, ek slot, jhagda pakka.

### 5. Elaan karo: Layer 2

```yaml
apiVersion: metallb.io/v1beta1
kind: L2Advertisement
metadata:
  name: l2-advert
  namespace: metallb-system
spec:
  ipAddressPools:
    - first-pool
```

```bash
kubectl apply -f l2advertisement.yaml
```

Pool hai par ye nahi? IP mil jayega, par koi pahunch nahi payega. Slot mila, gate wala chup hai!

🗣️ EXTERNAL-IP mil gaya, par browser timeout. Kaunsa object bhoole? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: L2Advertisement, ya BGPAdvertisement.

### 6. Production: BGP

```yaml
apiVersion: metallb.io/v1beta2
kind: BGPPeer
metadata:
  name: sample-peer
  namespace: metallb-system
spec:
  myASN: 64500
  peerASN: 64501
  peerAddress: 192.168.1.1
---
apiVersion: metallb.io/v1beta1
kind: BGPAdvertisement
metadata:
  name: bgp-advert
  namespace: metallb-system
spec:
  ipAddressPools:
    - first-pool
```

```bash
kubectl apply -f bgpadvertisement.yaml
```

`myASN` aapka number, `peerASN` router ka, `peerAddress` router ka IP. Router par bhi yahi ulta set hona chahiye, network team ke saath milkar. Note mein BGPPeer `v1beta1` hai, naye versions mein `v1beta2`.

### 7. Test

```bash
kubectl create deployment nginx-demo --image=nginx
kubectl expose deployment nginx-demo --port=80 --type=LoadBalancer
kubectl get svc nginx-demo
```

`EXTERNAL-IP: 192.168.1.240`. Pending gayab! Browser mein kholo, nginx.

### 8. Troubleshooting

- **`<pending>`:** pool nahi, ya pool khatam.
- **IP hai, pahunch nahi:** advertisement nahi, ya IPVS mein strict ARP band.
- **Speaker crash:** logs dekho, RBAC ya port conflict.
- **Duplicate IP:** DHCP se takraav.
- **BGP down:** ASN ya IP mismatch.

```bash
kubectl logs -n metallb-system -l app=metallb,component=speaker
kubectl logs -n metallb-system -l app=metallb,component=controller
```

Helm install mein labels alag hote hain, `app.kubernetes.io/component=speaker`.

### 9. Hatana

⚠️ Isse saari LoadBalancer Services ka bahar ka IP band ho jayega.

```bash
# Manifest se lagaya tha
kubectl delete -f https://raw.githubusercontent.com/metallb/metallb/v0.14.8/config/manifests/metallb-native.yaml

# Helm se lagaya tha
helm uninstall metallb -n metallb-system
kubectl delete namespace metallb-system
```

## 💻 Practical / Terminal Touch

Minikube mein ye addon hai:

```bash
minikube start -p metal
minikube addons enable metallb -p metal
minikube ip -p metal
```

`minikube ip` jo aaye, maan lo `192.168.49.2`, toh pool usi range mein lo:

```bash
minikube addons configure metallb -p metal
# Start: 192.168.49.240   End: 192.168.49.250

kubectl create deployment nginx-demo --image=nginx
kubectl expose deployment nginx-demo --port=80 --type=LoadBalancer
kubectl get svc nginx-demo
minikube ssh -p metal -- curl -sI http://192.168.49.240

minikube delete -p metal
```

Expected result: `EXTERNAL-IP` `192.168.49.240` aur `HTTP/1.1 200 OK`. Addon ka version purana ho sakta hai, isliye CRDs production jaise na dikhein. Mac ya Windows par Docker driver mein browser se seedha IP nahi khulega, isliye `minikube ssh` se test kiya.

## 🎯 Summary & Outro

Quick recap question: Layer 2 mode mein ek IP ka traffic kitne nodes par aata hai? Type in the chat!

> 🎤 **Cue:** Answer: ek.

Aaj humne controller, speaker, pool, Layer 2 aur BGP cover kar liya hai.

**Cloud ki suvidha jaadu nahi hai. Kisi ne wo software likha hai, aur aap bhi chala sakte ho.**

Agle video mein Kubernetes ka app store: Helm! Like, subscribe, milte hain!
