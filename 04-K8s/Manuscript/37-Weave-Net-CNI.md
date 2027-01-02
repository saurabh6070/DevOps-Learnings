# 🎬 Weave Net: Overlay Network ka Classic — Manuscript

> **Source:** [37-Weave-Net-CNI.md](../37-Weave-Net-CNI.md)

> 🎤 **Cue:** Video ke shuru mein hi bolo: Weaveworks 2024 mein band ho gayi aur Weave Net ab maintain nahi hota. Ye episode overlay network ka concept samajhne ke liye hai, aur purane clusters ke liye. Naya cluster? Calico ya Cilium.

## 🎬 Hook

Hey everyone! Welcome to my channel. Nokia 3310 yaad hai? Aaj koi khareedta nahi, par usne sabko mobile phone sikhaya.

Weave Net Kubernetes networking ka Nokia 3310 hai. Aaj naye clusters mein nahi lagate, par iska idea, **overlay network**, aaj ke lagbhag har CNI mein milega. Isliye ise samajhna worth it hai.

## 💡 Core Concept (What)

**Weave Net** ek CNI plugin hai jo saare nodes ke beech apna ek virtual network bana deta hai.

Aaj ki analogy: **courier company**.

- Har sheher, yaani node, mein ek office: **Weave agent**.
- Local delivery ka chauraha: **Weave bridge**.
- Doosre sheher ka parcel: chhote dabbe ko bade dabbe mein daalo, truck par bhejo, wahan kholo.

Highway wale ko chhote dabbe ka pata nahi. Use bas sheher ka naam dikhta hai.

## 🤔 Why

- Routers par haath se kuch set nahi karna.
- IP khud baanta hai.
- NetworkPolicy built-in.
- Ek manifest, aur kaam khatam.

## 🧬 Variations: Weave vs baaki

> 🖥️ **Screen:** comparison table

- **Weave Net:** overlay, VXLAN ya UDP. NetworkPolicy haan. Simple mesh.
- **Flannel:** aksar VXLAN overlay. Akele mein NetworkPolicy nahi, Calico ke saath milta hai toh "Canal". Halka.
- **Calico:** BGP routing ya overlay. Advanced policies. Production mein bohot popular.
- **Cilium:** eBPF. L3 se L7 tak policies, aur kamaal ki observability. Modern.

## 🏗️ Architecture / Deep Dive

### 1. Har node par agent

DaemonSet se har node par `weave-net-xxxxx` Pod, `kube-system` mein. Agents aapas mein baat karke poore cluster ka naksha banate hain. Ise **mesh** kehte hain.

Har node par ek Weave bridge bhi, `docker0` jaisa. Us node ke Pods ki veth isi mein lagti hai.

### 2. Overlay: Dabbe ke andar dabba

> 🖥️ **Screen:** [37-weave-cross-node.gif](../images/37-weave-cross-node.gif)

1. Pod A ne Pod B ke liye packet bheja, bridge par aaya.
2. Pod B yahan nahi, Weave ko diya.
3. Weave ne packet ko node 2 ke pate wale lifafe mein daala. **Encapsulation**.
4. Node 2 ke Weave ne khola. **Decapsulation**.
5. Pod B ko mila.

Beech ka network sirf **node IP** dekhta hai. Isliye kisi router ko chhedna nahi padta. Par lifafe ka bhi wazan hota hai, thodi performance jaati hai.

### 3. Do raaste: Highway aur gali

- **Fast Data Path:** highway. Kernel ka Open vSwitch datapath, VXLAN. Default jab possible ho.
- **Sleeve mode:** gali. UDP mein lapet kar. Slow, par lagbhag har network mein nikal jaata hai.

Highway band ho toh Weave khud gali le leta hai, aur wo bhi har do nodes ke beech alag alag.

🗣️ Cluster achanak slow, kuch nodes ke beech hi. Weave mein kya check karoge? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: kya wo connection sleeve mode par gir gaya hai.

### 4. IP baantna

Weave khud ek badi range ko nodes mein baant deta hai. Node aaye, jaaye, ya network thodi der kat jaye, phir bhi do Pods ko same IP nahi. Judne par sab hisaab mila lete hain.

### 5. NetworkPolicy

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend-only
spec:
  podSelector:
    matchLabels:
      app: backend
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: frontend
```

`backend` Pods tak sirf `frontend` Pods. Baaki sab ke liye darwaza band. Weave ise iptables se lagu karta tha. Flannel akela ise **chupchaap ignore** kar deta! Policy ki poori kahani 39 mein.

### 6. Install ka purana tareeka

```bash
kubectl apply -f "https://cloud.weave.works/k8s/net?k8s-version=$(kubectl version | base64 | tr -d '\n')"
```

Ye URL ab band hai, sirf pehchaanne ke liye. Purane cluster mein Weave chal raha hai ya nahi:

```bash
kubectl get pods -n kube-system | grep weave
```

Har node ke liye ek Pod, `Running`.

### 7. Troubleshooting

```bash
# Kaunse node par Weave bimaar hai
kubectl get pods -n kube-system -o wide | grep weave

# Logs
kubectl logs -n kube-system <weave-pod-name> -c weave

# Andar ka status
kubectl exec -n kube-system <weave-pod-name> -c weave -- /home/weave/weave --local status

# Doosre nodes se connection, aur fast ya sleeve
kubectl exec -n kube-system <weave-pod-name> -c weave -- /home/weave/weave --local status connections
```

`-c weave` kyun? Pod mein do containers hain, `weave` aur `weave-npc`. NPC policy sambhaalta hai.

⚠️ Production cluster ko Weave se Calico ya Cilium par le jaana ho toh plan banao, sabse saaf tareeka naya cluster. Chalte cluster mein CNI badalna Pods ka network tod deta hai.

## 💻 Practical / Terminal Touch

Overlay aaj dekhna ho toh Flannel ke saath:

```bash
minikube start -p overlay --nodes 2 --cni flannel
kubectl get pods -A -o wide | grep flannel
minikube ssh -p overlay -- ip -d link show type vxlan
minikube delete -p overlay
```

Expected result: har node par ek flannel Pod, aur `flannel.1` naam ka VXLAN interface. Wahi courier ka truck!

## 🎯 Summary & Outro

Quick recap question: overlay mein beech ka router kaunsa IP dekhta hai, Pod ka ya node ka? Type in the chat!

> 🎤 **Cue:** Answer: node ka.

Aaj humne Weave ka architecture, overlay, do data paths aur CNI comparison cover kar liya hai.

**Tools purane ho jaate hain, concepts nahi. Concept pakdo.**

Agle video mein Kubernetes ke ports aur CNI config ki quick revision. Milte hain!
