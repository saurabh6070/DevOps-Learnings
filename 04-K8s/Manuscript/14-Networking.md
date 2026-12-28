# 🎬 Kubernetes Networking: Services, kube-proxy aur DNS — Manuscript

> **Source:** [14-Networking.md](../14-Networking.md)
> **Agla episode:** [15-Services-and-CoreDNS.md](15-Services-and-CoreDNS.md) mein Service types aur troubleshooting detail mein.

## 🎬 Hook

Hey everyone! Welcome to my channel. Aapke phone mein kitne numbers yaad hain aapko? Shayad do. Mummy ka aur apna. Baaki sab naam se save hain. Dost ka number badla? Contact update, naam wahi.

Kubernetes mein Pods ke IP har roz badalte hain. Phir bhi apps ek doosre ko dhoond leti hain. Kaise? **Service** aur **DNS** se. Aaj parda uthate hain.

## 💡 Core Concept (What)

Pod ka IP temporary hai. Pod naya, IP naya. **Service** ek pakka address hai jo kabhi nahi badalta, aur traffic sahi Pods tak bhejta hai.

Aaj ki analogy: **company ka customer care number**. Aap ek hi number milaate ho. Andar kaunsa agent uthayega, kaun chhutti par hai, aapko farak nahi padta.

- Number: Service ka IP
- Agents: Pods
- Agents ki duty list: Endpoints
- Call routing machine: kube-proxy ke rules
- Phone directory: CoreDNS

## 🤔 Why

- Pod IP hardcode kiya, Pod mara, app tooti.
- Teen replicas hain, traffic baantna hai.
- Naam yaad rakhna IP se aasaan hai.

## 🧬 Variations: Teen tarah ki Service

- **ClusterIP:** office ka intercom. Sirf andar. Ye default hai.
- **NodePort:** har building ke gate par ek khidki. Port 30000 se 32767 ke beech. Aap na chuno toh Kubernetes khud deta hai.
- **LoadBalancer:** toll-free number. Cloud ka asli load balancer, bahar ki duniya ke liye.

Do port yaad rakho: `port` Service ka hai, `targetPort` Pod ka.

## 🏗️ Architecture / Deep Dive

### 1. Kaun kya karta hai?

- **Pod:** scheduler node chunta hai, kubelet chalata hai.
- **Service:** kube-proxy har node par rules likhta hai.
- **Ingress:** isko chalane ke liye **Ingress Controller** chahiye. Path aur host ke hisaab se routing karta hai. Alag episode aayega.

### 2. Service Pod ko kaise dhoondti hai?

> 🖥️ **Screen:** [14-service-request-flow.gif](../images/14-service-request-flow.gif)

1. Service ke paas ek **selector** hai, jaise `app: web`.
2. Kubernetes matching aur ready Pods ke IP ki list banata hai. Ye **Endpoints** hai, naam Service jaisa hi.
3. kube-proxy list padhkar iptables ya IPVS rules likhta hai.
4. Client Service IP par call karta hai. Usi node ka rule use pakadta hai.
5. Service IP ki jagah ek Pod ka IP lagta hai. Packet pahunch gaya.

Aur mazedaar baat: Service koi process nahi hai! Kisi node par "chal" nahi rahi. Wo bas rules hain. Ek virtual address.

### 3. ClusterIP ka example

> 🖥️ **Screen:** dono YAML side by side dikhao

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mydeployment
spec:
  replicas: 1
  selector:
    matchLabels:
      name: deployment
  template:
    metadata:
      labels:
        name: deployment
    spec:
      containers:
      - name: c00
        image: httpd
        ports:
        - containerPort: 80
```

```yaml
apiVersion: v1
kind: Service
metadata:
  name: demoservice
spec:
  ports:
    - port: 80
      targetPort: 80
  selector:
    name: deployment
  type: ClusterIP
```

Dono ko jodne wali line kaunsi hai? `name: deployment`. Pod ka label aur Service ka selector, dono same.

**NodePort chahiye?** Deployment wahi rahega. Service mein sirf ek line badlo:

```yaml
  type: NodePort
```

Bas! Ab `<NodeIP>:<NodePort>` se bahar se bhi khulega.

### 4. IP kaun deta hai?

- **Pod IP:** CNI plugin, jaise Calico ya Weave Net.
- **Service IP:** API server, Service bante waqt. Note mein kube-proxy likha hai, par kube-proxy IP nahi deta, sirf rules banata hai.

Rules apni aankhon se dekho, node ke andar:

```bash
kubectl get pods -o wide
kubectl get svc
sudo iptables -L -t nat | grep <service-name>
```

Aakhri output mein dikhega: Service IP par jo traffic aaye, use Pod IP par bhejo.

kube-proxy ke logs? Kuch purane setups mein node par file hoti hai:

```bash
cat /var/log/kube-proxy.log
```

kubeadm cluster mein wo Pod hai, toh:

```bash
kubectl logs -n kube-system -l k8s-app=kube-proxy
```

### 5. Proxy modes

```bash
kube-proxy --proxy-mode [iptables | ipvs]
```

Linux par default **iptables** hai. **IPVS** ek aur option hai. Note mein `userspace` bhi likha hai, wo purana mode hat chuka hai. Aur ab **nftables** mode bhi aa gaya hai. Production mein badalne se pehle apne version ke docs dekho.

### 6. Service IP ki range

```bash
kube-apiserver --service-cluster-ip-range ipNet
ps aux | grep -i kube-apiserver
```

Pehli line batati hai ki range kis flag se set hoti hai, ise terminal par chalana nahi hai. Doosri se dekho ki aapke cluster mein kya set hai. kubeadm ka default `10.96.0.0/12` hai.

### 7. Node aur Pod ka network

```bash
kubectl get nodes -o wide
ip a
```

Node ka internal IP aur mask yahan milega. Ab Pod range. Weave Net wale cluster mein:

```bash
kubectl get all --all-namespaces
kubectl logs weave-net-<pod> -n kube-system | grep ipalloc-range
```

⚠️ Golden rule: Node range, Pod range aur Service range, teeno **overlap nahi** hone chahiye. Ek hi number do gharon ko mil gaya toh chithi kahan jayegi?

🗣️ Service ka IP kis component se milta hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: API server.

### 8. DNS: Phone directory

Har Service ko ek naam milta hai. Address ka format:

```text
<service>.<namespace>.svc.cluster.local
```

Bilkul ghar ke pate jaisa: naam, mohalla, sheher.

```bash
# Same namespace
curl http://service-name

# Doosra namespace
curl http://service-name.namespace-name

# Poora address
curl http://service-name.namespace-name.svc.cluster.local
```

Note mein teesre ko "External" likha hai. Dhyan do: ye poora naam bhi sirf **cluster ke andar** chalta hai. Bahar se aane ke liye NodePort, LoadBalancer ya Ingress chahiye.

Examples: `ola` namespace ki `job` Service ka naam `job.ola.svc.cluster.local`. Pod ka naam IP se banta hai, dots ki jagah dash: `10-107-37-188.ola.pod.cluster.local`.

### 9. CoreDNS: Directory ka operator

> 🖥️ **Screen:** [14-coredns-lookup.gif](../images/14-coredns-lookup.gif)

Bohot purane clusters mein kube-dns tha, ab CoreDNS hai. kubeadm mein ye 2 Pods wala Deployment hai. Config `/etc/coredns/Corefile` mein, jo ek ConfigMap se aata hai.

```bash
kubectl get pod -n kube-system | grep -i dns
kubectl get cm -n kube-system | grep -i dns
kubectl describe cm coredns -n kube-system
```

Pehli Pods, doosri ConfigMap ka naam, teesri poora Corefile. Aapke cluster mein naam alag ho sakta hai, isliye doosri command pehle chalao. Corefile mein `cluster.local` dikhega, wahi root domain hai.

Pod ko kaise pata ki CoreDNS kahan hai? kubelet har Pod ki `/etc/resolv.conf` mein CoreDNS ki Service ka IP likh deta hai. Aur us Service ka naam aaj bhi `kube-dns` hai!

### 10. DNS test karo

```bash
host service-name
host service-name.default.svc.cluster.local
host 10-107-37-188.default.pod.cluster.local
```

Ye Pod ke **andar** se chalao. Chhota naam Service ke liye chalta hai. Pod record ke liye poora naam dena padta hai.

```bash
kubectl exec podname -- nslookup myservice.namespacename
kubectl exec -it hr -- nslookup mysql.payroll
```

Output kuch aisa:

```text
Name: mysql.payroll.svc.cluster.local
Address: 10.108.177.160
```

`hr` Pod ne poocha, "payroll wale mysql ka number?" CoreDNS ne de diya.

## 💻 Practical / Terminal Touch

```bash
kubectl create deployment web --image=nginx --replicas=2
kubectl expose deployment web --port=80
kubectl get svc,endpoints web

# Ek temporary Pod se test
kubectl run test --image=busybox:1.28 --rm -it --restart=Never -- nslookup web

kubectl delete svc,deployment web
```

Expected result: Endpoints mein do IP. `nslookup` mein wahi IP jo `kubectl get svc` mein `CLUSTER-IP` hai. Naye versions mein `endpoints` par deprecation warning aa sakti hai, tab `kubectl get endpointslices` dekho.

## 🎯 Summary & Outro

Quick recap question: `payroll` namespace ki `mysql` Service ka poora DNS naam kya hoga? Type in the chat!

> 🎤 **Cue:** Answer: `mysql.payroll.svc.cluster.local`.

Aaj humne Services, Endpoints, kube-proxy, IP ranges, DNS aur CoreDNS cover kar liya hai.

**Kubernetes mein koi kisi ka IP yaad nahi rakhta. Naam hi pehchaan hai.**

Agle video mein Service types ki gehraai aur "Service chal nahi rahi" wali troubleshooting. Subscribe, milte hain!
