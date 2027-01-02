# 🎬 EFK Stack: Saare Logs Ek Jagah — Manuscript

> **Source:** [52-EFK-Stack.md](../52-EFK-Stack.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Zomato par payment fail hua. Aapne complaint ki. Company ke paas 200 microservices, 5000 Pods. Aapka ek error kahan hai? Aur wo Pod toh raat ko hi delete ho gaya!

`kubectl logs` se dhoondoge toh retirement aa jayegi. Iska jawab hai **EFK**: Elasticsearch, Fluentd, Kibana.

## 💡 Core Concept (What)

Aaj ki analogy: **akhbaar**.

- **Fluentd:** har shehar ka reporter, khabar jama karta hai.
- **Elasticsearch:** archive, jahan har khabar index ke saath rakhi hai.
- **Kibana:** akhbaar ka page, jahan aap padhte aur dhoondte ho.

## 🤔 Why

- Pod gaya, toh uske logs bhi gaye.
- Logs dher saare nodes par bikhre hain.
- Services badhe toh haath se dekhna impossible.
- Ek jagah chahiye jahan search ho sake.

## 🧬 Variations: Logging parivaar

- **ELK:** reporter Logstash. Bhaari, taakatwar.
- **EFK:** Fluentd. Halka, Kubernetes ka dost.
- **Fluent Bit:** aur bhi halka, C mein likha.
- **Loki:** Grafana ka. Poora text index nahi karta, sirf labels. Sasta.

Fluentd CNCF graduated project hai, aur Fluent Bit usi ka chhota bhai.

> 🎤 **Cue:** Note mein Loki ke saath Promtail likha hai. Promtail ab retire ho gaya hai, uski jagah Grafana Alloy.

## 🏗️ Architecture / Deep Dive

### 1. Teen kirdaar

**Elasticsearch:** distributed search engine. Har log ek JSON **document**, documents ka dher ek **index**. Shards aur replicas se failta hai.

**Fluentd:** har node ke `/var/log/containers/*.log` padhta hai. Phir har line par stamp lagata hai: kaunsa Pod, namespace, container.

**Kibana:** browser UI. **KQL** se search, graphs, time filter, alerts. Jaise:

```text
kubernetes.namespace_name : "payment" and log : *timeout*
```

### 2. Ek log ka safar

> 🖥️ **Screen:** [52-efk-flow.gif](../images/52-efk-flow.gif)

1. App ne `stdout` par likha.
2. Container runtime ne node par file mein rakha.
3. Fluentd ne file padhi.
4. Parse kiya, Pod ka naam aur labels jode.
5. Elasticsearch ko bheja.
6. Wahan roz ke index mein store, jaise `logstash-2026.07.30`.
7. Kibana mein aapne dhoonda.

App ko kuch pata nahi. Usse bas `stdout` par likhna hai, file mein nahi! Ye rule yaad rakhna.

### 3. Kaun kis Kubernetes object mein?

- Elasticsearch: **StatefulSet**. Pakka naam aur apni disk chahiye.
- Fluentd: **DaemonSet**. Har node par ek reporter.
- Kibana: **Deployment**. Apna data nahi rakhta.

Saathi: PVC data ke liye, ConfigMap Fluentd ki settings ke liye, Services, aur `logging` namespace. Aur **ServiceAccount plus RBAC**, kyunki Fluentd ko API server se Pod ki jaankari poochni hai.

🗣️ Cluster mein 7 nodes hain. Fluentd ke kitne Pods? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: 7. Bas control plane ke taint ke liye toleration chahiye, warna wahan nahi jayega.

### 4. YAML dekhte hain

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: logging
```

**Elasticsearch:**

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: elasticsearch
  namespace: logging
spec:
  serviceName: elasticsearch
  replicas: 3
  selector:
    matchLabels:
      app: elasticsearch
  template:
    metadata:
      labels:
        app: elasticsearch
    spec:
      containers:
        - name: elasticsearch
          image: docker.elastic.co/elasticsearch/elasticsearch:8.13.0
          ports:
            - containerPort: 9200
            - containerPort: 9300
          volumeMounts:
            - name: es-data
              mountPath: /usr/share/elasticsearch/data
  volumeClaimTemplates:
    - metadata:
        name: es-data
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 10Gi
```

`9200` par hum baat karte hain, `9300` par nodes aapas mein.

> 🎤 **Cue:** Note mein `volumeMounts` nahi hai, toh PVC banti par use nahi hoti. Yahan jod diya hai. Phir bhi ye seekhne wala dhaancha hai: teen nodes ko ek cluster banne ke liye discovery settings chahiye, aur version 8 mein TLS aur password default se on hain, isliye seedha `http` se Kibana nahi judega.

**Fluentd:**

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: fluentd
  namespace: logging
spec:
  selector:
    matchLabels:
      app: fluentd
  template:
    metadata:
      labels:
        app: fluentd
    spec:
      serviceAccountName: fluentd
      containers:
        - name: fluentd
          image: fluent/fluentd-kubernetes-daemonset:v1-debian-elasticsearch
          env:
            - name: FLUENT_ELASTICSEARCH_HOST
              value: "elasticsearch.logging.svc.cluster.local"
            - name: FLUENT_ELASTICSEARCH_PORT
              value: "9200"
          volumeMounts:
            - name: varlog
              mountPath: /var/log
      volumes:
        - name: varlog
          hostPath:
            path: /var/log
```

Asli khel `hostPath` ka hai: node ka `/var/log` seedha Pod ke andar. Aur `env` mein archive ka pata.

**Kibana:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: kibana
  namespace: logging
spec:
  replicas: 1
  selector:
    matchLabels:
      app: kibana
  template:
    metadata:
      labels:
        app: kibana
    spec:
      containers:
        - name: kibana
          image: docker.elastic.co/kibana/kibana:8.13.0
          ports:
            - containerPort: 5601
          env:
            - name: ELASTICSEARCH_HOSTS
              value: "http://elasticsearch.logging.svc.cluster.local:9200"
```

Kibana aur Elasticsearch ka version same rakho. Production ke liye limits, TLS, auth aur RBAC bhi jodna hai.

### 5. Fayde aur dard

**Fayde:** ek jagah sab logs, tez search, dashboards, har node automatic, dher saare plugins, aur core features free.

**Dard:**

- Elasticsearch RAM ka bhooka hai.
- Cluster sambhaalna mehnat ka kaam.
- Bina sahi sharding ke bade volume par atakta hai.
- Security alag se.
- Purane index delete na kiye toh disk full. Iska ilaaj **ILM**, Index Lifecycle Management.

⚠️ Logs mein password aur card number kabhi mat likho. Yahan sabko dikhenge!

### 6. Interview round

> 🎤 **Cue:** Har sawaal ke baad 5 second pause.

1. **Fluentd DaemonSet kyun?** Har node par theek ek chahiye.
2. **Elasticsearch StatefulSet kyun?** Pakki pehchaan aur disk.
3. **Node par logs kahan?** `/var/log/containers/`, jo `/var/log/pods/` ke links hain.
4. **Fluentd vs Fluent Bit?** Zyada plugins vs halka.
5. **EFK mein Logstash ki jagah?** Fluentd.

## 💻 Practical / Terminal Touch

Poora EFK laptop par bhaari hai. Reporter ka kaam haath se karte hain:

```bash
minikube start -p akhbaar
kubectl run khabar --image=busybox:1.36 -- sh -c 'while true; do echo "payment timeout order=42"; sleep 2; done'
kubectl wait --for=condition=Ready pod/khabar

minikube ssh -p akhbaar -- "ls /var/log/containers | grep khabar"
minikube ssh -p akhbaar -- "sudo sh -c 'tail -3 /var/log/containers/khabar*.log'"

kubectl delete pod khabar --grace-period=1
minikube ssh -p akhbaar -- "ls /var/log/containers | grep khabar || echo 'khabar gayi'"
minikube delete -p akhbaar
```

Expected result: file ke naam mein hi Pod, namespace aur container likha hai. Yahin se Fluentd ko pata chalta hai! Aur Pod delete hote hi file bhi gayi. Isliye logs turant kahin aur bhejne padte hain.

## 🎯 Summary & Outro

Quick recap question: app ko logs kahan likhne chahiye? Type in the chat!

> 🎤 **Cue:** Answer: stdout aur stderr.

Aaj humne Elasticsearch, Fluentd, Kibana, unke objects aur poora flow cover kar liya hai.

**Pod marte hain. Unki kahani nahi marni chahiye.**

Agle video mein F ki jagah L: ELK stack, aur use sach mein install karenge. Milte hain!
