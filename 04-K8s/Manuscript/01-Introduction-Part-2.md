# 🎬 Kubernetes Introduction, Part 2: Labels, Namespaces, Images aur kubectl Toolkit — Manuscript

> **Source:** [01-Introduction.md](../01-Introduction.md), sections 6 to 12
> **Previous episode:** [Part 1](01-Introduction-Part-1.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Amazon ke warehouse mein crore se zyada parcels hote hain. Phir bhi aapka parcel do din mein aapke ghar pahunch jaata hai. Kaise? Kyunki har parcel par ek **label** chipka hota hai.

Ab ek bade Kubernetes cluster ko dekho. Hazaaron Pods, sainkdon Services. Bina label ke yahan kuch dhoondna impossible hai. Aaj hum seekhenge ki Kubernetes mein cheezon ko naam kaise dete hain, group kaise karte hain, aur safely delete kaise karte hain.

## 💡 Core Concept (What)

Aaj ki analogy: **ek bada warehouse**. Har object ek parcel hai.

- **Name** parcel ka naam hai.
- **UID** uska barcode hai, jo dobara kabhi repeat nahi hota.
- **Label** uspar laga sticker hai, jaise "fragile" ya "Delhi".
- **Namespace** warehouse ka alag section hai.
- **Annotation** parcel ke saath rakhi parchi hai, jisme extra details likhi hain.

## 🤔 Why

- **Dhoondna:** 5000 Pods mein se sirf payments wale chahiye.
- **Jodna:** Service ko Pods labels se hi milte hain.
- **Alag rakhna:** dev team galti se production na chhede.
- **Safe delete:** disk use ho rahi hai toh delete ruk jaye.

## 🧬 Variations: Dhoondne ke teen tools

- **Label selector:** aapke lagaye sticker se dhoondo.
- **Field selector:** object ki apni details se dhoondo, jaise status.
- **Annotation:** ye dhoondne ke liye nahi hai. Ye sirf jaankari hai.

## 🏗️ Architecture / Deep Dive

### 1. Names aur UIDs

Ek namespace mein, ek type ke do objects ka naam same nahi ho sakta. Yaani `my-pod` naam ke do Pods ek hi namespace mein nahi. Par `my-pod` naam ka Pod aur `my-pod` naam ki Service? Bilkul chalega.

UID poore cluster mein unique hai. Pod delete karke same naam se banao, toh bhi UID naya hoga.

Naam ke rules:

- **DNS Subdomain:** 253 characters tak. Lowercase, numbers, hyphen aur dot.
- **DNS Label:** 63 characters tak. Dot nahi. Shuru aur end letter ya number se.
- **Path Segment:** naam mein slash, percent, ya double dot nahi.

```yaml
metadata:
  name: nginx-pod-v1
  namespace: production
```

Simple tip: lowercase aur hyphen use karo, kabhi problem nahi aayegi.

### 2. Labels: Stickers lagao

```yaml
metadata:
  labels:
    app: payments-service
    environment: production
    version: "2.3.1"
    tier: backend
```

Label ek key aur value hai. Version ko quotes mein likha hai. Kyun? Kyunki label ki value hamesha string honi chahiye. `1.0` bina quotes ke number ban jata hai, aur error aata hai.

> 🖥️ **Screen:** [09-labels-selectors.png](../images/09-labels-selectors.png)

Ab stickers se dhoondte hain:

```bash
# Barabar hona chahiye. Comma ka matlab AND
kubectl get pods -l environment=production,tier=backend

# Inme se koi bhi
kubectl get pods -l 'environment in (production, staging)'

# Inme se koi nahi
kubectl get pods -l 'version notin (1.0, 1.1)'

# Label maujood hai
kubectl get pods -l 'canary'

# Label maujood nahi hai
kubectl get pods -l '!canary'
```

Single quotes mat bhoolna! Brackets aur `!` ko shell apna samajh leta hai.

Services, Deployments, ReplicaSets, NetworkPolicies aur Pod affinity, sab labels par hi chalte hain. Label galat, toh connection khatam.

🗣️ Agar Service ka selector `app: web` hai aur Pod ka label `app: Web` hai, toh traffic jayega ya nahi? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi jayega. Labels case-sensitive hain.

### 3. Namespaces: Warehouse ke sections

Ek hi cluster, par andar alag-alag sections. Teen use cases: dev, staging, prod alag karna. Teams ko RBAC aur ResourceQuota ke saath alag karna. Aur naam ka clash bachana.

Kubernetes char namespaces pehle se deta hai:

- **default:** namespace nahi bataya toh yahan jayega.
- **kube-system:** Kubernetes ka apna saamaan. Yahan bina wajah haath mat lagana!
- **kube-public:** sab padh sakte hain, cluster info ke liye.
- **kube-node-lease:** nodes ki heartbeat.

```bash
kubectl create namespace team-alpha
kubectl run nginx --image=nginx --namespace=team-alpha
kubectl get pods -n team-alpha

# Baar baar -n likhne se bacho
kubectl config set-context --current --namespace=team-alpha
```

Pehli command namespace banati hai. Doosri usme Pod chalati hai. Teesri wahan ke Pods dikhati hai; `-n` short form hai. Aur chauthi aapka default namespace badal deti hai.

⚠️ Do baatein. Pehli: namespace apne aap network block nahi karta. Uske liye NetworkPolicy chahiye. Doosri: har cheez namespace ke andar nahi hoti. Nodes, PersistentVolumes, ClusterRoles aur StorageClasses poore cluster ke hote hain. Check aise karo:

```bash
kubectl api-resources --namespaced=true
kubectl api-resources --namespaced=false
```

### 4. Field Selectors: Andar ki detail se dhoondo

```bash
# Sirf Running Pods
kubectl get pods --field-selector status.phase=Running

# Default ke bahar ki Services. -A zaroori hai
kubectl get services -A --field-selector metadata.namespace!=default

# Do conditions ek saath
kubectl get pods --field-selector status.phase=Running,spec.nodeName=node01

# Pods aur Services dono
kubectl get pods,services --field-selector metadata.namespace=default
```

Doosri command mein maine `-A` lagaya hai. Uske bina kubectl sirf current namespace dekhega, aur default mein ho toh kuch nahi milega.

Aur har field par filter nahi lagta. Kaunse fields allowed hain, ye official docs ke Field Selectors page par dekh lo. `kubectl explain` fields toh dikhata hai, par ye nahi batata ki filter kispar chalega.

### 5. Annotations: Saath rakhi parchi

```yaml
metadata:
  annotations:
    build.company.com/git-commit: "a1b2c3d"
    build.company.com/pipeline-id: "1234"
    kubernetes.io/change-cause: "Updated image to v2.3.1"
    prometheus.io/scrape: "true"
    prometheus.io/port: "9090"
```

Pehle do batate hain ki build kahan se aaya. `change-cause` aapko `kubectl rollout history` mein dikhega. Aur aakhri do Prometheus ke liye hain, agar aapka Prometheus config inhe padhta ho.

Rule simple hai: **dhoondna hai toh label, sirf batana hai toh annotation.** Ingress controllers aur service mesh bhi apni settings annotations se hi lete hain.

### 6. Image Pull Policy: Image dobara laani hai ya nahi?

Teen options:

- **Always:** har baar container start hone par registry se poocho. Image same hai toh dobara poora download nahi hota, sirf check hota hai.
- **IfNotPresent:** node par hai toh wahi use karo.
- **Never:** kabhi pull mat karo. Node par nahi hai toh container start nahi hoga.

### 7. Tag vs Digest

**Tag** parcel ka naam hai, jaise `nginx:1.21`. Padhna aasaan, par kal koi isi tag par nayi image daal sakta hai.

**Digest** fingerprint hai, jaise `nginx@sha256:abc123...`. Content badla toh digest badlega. Isliye ye exact version ki guarantee hai.

Aur agar aapne tag likha hi nahi? Toh Kubernetes `:latest` maan leta hai, aur policy `Always` ho jaati hai.

> 🖥️ **Screen:** ye char scenarios table mein dikhao

- **Tag nahi, policy Always:** har start par registry check.
- **Tag aur digest dono:** digest jeetta hai. Default policy IfNotPresent hai, toh node par hai toh pull nahi hoga.
- **Sirf tag, IfNotPresent:** node par nahi hai, tabhi pull.
- **Sirf digest:** version pakka, pull policy par depend karta hai.

Best practices, paanch points:

- Production mein `:latest` kabhi nahi!
- Reliability ke liye digest.
- Padhne ke liye specific version tag.
- Dono chahiye? Tag aur digest saath likho.
- Stable apps ke liye `IfNotPresent`, CI/CD mein jahan tag badalta hai wahan `Always`.

### 8. Finalizers: Delete se pehle ki checklist

Aapne object delete kiya, par wo `Terminating` mein atka hua hai. Kabhi hua hai aisa? Iski wajah aksar **finalizer** hota hai.

> 🖥️ **Screen:** [01-finalizer-flow.gif](../images/01-finalizer-flow.gif)

Hostel chhodne jaisa socho. Room tabhi khaali maana jayega jab library, mess aur accounts, teeno no-dues sign kar dein.

1. Object par finalizer ki key lagi hoti hai.
2. Aap delete karte ho. Kubernetes sirf `deletionTimestamp` likh deta hai.
3. Controller safai karta hai, phir apni key hata deta hai.
4. List khaali hui, object sach mein delete.

```yaml
metadata:
  finalizers:
  - kubernetes.io/pv-protection
  - storage.company.com/cleanup
```

Pehla use ho rahe PV ko bachata hai. Doosra ek custom example hai.

Controller hi mar gaya toh? Object atka rahega. Tab force remove kar sakte ho:

```bash
kubectl patch pvc my-pvc -p '{"metadata":{"finalizers":null}}'
```

⚠️ Ruko! Ye last option hai. Isse no-dues check skip ho jaata hai. Pehle confirm karo ki koi Pod use nahi kar raha aur cleanup ho chuka hai. Warna cloud disk peeche reh jayegi aur bill aata rahega, ya data chala jayega.

### 9. Owners aur Dependents: Family tree

> 🖥️ **Screen:** [01-owner-references.png](../images/01-owner-references.png)

Deployment ka bachcha ReplicaSet, ReplicaSet ke bachche Pods. Ye rishta `ownerReferences` mein likha hota hai:

```yaml
metadata:
  ownerReferences:
  - apiVersion: apps/v1
    kind: ReplicaSet
    name: nginx-rs-abc123
    uid: d9607e19-f88f-11e6-a518-42010a800195
    controller: true
    blockOwnerDeletion: true
```

Ye controllers khud likhte hain, aapko nahi likhna.

Parent delete hua toh bachchon ka kya? Teen policies:

- **Foreground:** pehle bachche, phir parent.
- **Background:** parent turant, bachche peeche se. kubectl ka default yahi hai.
- **Orphan:** parent gaya, bachche zinda.

```bash
kubectl delete deployment nginx --cascade=foreground
kubectl delete deployment nginx --cascade=orphan
```

### 10. Recommended Labels: Sabki common bhasha

Helm, dashboards, operators, sab in labels ko samajhte hain:

```yaml
metadata:
  labels:
    app.kubernetes.io/name: mysql
    app.kubernetes.io/instance: mysql-production
    app.kubernetes.io/version: "8.0.32"
    app.kubernetes.io/component: database
    app.kubernetes.io/part-of: wordpress
    app.kubernetes.io/managed-by: helm
```

Order se: kaunsi app, kaunsa instance, kaunsa version, app mein iska role, kis badi app ka hissa, aur kaunsa tool ise manage karta hai.

### 11. API Versioning

Linux kehta hai, "Everything is a file." Kubernetes kehta hai, **"Everything is an API."** Aur har API ka version hota hai. Teen stages hain:

- **v1:** stable. Production ready.
- **v1beta1:** beta. Kaafi tested, par badal ya hat sakta hai.
- **v1alpha1:** alpha. Experiment. Default mein off rehta hai.

Aur ye sach mein hat jaate hain! `apps/v1beta1` jo purane blogs mein milta hai, wo Kubernetes 1.16 se hi nahi chalta. Upgrade se pehle hamesha check karo.

```bash
kubectl api-versions
kubectl api-resources
```

Common groups yaad kar lo:

```text
v1 (core)                     → pods, services, configmaps, secrets
apps/v1                       → deployments, statefulsets, daemonsets, replicasets
batch/v1                      → jobs, cronjobs
networking.k8s.io/v1          → ingresses, networkpolicies
rbac.authorization.k8s.io/v1  → roles, clusterroles
```

**Storage version** kya hai? etcd mein har object ek hi version mein save hota hai. Aap doosra version maango, toh API server convert karke deta hai. API migration, encryption at rest aur CRDs mein ye kaam aata hai:

```yaml
versions:
- name: v1
  served: true
  storage: true
- name: v1beta1
  served: true
  storage: false
```

`served` matlab API par milega. `storage` matlab isi mein save hoga. Aur storage sirf ek ka `true` ho sakta hai.

### 12. Kubernetes ki philosophy

Pods, Services, Secrets, yahan tak ki Nodes bhi, sab API objects hain. Isliye ek hi `kubectl` sab par chalta hai. YAML ka tareeka sab ke liye same hai. Aapke apne CRDs bhi waise hi treat hote hain. Aur sab kuch audit aur automate ho sakta hai.

Aur peeche ek hi loop chalta hai:

```text
Watch → Analyze → Act → Repeat
```

Dekho, samjho, karo, phir se. Isiliye Kubernetes itna tough hai.

### 13. kubectl Master Toolkit

Ab screen par dhyan! Ye aapka roz ka toolkit hai.

**Cluster ghoomo:**

```bash
kubectl cluster-info
kubectl get nodes
kubectl describe node <node-name>
kubectl top nodes
```

`cluster-info` endpoint batata hai. `get nodes` saare nodes. `describe node` poori kundli. `top nodes` CPU aur memory usage, par iske liye Metrics Server chahiye.

**API samjho:** `kubectl api-versions`, `kubectl api-resources`, aur `kubectl explain pod.spec.containers`.

**Pods ke saath kaam:**

```bash
kubectl get pods -A
kubectl get pods -n kube-system
kubectl get pods -o wide
kubectl describe pod <pod-name>
kubectl logs <pod-name> -c <container>
kubectl exec -it <pod-name> -- /bin/bash
```

`-A` matlab saare namespaces. `-n` ek namespace. `-o wide` Pod ka IP aur node bhi dikhata hai. `describe` mein sabse neeche **Events** dekhna, asli wajah wahin milti hai. `logs -c` ek container ke logs deta hai. Aur `exec -it` container ke andar le jaata hai. Bash nahi mila toh `/bin/sh` try karo.

**Deployments:**

```bash
kubectl rollout status deployment/my-app
kubectl rollout history deployment/my-app
kubectl rollout undo deployment/my-app
```

Status live progress, history purane versions, aur undo ek click mein pichla version. Undo aapki raat bachayega!

**Objects manage karo:**

```bash
kubectl apply -f manifest.yaml
kubectl diff -f manifest.yaml
kubectl delete -f manifest.yaml
kubectl get all -n <namespace>
```

Naam par mat jaana: `get all` sach mein *sab* nahi dikhata. ConfigMaps, Secrets, Ingress aur PVC isme nahi aate.

**Labels aur annotations:**

```bash
kubectl get pods -l app=nginx
kubectl label pod my-pod env=staging
kubectl annotate pod my-pod owner=team-a
```

Pehle se laga label badalna ho, toh `--overwrite` lagao.

## 💻 Practical / Terminal Touch

```bash
# 1. Apna namespace
kubectl create namespace team-alpha

# 2. Do Pods, alag labels
kubectl run web1 --image=nginx -n team-alpha --labels=app=web,env=prod
kubectl run web2 --image=nginx -n team-alpha --labels=app=web,env=dev

# 3. Labels ke saath dekho
kubectl get pods -n team-alpha --show-labels

# 4. Sirf prod
kubectl get pods -n team-alpha -l env=prod

# 5. Safai
kubectl delete namespace team-alpha
```

Expected result: step 3 mein do Pods, step 4 mein sirf `web1`.

⚠️ Step 5 namespace ke andar ka **sab kuch** delete karta hai. Practice mein theek hai, office mein do baar naam padhna!

## 🎯 Summary & Outro

Quick recap question: Pod delete kiya aur wo Terminating mein atak gaya. Pehla shak kispar jayega? Chat mein answer likho!

> 🎤 **Cue:** Answer: finalizer. Phir uske controller ko check karo.

Aaj humne names, labels, namespaces, field selectors, annotations, image policy, finalizers, owners, API versions aur kubectl toolkit cover kar liya hai.

Yaad rakhna: **cluster chhota ho ya bada, jisne labels sahi lagaye, usne aadhi jung jeet li.**

Agle video mein cluster architecture aur high availability. Ek master mar jaye toh kya hoga? Wahin dekhenge. Like, subscribe, aur milte hain!
