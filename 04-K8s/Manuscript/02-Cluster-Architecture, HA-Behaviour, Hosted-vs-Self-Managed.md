# 🎬 High Availability aur Managed vs Self-Managed Kubernetes — Manuscript

> **Source:** [02-Cluster-Architecture, HA-Behaviour, Hosted-vs-Self-Managed.md](<../02-Cluster-Architecture, HA-Behaviour, Hosted-vs-Self-Managed.md>)
> **Pehle dekho:** [Kubernetes Introduction, Part 1](01-Introduction-Part-1.md). Har component wahan detail mein hai.

## 🎬 Hook

Hey everyone! Welcome to my channel. Socho IPL final chal raha hai, last over, aur streaming app band ho jaye. Crore log ek saath gaali denge!

Isliye badi companies ek hi cheez par focus karti hain: kuch bhi mare, service chalti rahe. Pichle video mein humne Kubernetes ka dimaag dekha, control plane. Aaj ka sawaal hai: **agar wo dimaag hi band ho jaye toh?**

## 💡 Core Concept (What)

Ek control plane matlab ek hi manager. Wo beemar pada toh naya kaam ruk gaya. Isliye hum multiple control planes rakhte hain. Ise **High Availability**, yaani HA, kehte hain.

Aaj ki analogy: **ek hospital**. Reception par teen log baithe hain, teeno ek saath patients lete hain. Par operation ka head surgeon ek hi hota hai, baaki do ready khade rehte hain. Kubernetes mein bhi bilkul yahi do pattern hain:

- **Active-Active:** sab ek saath kaam karte hain.
- **Active-Standby:** ek kaam karta hai, baaki intezaar.

## 🤔 Why

- Ek master mara toh bhi `kubectl` chalna chahiye.
- Naye Pods schedule hone chahiye.
- etcd ka data ek hi machine par nahi hona chahiye.
- Upgrade karte waqt cluster band na ho.

Ek important baat: control plane band hone par aapke chalte hue Pods turant nahi marte. Wo chalte rehte hain. Bas naya deploy, scaling aur kisi mare hue node ke Pods ki recovery ruk jaati hai.

## 🧬 Variations / Types: Khud banao ya ready-made lo?

Biryani khani hai. Do options hain: ghar par banao ya order karo. Kubernetes mein bhi yahi hai.

**Ghar par banana, yaani Turnkey ya self-hosted.** Sab aapka:

- VMs aap banaoge.
- VMs configure aap karoge.
- Scripts ya tools se cluster aap deploy karoge.
- Maintenance bhi aapki.

Note ke examples: AWS par kOps, self-hosted OpenShift, Cloud Foundry Container Runtime, VMware Cloud PKS aur Vagrant. Inme se kuch purane products hain, toh naya project shuru karne se pehle unka current status check karna. kOps aur OpenShift aaj bhi common hain.

**Order karna, yaani Hosted ya managed service:**

- Kubernetes ek service ki tarah milta hai.
- VMs provider deta hai.
- Kubernetes provider install aur manage karta hai.
- Neeche ka infrastructure bhi provider dekhta hai.

Examples: Google ka GKE, Azure ka AKS, Amazon ka EKS, aur OpenShift Online.

Kaunsa lena chahiye? Team chhoti hai, jaldi chalu karna hai, toh managed. Full control ya on-premise ka rule hai, toh self-managed. Ek baat clear rakhna: managed mein bhi aapki apps, RBAC aur upgrades ki planning aapki hi zimmedari hai.

## 🏗️ Architecture / Deep Dive

### 1. Do minute ka revision

Head office mein paanch log. **API server** reception. **etcd** register, jiska backup hum `etcdctl snapshot save` se lete hain. **Scheduler** node chunta hai. **Controller manager** desired state banaye rakhta hai. **Cloud controller manager** cloud se baat karta hai.

Node par teen: **kubelet**, **kube-proxy**, aur **container runtime**. Aur add-ons: CoreDNS, Dashboard, Metrics Server, logging aur CNI.

Ek chhota test:

```bash
kubectl get pods
```

🗣️ Ye command seedha kis component ke paas jaati hai? Chat mein answer likho!

> 🎤 **Cue:** 5 second ruko. Answer: API server, `GET /api/v1/namespaces/default/pods`.

### 2. Teen masters, kubelet kis se baat karega?

> 🖥️ **Screen:** [02-ha-control-plane.png](../images/02-ha-control-plane.png)

API servers **Active-Active** hain. Teeno jaage hue hain, teeno requests lete hain. Unhe aapas mein poochna nahi padta, kyunki asli data etcd mein hai.

Toh kubelet kisko call kare? Kisi ek ko nahi! Beech mein ek **Load Balancer** hota hai. kubelet hamesha usi ek address par jaata hai. Ek API server mara, toh load balancer traffic baaki do ko bhej deta hai. kubelet ko pata bhi nahi chalta.

### 3. Scheduler aur Controller Manager: Ek hi boss

Socho teen schedulers ek saath kaam karein. Ek bola node 1, doosra bola node 2. Jhagda! Isliye ye **Active-Standby** hain.

Teeno mein **leader election** hota hai. Jo jeeta, wahi kaam karega. Baaki dekhte rehte hain.

Iska raaz hai ek **lease**. Leader ko baar baar bolna padta hai, "Main zinda hoon." Default lease 15 second ki hoti hai. Leader chup ho gaya aur lease khatam, toh koi standby leader ban jaata hai.

Apne cluster mein dekhna ho ki leader kaun hai:

```bash
kubectl get lease -n kube-system
```

`HOLDER` column mein leader ka naam milega.

### 4. etcd: Sab jaage hain, par likhne ka rule hai

Note mein etcd ko Active-Active kaha gaya hai. Isse thoda detail mein samjho. Saare members chal rahe hote hain aur kisi se bhi baat kar sakte ho. Par har **write** ek hi leader ke through hota hai, aur majority ke haan kehne par hi pakka hota hai. Is majority ko **quorum** kehte hain.

- 3 members mein 1 ka failure chalega.
- 5 members mein 2 ka failure chalega.
- 4 members mein? Sirf 1 ka! Isliye hamesha odd number rakhte hain.

etcd ko rakhne ke do tareeke hain. **Stacked**, matlab master node par hi. **External**, matlab alag machines par. Aur kyunki etcd se sirf API server baat karta hai, API server ko etcd ka address argument mein diya jaata hai. kubeadm setup mein stacked etcd ke liye ye apne aap ho jaata hai. External etcd ke liye aap kubeadm config mein endpoints dete ho.

## 💻 Practical / Terminal Touch

```bash
# 1. Kitne control plane nodes hain?
kubectl get nodes

# 2. Control plane ke Pods kahan chal rahe hain?
kubectl get pods -n kube-system -o wide

# 3. Leader kaun hai?
kubectl get lease -n kube-system
```

Expected result: Minikube ya kubeadm mein `kube-apiserver`, `etcd`, `kube-scheduler` aur `kube-controller-manager` ke Pods dikhenge. EKS jaise managed cluster mein ye Pods **nahi** dikhenge, kyunki control plane AWS chala raha hai.

## 🎯 Summary & Outro

Quick recap question: 5 members wala etcd cluster kitne failures jhel sakta hai? Chat mein answer likho!

> 🎤 **Cue:** Answer: 2, kyunki quorum 3 ka hai.

Aaj humne HA control plane, load balancer, leader election, etcd quorum aur managed vs self-managed cover kar liya hai.

Yaad rakhna: **High availability ka matlab ye nahi ki kuch tootega nahi. Matlab hai, tootega toh kisi ko pata nahi chalega.**

Theory bohot ho gayi! Agle video mein apna pehla cluster banayenge, Minikube ke saath. Like, subscribe, aur milte hain!
