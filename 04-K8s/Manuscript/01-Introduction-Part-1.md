# 🎬 Kubernetes Introduction, Part 1: Architecture, Pods aur Objects — Manuscript

> **Source:** [01-Introduction.md](../01-Introduction.md), sections 1 to 5
> **Next episode:** [Part 2](01-Introduction-Part-2.md): labels, namespaces, image policy, finalizers aur kubectl toolkit

## 🎬 Hook

Hey everyone! Welcome to my channel. Friday raat, 8 baje. Aap Swiggy kholte ho, biryani order karte ho. Usi second mein lakhon aur log bhi order kar rahe hain. Phir bhi app chalta rehta hai.

Ab socho, peeche kya ho raha hai? Ek app nahi, sau se zyada chhote-chhote containers chal rahe hain. Koi crash hota hai, koi naya aata hai, koi update hota hai. Aur aapko pata bhi nahi chalta!

Inn sabko sambhaalta kaun hai? Iska naam hai **Kubernetes**. Aaj hum ise zero se samjhenge.

> 🎤 **Cue:** Energy high rakho. "Kubernetes" bolne se pehle ek second ka pause lo.

## 💡 Core Concept (What)

Kubernetes ek **open-source container orchestration platform** hai. Matlab, ye aapke containers ko deploy karta hai, scale karta hai, aur unki dekhbhaal karta hai. Automatically.

Log ise **K8s** bhi likhte hain. Kyun? Kyunki K aur s ke beech mein aath letters hain. Bas, itni si baat hai.

Ise Google ne banaya tha. Aaj ise CNCF, yaani Cloud Native Computing Foundation, maintain karti hai.

Aaj ki hamari analogy yaad rakhna: **ek badi restaurant chain**. Ek head office hai, aur bohot saare kitchens hain. Head office khaana nahi banata, wo decide karta hai. Kitchens decide nahi karte, wo banate hain. Poora Kubernetes isi do hisson mein samajh aa jayega.

Aur agar aap Linux jaante ho, toh aise socho: OS ek machine ke processes sambhaalta hai. Kubernetes poore data center ke containers sambhaalta hai.

## 🤔 Why: Zaroorat kyun padi?

Ek kitchen aap khud chala loge. Par 200 kitchens? Bina head office ke wahan sirf chaos hoga. Containers ke saath bhi yahi hota hai. Bina Kubernetes ke ye chhe cheezein tootti hain:

- **Container crash hua?** Raat ko 3 baje uthkar khud restart karo. Kubernetes mein kubelet khud restart karta hai.
- **Traffic badh gaya?** Khud naye containers chalao. Kubernetes mein HPA scale karta hai.
- **Naya version deploy karna hai?** Downtime lo. Kubernetes mein rolling update hota hai.
- **Service ko dhoondna hai?** IP hardcode karo. Kubernetes mein DNS naam milta hai.
- **Kaunsa server khaali hai?** Andaza lagao. Kubernetes mein scheduler dekhta hai.
- **Config kahan hai?** Har server par bikhri hui. Kubernetes mein ConfigMaps aur Secrets hain.

Ek choti si honesty: zero downtime rolling update apne aap nahi milta. Uske liye readiness probe aur ek se zyada replicas chahiye. Ye hum aage seekhenge.

## 🧬 Variations: Aur bhi options hain kya?

Bilkul hain! Gaadiyon ki tarah socho:

- **Docker Swarm** ek scooty hai. Turant chalao, seekhna aasaan. Par features kam aur ecosystem chhota.
- **Apache Mesos** ek heavy truck hai. Container ke alawa bhi kaam uthata hai, par chalana mushkil hai.
- **HashiCorp Nomad** ek halki van hai. VMs ke saath bhi kaam karti hai, par community chhoti hai.
- **Kubernetes** ek poori logistics company hai. Sab kuch milta hai, par seekhne mein time lagta hai.

Phir bhi industry ne Kubernetes kyun chuna? Chaar reasons:

- **Community aur ecosystem:** Helm, Operators, service mesh, sab ready hai.
- **Har cloud par milta hai:** AWS par EKS, Google par GKE, Azure par AKS.
- **Extend kar sakte ho:** CRDs, yaani Custom Resource Definitions, se apne khud ke objects banao.
- **Enterprise ready:** RBAC, multi-tenancy aur audit logging.

## 🏗️ Architecture / Deep Dive

### 1. Do hisse: Dimaag aur Muscle

> 🖥️ **Screen:** [01-cluster-architecture.png](../images/01-cluster-architecture.png)

Cluster ke do hisse hain. **Control Plane** hamara head office hai, yaani dimaag. **Worker Nodes** hamare kitchens hain, yaani muscle. Aapki application worker nodes par chalti hai.

Diagram mein ek cheez dhyan se dekho. Saare arrows ek hi jagah ja rahe hain: API server. Koi bhi component doosre se seedha baat nahi karta. Sab API server ke through.

### 2. Head office ke log: Control Plane

**Pehla, kube-apiserver.** Ye head office ka reception hai. Andar aane ka ek hi darwaza. Ye teen kaam karta hai: aap kaun ho, ye check karta hai. Aapko permission hai ya nahi, ye dekhta hai. Aur aapki YAML sahi hai ya nahi, ye validate karta hai. Load badhe toh iski multiple copies chala sakte ho.

Jab aap ye command chalate ho:

```bash
kubectl get pods
```

Toh peeche ek simple HTTP request jaati hai:

```text
GET /api/v1/namespaces/default/pods
```

Yaani kubectl koi jaadu nahi hai. Wo bas ek smart HTTP client hai.

**Doosra, etcd.** Ye head office ka master register hai. Cluster mein kya hai, kitna hai, sab isi mein likha hai. Ye ek key-value store hai jo Raft algorithm par chalta hai. Aur isse sirf API server baat karta hai.

⚠️ Dhyan se suno! Agar etcd ka data gaya aur backup nahi tha, toh aapke cluster ki memory gayi. Isliye production mein backup automatic hona chahiye:

```bash
ETCDCTL_API=3 etcdctl snapshot save snapshot.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
```

`snapshot save` poora data ek file mein daal deta hai. `--endpoints` batata hai etcd kahan hai. Aur baaki teen flags certificates hain, kyunki etcd bina pehchaan ke kisi se baat nahi karta. Aur haan, ye backup file cluster ke bahar rakhna!

**Teesra, kube-scheduler.** Ye allotment manager hai. Naya order aaya, toh kaunsa kitchen banayega? Ye paanch cheezein dekhta hai:

- Kis node par CPU aur memory bachi hai
- Node affinity aur anti-affinity ke rules
- Taints aur tolerations
- Data kahan pada hai, yaani data locality
- Pod ki priority

Ek line yaad kar lo, interview mein poochte hain: **scheduler Pod ko start nahi karta, sirf node chunta hai.** Start karna kubelet ka kaam hai.

**Chautha, kube-controller-manager.** Ye supervisors ki team hai, jo ek hi process mein chalti hai. Har supervisor ek cheez dekhta hai:

- **Node Controller:** koi node gayab toh nahi ho gaya?
- **Job Controller:** ek baar wale kaam ke Pods banata hai aur unka completion track karta hai.
- **ReplicaSet Controller:** jitne Pods maange the, utne chal rahe hain?
- **Endpoints Controller:** Service ko batata hai ki uske Pods kahan hain.
- **ServiceAccount Controller:** har naye namespace mein default service account banata hai.

Sab ek hi formula par chalte hain, **reconciliation loop**: dekho kya hai, dekho kya chahiye, aur fark mitao.

**Paanchva, cloud-controller-manager.** Ye optional hai. Cluster cloud par ho, tabhi chalta hai. LoadBalancer type ki Service banao, toh ye cloud se asli load balancer dilwata hai. Node ka region, zone aur instance type bhi yahi bharta hai. Note mein cloud storage bhi likha hai, par aaj ke clusters mein disks ka kaam CSI drivers karte hain.

🗣️ Chalo ek quick question. Cluster ka poora data kahan store hota hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: etcd.

### 3. Kitchen ke log: Worker Node

Har worker node par teen cheezein milti hain.

**kubelet** kitchen ka head hai. Head office se order leta hai ki is node par kaunse Pods chalne chahiye. Image pull karwata hai, container start karwata hai, health probes chalata hai, aur report wapas bhejta hai. Ek baat aur: agar aapne haath se `docker run` kiya, toh kubelet us container ko touch bhi nahi karega. Wo sirf Kubernetes wale Pods sambhaalta hai.

**kube-proxy** raasta batane wala board hai. Ye har node par iptables ya IPVS ke rules likhta hai, taaki Service ka traffic sahi Pod tak pahunche. ClusterIP, NodePort, LoadBalancer, teeno isi se chalte hain. Par Pod se Pod ki networking iska kaam nahi hai. Wo CNI plugin karta hai, jaise Calico ya Flannel.

**Container runtime** asli chulha hai. Container yahi chalata hai:

- **containerd:** aaj ka default. EKS aur GKE dono yahi use karte hain.
- **CRI-O:** halka, sirf Kubernetes ke liye bana.
- **Docker Engine:** version 1.24 se iska built-in support, yaani dockershim, hata diya gaya. Ghabrao mat, Docker se bani images aaj bhi bilkul chalti hain!

### 4. Extra saamaan: Add-ons

Kitchen chal gaya, par phone directory aur CCTV bhi toh chahiye:

- **CoreDNS:** Service ka naam IP mein badalta hai.
- **Kubernetes Dashboard:** browser wala UI. Install karne se pehle official docs mein iska current status dekh lena.
- **Metrics Server:** CPU aur memory usage deta hai. CPU-memory wale HPA ko ye chahiye.
- **Cluster Logging:** saare logs ek jagah, jaise Fluentd se Elasticsearch.
- **CNI Plugin:** Pods ki networking. Calico, Flannel, Cilium, Weave.

### 5. Containers kyun?

Aapne ye line zaroor suni hogi: "Bhai, mere laptop par toh chal raha tha!" Container isi bimaari ka ilaaj hai. Isme app ka code, runtime, libraries aur config, sab ek saath pack hota hai.

Paanch fayde:

- **Portability:** dev, staging, production, sab jagah same.
- **Isolation:** ek container doosre ko disturb nahi karta.
- **Efficiency:** kernel share hota hai, isliye VM se halka.
- **Fast startup:** minutes nahi, seconds.
- **Immutability:** image version ke saath fix rehti hai.

### 6. Pod: Kubernetes ki sabse chhoti unit

Kubernetes mein aap container seedha nahi chalate. Aap **Pod** banate ho, aur container Pod ke andar rehta hai.

> 🖥️ **Screen:** [10-pod-shared-resources.png](../images/10-pod-shared-resources.png)

Pod ko ek cooking station samjho. Ek station par ek ya do chef khade hain. Dono ka address same hai, matlab network same. Isliye wo `localhost` par baat karte hain. Dono ek hi shelf use kar sakte hain, matlab shared volume. Aur dono hamesha ek hi kitchen mein rahenge, yaani same node par.

Do chef kab rakhein? Teen cases:

- App ke saath ek log collector
- App ke saath ek proxy, jaise Envoy
- Init container, jo main app se pehle taiyaari karta hai

Pehle do ko **sidecar** kehte hain. Init container alag hai, kyunki wo kaam khatam karke chala jaata hai.

> 🖥️ **Screen:** ye YAML dikhao

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: app-with-sidecar
spec:
  containers:
  - name: app
    image: my-app:1.0
    ports:
    - containerPort: 8080
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  - name: log-shipper
    image: fluentd:latest
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  volumes:
  - name: logs
    emptyDir: {}
```

`containers` ek list hai, aur isme do naam hain: app aur log-shipper. Neeche `volumes` mein ek khaali folder hai, `emptyDir`. Dono containers use mount karte hain. App likhta hai, log-shipper padhta hai.

⚠️ Aur Pod permanent nahi hota! Akela Pod delete hua ya uska node gaya, toh wo wapas nahi aayega. Isliye production mein hamesha Deployment use karo.

### 7. Container ki zindagi

> 🖥️ **Screen:** [01-container-lifecycle.gif](../images/01-container-lifecycle.gif)

Chhe stages hain, mere saath bolo:

1. **Image pull:** node par image nahi hai toh registry se aayegi.
2. **Init containers:** ek ke baad ek chalte hain.
3. **Container start:** ab main app chalu hota hai.
4. **Probes:** health check shuru.
5. **Running:** app kaam kar raha hai.
6. **Termination:** pehle SIGTERM, matlab "kaam samet lo". Grace period ke baad bhi nahi ruka toh SIGKILL, matlab seedha band.

**Restart policy** batati hai ki container band ho toh kya karna hai:

- **Always:** har baar restart. Ye default hai.
- **OnFailure:** sirf error aane par.
- **Never:** kabhi nahi. Jobs mein kaam aata hai.

Aur health check ke liye teen **probes** hain:

- **Liveness:** zinda ho? Nahi toh container restart.
- **Readiness:** customer sambhaal sakte ho? Nahi toh traffic band, par restart nahi.
- **Startup:** app slow start hota hai? Toh baaki probes ko rok ke rakho.

```yaml
livenessProbe:
  httpGet:
    path: /healthz
    port: 8080
  initialDelaySeconds: 10
  periodSeconds: 5
```

Yahan kubelet pehle 10 second rukta hai. Phir har 5 second mein port 8080 par `/healthz` ko call karta hai.

### 8. CRI: Universal socket

Kubernetes ko farak nahi padta ki chulha kis company ka hai. Bas socket same hona chahiye. Is socket ka naam hai **CRI**, Container Runtime Interface.

```text
kubectl → kube-apiserver → kubelet → CRI → containerd → container
```

Isse teen fayde hain. Naya runtime aaye toh Kubernetes ka code nahi badalta. Runtime alag se upgrade hota hai. Aur special runtimes lag sakte hain, jaise **gVisor** sandbox ke liye aur **Kata Containers** VM jaise isolation ke liye.

### 9. Spec aur Status: Sabse important concept

Agar aaj ke video se sirf ek cheez yaad rakhni ho, toh ye rakhna.

Har Kubernetes object mein do hisse hote hain. **spec** matlab aap kya chahte ho. **status** matlab asal mein kya hai.

> 🖥️ **Screen:** [01-spec-status-reconcile.gif](../images/01-spec-status-reconcile.gif)

Aapne bola, mujhe 3 Pods chahiye. Status bol raha hai, 2 chal rahe hain. ReplicaSet controller ne fark dekha, ek aur Pod banwaya. Ab 3 aur 3, sab khush.

Ye AC ke thermostat jaisa hai. Aap 24 set karte ho. AC khud dekhta rehta hai aur khud adjust karta hai.

### 10. YAML Manifest: Head office ko likha order

Aap Kubernetes ko ye nahi batate ki *kaise* karna hai. Aap batate ho *kya* chahiye. Ise **declarative** approach kehte hain.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  namespace: default
  labels:
    app: nginx
spec:
  replicas: 2
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:1.14.2
        ports:
        - containerPort: 80
        resources:
          requests:
            cpu: "100m"
            memory: "128Mi"
          limits:
            cpu: "250m"
            memory: "256Mi"
```

Isme char fields har object mein zaroor hote hain:

- **apiVersion:** kaunsa API group aur version. Yahan `apps/v1`.
- **kind:** kya banana hai. Yahan `Deployment`.
- **metadata:** naam aur labels.
- **spec:** aapko kya chahiye.

Kuch objects, jaise ConfigMap, mein `spec` ki jagah `data` hota hai. Baaki teen toh har jagah milenge.

Spec ke andar `replicas: 2` matlab do Pods. `selector` aur `template` ke labels **same** hone chahiye, warna API server reject kar dega. `requests` guarantee hai, `limits` maximum hai. Aur `100m` matlab ek CPU ka dasva hissa.

Ab ise apply karo:

```bash
kubectl apply -f deployment.yaml

# Ya seedha URL se
kubectl apply -f https://k8s.io/examples/application/deployment.yaml
```

URL se tabhi apply karna jab source par bharosa ho.

> 🖥️ **Screen:** [01-kubectl-apply-flow.gif](../images/01-kubectl-apply-flow.gif)

Enter dabane ke baad kya hota hai? kubectl ne YAML reception ko di. API server ne check kiya aur etcd ke register mein likh diya. Controller manager ne dekha, ReplicaSet banaya, phir Pods. Scheduler ne har Pod ke liye node chuna. Us node ke kubelet ne dekha, "Mera order aaya!" aur runtime se container start karwaya. Ye poori kahani interview ka favourite sawaal hai!

Aur agar kisi object ka `apiVersion` yaad na ho, toh ratta mat maro:

```bash
kubectl api-resources              # saare objects aur unke API groups
kubectl api-versions               # saare available versions
kubectl explain deployment.spec    # kisi bhi field ki detail
```

`kubectl explain` ko dost bana lo. CKA exam mein bhi kaam aata hai.

### 11. Validation: Spelling mistake kaun pakdega?

Aapne `replicas` ki jagah `replica` likh diya. Kya hoga? Server-side field validation ise pakadta hai. Teen levels hain:

- **Strict:** galti hai toh request reject.
- **Warn:** warning milegi, par request accept.
- **Ignore:** koi check nahi.

```bash
# Default: strict
kubectl apply -f manifest.yaml --validate=true

# Sirf warning, migration ke time useful
kubectl apply -f manifest.yaml --validate=warn
```

Purane clusters mein ye server-side feature nahi hota, toh kubectl client-side check karta hai.

### 12. Objects manage karne ke teen tareeke

**Tareeka ek, imperative commands.** Seedha bolo, turant ho jaye:

```bash
kubectl create deployment nginx --image=nginx
kubectl scale deployment nginx --replicas=3
kubectl expose deployment nginx --port=80 --type=NodePort
kubectl delete deployment nginx
```

`create` banata hai, `scale` ginti badalta hai, `expose` Service banata hai, aur `delete` hata deta hai. Seekhne aur exam ke liye perfect. Production ke liye nahi, kyunki koi record nahi rehta ki kisne kya kiya.

**Tareeka do, imperative object configuration.** File hai, par action aap batate ho:

```bash
kubectl create -f nginx.yaml
kubectl replace -f nginx.yaml
kubectl delete -f nginx.yaml
```

Yahan dhyan rakhna: `replace` poora object badal deta hai. Jo field aapki file mein nahi hai, wo gayi.

**Tareeka teen, declarative.** Ye production wala tareeka hai. Folder do, Kubernetes khud samjhega kya banana hai aur kya update karna hai:

```bash
kubectl diff -f configs/          # pehle dekho kya badlega
kubectl apply -f configs/         # phir apply karo
kubectl apply -R -f configs/      # andar ke folders bhi
```

Peeche Kubernetes ek annotation rakhta hai, `last-applied-configuration`, aur usse compare karke changes merge karta hai. GitOps aur CI/CD isi par chalte hain. Ek baat yaad rakhna: folder se file hata dene par `apply` us object ko cluster se delete **nahi** karta. Uske liye `kubectl delete` chahiye.

## 💻 Practical / Terminal Touch

Ab haath gande karte hain! Koi bhi practice cluster chalega, jaise Minikube.

```bash
# 1. Deployment banao
kubectl create deployment nginx --image=nginx --replicas=2

# 2. Pods dekho
kubectl get pods

# 3. Ek Pod delete karo, apna Pod naam daalna
kubectl delete pod <pod-name>

# 4. Phir se dekho
kubectl get pods

# 5. Safai
kubectl delete deployment nginx
```

Expected result: step 4 mein phir se 2 Pods dikhenge, aur ek ka naam aur age naya hoga. Aapne abhi reconciliation loop apni aankhon se dekha!

🗣️ Socho aur batao: naya Pod kisne banaya, scheduler ne ya ReplicaSet controller ne? Type in the chat!

> 🎤 **Cue:** 10 second ruko. Answer: ReplicaSet controller. Scheduler ne sirf node chuna.

## 🎯 Summary & Outro

Quick recap question: spec aur status mein kya fark hai? Ek line mein comment karo.

Aaj humne Kubernetes ka architecture, control plane, worker node, Pods, container lifecycle, YAML manifest aur object management ke teen tareeke cover kar liya hai.

Yaad rakhna: **aap Kubernetes ko kaam nahi batate, aap use manzil batate ho. Raasta wo khud banata hai.**

Part 2 mein hum labels, namespaces, image pull policy, finalizers aur poora kubectl toolkit dekhenge. Like karo, subscribe karo, aur milte hain agle video mein!
