# 🎬 Pod se Pod, Pod se Service: Ek Packet ka Safar — Manuscript

> **Source:** [35-K8s-Networking-Fundamentals.md](../35-K8s-Networking-Fundamentals.md)
> **Pehle dekho:** [33](33-Linux-Networking-Fundamentals.md) aur [34](34-Docker-Networking-and-CNI.md). Service types [15](15-Services-and-CoreDNS.md) mein hain.

## 🎬 Hook

Hey everyone! Welcome to my channel. Mumbai se Delhi ek letter bheja. Aapne sirf pata likha. Beech mein kaunsi train, kaunsa truck, aapko nahi pata. Aur jaanne ki zaroorat bhi nahi!

Kubernetes mein ek Pod doosre Pod ko packet bhejta hai, exactly aise hi. Aaj hum us letter ke saath safar karenge, station by station.

## 💡 Core Concept (What)

Kubernetes ka network ek **postal system** hai, teen kanoon ke saath:

1. Har Pod ka **apna IP**.
2. Har Pod, har Pod tak pahunche, **bina NAT**.
3. Har node, har Pod tak pahunche, **bina NAT**.

"Bina NAT" matlab pata raaste mein badla nahi jaata. Pod apna jo IP dekhta hai, doosre bhi wahi dekhte hain.

Ise **IP-per-Pod** kehte hain. Har Pod ek chhoti machine jaisa. Do Pods, dono port 80 par? Koi jhagda nahi!

## 🤔 Why

- Docker mein `-p 8080:80` ka hisaab rakhna padta tha. Yahan nahi.
- Apps ko lagta hai ki wo simple network par hain.
- Kubernetes sirf **kanoon** banata hai. Kaise poora karna hai, wo CNI plugin jaane: VXLAN, BGP, jo marzi.

## 🏗️ Architecture / Deep Dive

### 1. Saamaan pehle se taiyaar

Har node par: Pod ka network namespace, usse bahar aati veth pair, node par bridge ya uske jaisa kuch, aur CNI ne diya hua IP. Ye sab 33 mein haath se bana chuke hain.

### 2. Same node: Mohalle ki chithi

> 🖥️ **Screen:** [35-same-node-pods.gif](../images/35-same-node-pods.gif)

Pod A, `10.244.1.2`. Pod B, `10.244.1.3`. Dono ek hi node par.

Packet A se nikla, veth se bridge par aaya. Bridge ne dekha, "Ye toh yahin ka hai!" Doosri veth se B ko de diya. Node se bahar gaya hi nahi.

### 3. Alag node: Sheher se sheher

> 🖥️ **Screen:** [35-cross-node-pods.gif](../images/35-cross-node-pods.gif)

Aksar har node ki apni Pod range hoti hai. Node 1: `10.244.1.0/24`. Node 2: `10.244.2.0/24`. PIN code samjho!

1. Pod A ne `10.244.2.7` ko bheja. Node 1 par aaya.
2. Node 1 bola, "Ye PIN mera nahi." Signboard dekha: Node 2 ko bhejo.
3. Packet asli network par nikla.
4. Node 2 ne liya, apne bridge ko diya.
5. Pod B ko mila. Bhejne wale ka pata? Pod A ka **asli** IP. NAT nahi hua.

Ab signboard lagaya kisne? **CNI plugin ne!** Yahi uska asli kaam hai. Teen tareeke:

- **Routing table:** har node ko har Pod range ka raasta.
- **Overlay:** chithi ko bade lifafe mein daalo, node ke pate par bhejo, wahan kholo. VXLAN.
- **BGP:** routers aapas mein raaste batate hain, jaise asli internet mein.

🗣️ Same node ke Pods baat kar rahe hain, par alag node wale nahi. Shak kis par? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: CNI plugin ya nodes ke beech ka firewall.

### 4. Par ek problem hai

Pods ka IP **pakka nahi**. Pod mara, naya bana, naya IP. Scale kiya, paanch IP. Client kisko yaad rakhe?

Dost har hafte ghar badal raha hai. Letter kahan bhejoge? Solution: **P.O. Box**. Wo kabhi nahi badalta. Kubernetes mein use kehte hain Service.

### 5. Service: P.O. Box

> 🖥️ **Screen:** [14-service-request-flow.gif](../images/14-service-request-flow.gif)

Teen cheezein milti hain:

- Ek pakka virtual IP, **ClusterIP**.
- Load balancing.
- Ek DNS naam.

Kaun kaun se Pods peeche hain? Label selector se, jaise `app: web`. List **EndpointSlice** object mein rehti hai aur khud update hoti hai. Service ka IP wahi rehta hai.

### 6. kube-proxy ka raaz

ClusterIP kisi machine par nahi lagta! `ip addr` mein dhoondoge, iptables mode mein milega hi nahi. Toh packet jaata kahan hai?

Har node par kube-proxy hai:

1. API server ko dekhta rehta hai.
2. iptables ya IPVS rules likhta hai.
3. Packet Service IP ke liye nikla, rule ne pakda, pata badal kar ek asli Pod ka likh diya. **DNAT**.

33 mein ek rule haath se likha tha. kube-proxy hazaaron likhta hai, har node par.

Aur ek baareek baat: iptables mode mein packet kube-proxy ke **andar se nahi** jaata. Rules kernel mein hain. kube-proxy thodi der band bhi ho, purane rules chalte rahenge.

### 7. DNS: IP bhi kyun yaad rakhein?

> 🖥️ **Screen:** [14-coredns-lookup.gif](../images/14-coredns-lookup.gif)

```text
my-service.my-namespace.svc.cluster.local
```

Same namespace mein bas `my-service`. CoreDNS naam lekar ClusterIP de deta hai. App ko sirf **naam** yaad rakhna hai.

### 8. ⭐ Poora safar, ek saans mein

> 🎤 **Cue:** Ye section dheere, ungli se diagram par chalte hue. Yahi interview ka answer hai.

1. Client bola, `backend-service` se baat karni hai.
2. CoreDNS ne ClusterIP diya.
3. Packet ClusterIP ke liye nikla.
4. Node par iptables ya IPVS ne pakda.
5. Pata badal kar ek ready Pod ka IP.
6. Same node ho toh bridge, alag node ho toh CNI ka raasta.
7. Jawab wapas usi raaste se.

Interviewer poochta hai, "Ek Pod Service ko call kare toh kya hota hai?" Ye saat lines bol do. Job half done!

## 💻 Practical / Terminal Touch

```bash
kubectl create deployment web --image=nginx --replicas=2
kubectl expose deployment web --port=80
kubectl get pods -o wide
kubectl get svc web
kubectl get endpointslices -l kubernetes.io/service-name=web

kubectl run chithi --image=busybox:1.36 --rm -it --restart=Never -- sh
```

Andar aakar:

```bash
ip addr
wget -qO- http://<pod-ip>
wget -qO- http://web
nslookup web.default.svc.cluster.local
exit
```

```bash
kubectl delete svc,deployment web
```

Expected result: `wget` se nginx ka page, Pod IP se bhi aur `web` naam se bhi. EndpointSlice mein dono Pod IP.

## 🎯 Summary & Outro

Quick recap question: ClusterIP ko asli Pod IP mein kaun badalta hai? Type in the chat!

> 🎤 **Cue:** Answer: node ke iptables ya IPVS rules, jo kube-proxy likhta hai.

Aaj humne teen kanoon, Pod-to-Pod, Service, kube-proxy aur DNS ka poora safar cover kar liya hai.

**Pata yaad mat rakho, naam yaad rakho. Kubernetes baaki dekh lega.**

Agle video mein CNI ko node par jaakar dhoondenge: files, binaries aur configs. Milte hain!
