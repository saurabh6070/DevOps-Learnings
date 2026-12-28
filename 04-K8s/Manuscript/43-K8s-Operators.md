# 🎬 Kubernetes Operators: Code mein Band DevOps Engineer — Manuscript

> **Source:** [43-K8s-Operators.md](../43-K8s-Operators.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Raat ke 3 baje. Database ka primary node gir gaya. Aapki company mein ek expert hai jise pata hai kya karna hai: replica ko leader banao, backup check karo, naya replica lagao. Wo so raha hai. Phone silent par. 😴

Kya ho agar us expert ka dimaag hi code ban kar cluster mein baitha ho? Kabhi soye na, chhutti na le? Uska naam hai **Operator**.

## 💡 Core Concept (What)

Operator ek program hai jo kisi khaas application ko chalana jaanta hai.

Aaj ki analogy: **autopilot wala pilot**. Aap bolte ho, "Delhi le chalo, 30,000 feet." Autopilot baar baar dekhta hai: height sahi? Direction sahi? Thoda bhatka, theek kiya.

Formula yaad karo:

**Operator = CRD + Controller + us app ka gyaan**

## 🤔 Why

Kubernetes stateless app ka king hai. nginx mara, naya banao, khatam. Par PostgreSQL? Naya Pod bana dena kaafi nahi!

- Leader kaun banega?
- Data sync hua?
- Backup kab, restore kaise?
- Upgrade kis order mein?
- Password aur certificate kab badalna?

Deployment ko ye sab nahi pata. Operator ko pata hai.

## 🧬 Variations: Char shabd, confusion khatam

- **CRD:** naya form chhapwaya. "MySQLCluster ka form aisa hoga."
- **CR:** bhara hua form. "Mujhe 3 replica wala chahiye."
- **Controller:** form padhkar kaam karne wala.
- **Operator:** wo controller jise us app ka **expert gyaan** bhi hai.

Har Operator mein controller hota hai, par har controller Operator nahi. Deployment controller Operator nahi hai, wo generic hai.

## 🏗️ Architecture / Deep Dive

### 1. CRD: Kubernetes ko naya shabd sikhao

```yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: mysqlclusters.db.example.com
spec:
  group: db.example.com
  names:
    kind: MySQLCluster
    plural: mysqlclusters
    singular: mysqlcluster
  scope: Namespaced
  versions:
    - name: v1
      served: true
      storage: true
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              properties:
                replicas:
                  type: integer
                  minimum: 1
                version:
                  type: string
                storageSize:
                  type: string
```

Naam hamesha `plural.group`. `schema` batata hai form mein kya bhar sakte ho.

> 🎤 **Cue:** Note mein `schema` nahi hai. `apiextensions.k8s.io/v1` mein ye zaroori hai, uske bina CRD reject hoga.

### 2. CR: Form bharo

```yaml
apiVersion: db.example.com/v1
kind: MySQLCluster
metadata:
  name: my-database
spec:
  replicas: 3
  version: "8.0"
  storageSize: 10Gi
```

Kitna saaf! Na StatefulSet, na PVC, na Service. Sirf "mujhe kya chahiye".

🗣️ Sirf CRD aur CR banaye, controller nahi lagaya. MySQL banega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi! Form bhar gaya, office mein koi baitha hi nahi.

### 3. Reconcile loop: Dil ki dhadkan

> 🖥️ **Screen:** [43-operator-loop.gif](../images/43-operator-loop.gif)

```text
observe → diff (desired vs actual) → act → repeat
```

1. Aapne CR apply kiya.
2. API server ne etcd mein rakha.
3. Operator, jo khud ek Pod hai, use dekh raha tha.
4. "Chahiye 3, hain 0." Fark mila.
5. StatefulSet, PVC, Services banaye.
6. CR ke `status` mein likha kya hua.
7. Phir se dekhna shuru. Hamesha.

Kisi ne galti se ek Service delete kar di? Agle chakkar mein wapas.

### 4. Paanch levels: Kitna samajhdaar?

> 🖥️ **Screen:** seedhi ki tarah levels dikhao

1. **Basic Install:** install kar deta hai.
2. **Seamless Upgrades:** version badhata hai.
3. **Full Lifecycle:** backup, restore, failure recovery.
4. **Deep Insights:** metrics aur alerts.
5. **Auto Pilot:** khud scale, khud theek, khud tune.

Operator chunte waqt level zaroor dekho. Level 1 wala raat 3 baje nahi bachayega!

### 5. Khud banana ho toh

- **Operator SDK:** Go, Ansible, Helm.
- **Kubebuilder:** Go.
- **Kopf:** Python walon ke liye.
- **KUDO:** YAML-based; ab zyada active nahi, pehle status dekho.
- **Java Operator SDK:** Java.

```bash
operator-sdk init --domain=example.com --repo=github.com/example/mysql-operator
operator-sdk create api --group db --version v1 --kind MySQLCluster --resource --controller

# Ab reconcile ka logic likho

make docker-build docker-push IMG=myrepo/mysql-operator:v1
make deploy IMG=myrepo/mysql-operator:v1
```

Project banao, API aur controller ka dhaancha banao, dimaag likho, image push, deploy. Controller file ka folder version ke saath badla hai: pehle `controllers/`, ab `internal/controller/`.

### 6. Asli duniya ke Operators

- **PostgreSQL:** Zalando, Crunchy.
- **MongoDB** Community Operator.
- **Strimzi:** Kafka.
- **ECK:** Elasticsearch aur Kibana.
- **Prometheus Operator:** poora monitoring.
- **cert-manager:** TLS certificates khud renew.
- **MySQL Operator.**
- **Argo CD Operator:** GitOps.

`OperatorHub.io` par sainkdon milenge.

### 7. OLM: Operators ka manager

Operators install kaun kare, update kaun kare? **Operator Lifecycle Manager**. Catalog se install, upgrades, dependencies, aur RBAC.

```bash
operator-sdk olm install
kubectl create -f https://operatorhub.io/install/prometheus.yaml
```

⚠️ Internet se seedha apply karne se pehle YAML khol kar padho. Operators aksar badi permissions maangte hain!

### 8. Fayde aur nuksaan

**Fayde:** automation, self-healing, har baar same tareeka, tez recovery, expert gyaan reusable, aur sirf YAML se control.

**Nuksaan:** banana mushkil, bug hua toh poora database khatre mein, zyada RBAC permission, testing kathin, aur simple app ke liye overkill.

Makkhi maarne ke liye tank mat laao. nginx ke liye Operator nahi chahiye.

### 9. Operator vs Helm

- **Helm:** Maggi bana kar de di. Kaam khatam.
- **Operator:** poora din kitchen mein khada cook. Namak kam? Theek kar dega.

Helm backup, healing nahi karta. Operator lagataar chalta hai. Aur dono dushman nahi: aksar **Helm se Operator install** karte hain, phir Operator app sambhaalta hai.

### 10. Poori kahani: Kafka

```yaml
apiVersion: kafka.strimzi.io/v1beta2
kind: Kafka
metadata:
  name: my-kafka-cluster
spec:
  kafka:
    replicas: 3
    storage:
      type: persistent-claim
      size: 100Gi
```

Admin ne Strimzi lagaya. Developer ne ye form bhara. Brokers, PVCs, Services, sab ban gaye. Broker mara, Operator ne wapas khada kiya.

> 🎤 **Cue:** Ye samjhane ke liye adhoora example hai. Naye Strimzi mein StatefulSet ki jagah uska apna `StrimziPodSet` hai, ZooKeeper hat chuka hai aur KRaft use hota hai, aur `KafkaNodePool` bhi chahiye. Asli YAML current docs se lo. ⚠️ 3 × 100Gi disk ka cloud bill bhi yaad rakho.

## 💻 Practical / Terminal Touch

Controller ke bina CRD ka kamaal:

```bash
# Section 1 wali CRD crd.yaml mein, section 2 wali CR cr.yaml mein
kubectl apply -f crd.yaml
kubectl wait --for=condition=Established crd/mysqlclusters.db.example.com
kubectl apply -f cr.yaml
kubectl get mysqlclusters
kubectl explain mysqlcluster.spec
kubectl get pods

# ⚠️ CRD delete karne se us type ke saare objects bhi delete ho jaate hain
kubectl delete -f crd.yaml
```

Expected result: Kubernetes ab `mysqlclusters` samajhta hai! Par `get pods` mein koi MySQL nahi. Kyunki controller nahi hai. Yahi to Operator ka asli role hai.

## 🎯 Summary & Outro

Chhe rapid questions:

1. Operator kin do cheezon par bana hai? **CRD aur controller.**
2. CRD vs CR? **Form ka design, bhara hua form.**
3. Reconcile loop? **Dekho, fark nikaalo, theek karo, phir se.**
4. Do real Operators? **Strimzi Kafka, cert-manager certificates.**
5. OLM? **Operators ko install aur update karne wala.**
6. Helm se fark? **Helm ek baar, Operator hamesha.**

> 🎤 **Cue:** Har sawaal par 5 second pause, answers chat mein maango.

Aaj humne Operators, CRD, reconcile loop, levels aur OLM cover kar liya hai.

**Sabse achha engineer wo nahi jo raat 3 baje uthe. Wo hai jisne uthne ki zaroorat hi khatam kar di.**

Agle video mein cluster ka dil: etcd, backup aur restore. Milte hain!
