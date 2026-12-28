# 🎬 ELK Stack on Kubernetes — Manuscript

> **Source:** [53-ELK-Stack.md](../53-ELK-Stack.md)

> **Pehle dekho:** [52-EFK-Stack.md](52-EFK-Stack.md) mein Elasticsearch, Kibana aur logs ka flow hai.

## 🎬 Hook

Hey everyone! Welcome to my channel. Flipkart ke warehouse mein roz laakhon parcel aate hain. Ek banda parcel laata hai, ek team khol kar check karti hai, label lagaati hai, phir sahi rack par rakhti hai.

Logs ke saath bhi yahi: **Filebeat** laata hai, **Logstash** saaf karta hai, **Elasticsearch** rakhta hai, **Kibana** dikhata hai.

## 💡 Core Concept (What)

ELK matlab Elasticsearch, Logstash, Kibana. Teeno Elastic company ke. **Beats** jod do toh naam **Elastic Stack**.

Warehouse analogy:

- **Filebeat:** delivery boy, har gali yaani har node par ek.
- **Logstash:** sorting centre.
- **Elasticsearch:** rack.
- **Kibana:** tracking website.

## 🤔 Why

- Logs khatam ho jaate hain, bikhre hain, aur bohot zyada hain.
- Logstash ganda text ko saaf fields mein todta hai.
- Incident mein ghante nahi, minute lagte hain. MTTR kam.

## 🧬 Variations: Sorting centre kaun?

- **Logstash:** JVM par, bhaari, mushkil transformations ka ustaad.
- **Fluentd:** halka, Kubernetes ka apna.
- **Vector:** Rust mein, bohot tez aur halka.

Aur chhota setup ho toh Logstash hatao, Filebeat seedha Elasticsearch ko.

## 🏗️ Architecture / Deep Dive

### 1. Logstash: Teen kamre

1. **Input:** parcel aaya.
2. **Filter:** kholo, todo, label lagao. `grok`, `json`.
3. **Output:** rack par bhejo.

`grok` ka jaadu:

```text
"GET /pay 500 1.2s"   →   method=GET  path=/pay  status=500  time=1.2
```

Ab "status 500 wale dikhao" ek click hai! Kai pipelines ek saath chal sakti hain.

### 2. Filebeat: Delivery boy

- Halka agent, file padh kar aage bhejta hai.
- Yaad rakhta hai kahan tak padha, isliye restart par wahin se shuru.
- NGINX, MySQL, AWS ke bane banaye **modules**.
- DaemonSet, har node par ek.

Elasticsearch phir StatefulSet, Logstash aur Kibana Deployment.

### 3. Poora safar

> 🖥️ **Screen:** [53-elk-flow.gif](../images/53-elk-flow.gif)

App, node ki file, Filebeat, Logstash, Elasticsearch, Kibana. Aur aakhir mein ElastAlert2 se Slack ya PagerDuty.

Beech mein shipping kyun? Kyunki Pod marte hi file bhi jaati hai. Delivery boy jaldi na aaye toh parcel gaya!

🗣️ Filebeat ka Pod 5 minute band raha. Us beech ke logs gaye? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: aam taur par nahi, wo apni jagah se dobara padhta hai. Par us beech file rotate ho kar mit gayi ya Pod delete ho gaya, toh gaye.

### 4. Deploy: Teen raaste

**Raasta A, Helm charts:**

```bash
helm repo add elastic https://helm.elastic.co
helm repo update
kubectl create namespace logging

helm install elasticsearch elastic/elasticsearch -n logging
helm install kibana elastic/kibana -n logging
helm install filebeat elastic/filebeat -n logging
helm install logstash elastic/logstash -n logging
```

Order dekho: pehle rack, phir screen, phir delivery boy, phir sorting.

> 🎤 **Cue:** Elastic ab in alag alag charts ko aage nahi badhata, wo purane version par ruke hain. Elastic khud **ECK** ki salaah deta hai. Naya setup usi se karo.

⚠️ Elasticsearch chart default mein 3 replicas maangta hai, alag alag nodes par. Ek node ke Minikube par do Pending rahenge. Cloud mein disk ka bill bhi aayega.

**Raasta B, ECK Operator:** Elasticsearch, Kibana aur Beats ab custom resources. Scaling, upgrade, TLS sab operator karega. Production ke liye best. Operators ka episode yaad hai? Yahi hai uska asli use!

**Raasta C, raw YAML:** StatefulSet, DaemonSet, Service, ConfigMap, PVC, sab haath se. Poora control, poori mehnat.

### 5. Kaunsa object kis kaam ka

- StatefulSet: Elasticsearch.
- DaemonSet: Filebeat.
- Deployment: Logstash, Kibana.
- PVC: index ka data.
- ConfigMap: pipeline ki settings.
- Secret: passwords, certificates.
- Service: andar ki baat, `elasticsearch.logging.svc`.
- Ingress: Kibana bahar. ⚠️ Login aur TLS ke bina kabhi nahi!

### 6. Filebeat config

```yaml
filebeat.autodiscover:
  providers:
    - type: kubernetes
      node: ${NODE_NAME}
      hints.enabled: true

output.logstash:
  hosts: ["logstash.logging.svc:5044"]
```

- `autodiscover`: naya Pod aaya, khud pakad lo.
- `node: ${NODE_NAME}`: sirf apni gali ke Pods.
- `hints.enabled`: Pod apne annotation se bata sakta hai "mujhe aise padho".

### 7. Logstash pipeline

```conf
input {
  beats {
    port => 5044
  }
}

filter {
  json {
    source => "message"
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch.logging.svc:9200"]
    index => "k8s-logs-%{+YYYY.MM.dd}"
  }
}
```

Port 5044 dono taraf match. Filter ne JSON khola. Har din naya index.

> 🎤 **Cue:** Note ke filter mein `kubernetes_metadata {}` bhi hai. Ye Fluentd ka plugin hai, Logstash mein aisa filter nahi hota aur pipeline start nahi hogi. Kubernetes ki jaankari Filebeat pehle hi jod deta hai. Version 8 mein `https`, user aur password bhi dena hoga.

### 8. Best practices

- App se hi **JSON** mein log karo:

```text
❌ logger.info(f"User {id} placed order {order_id}")
✅ logger.info("order_placed", extra={"user_id": id, "order_id": order_id})
```

  Python mein `extra` tabhi dikhega jab JSON formatter laga ho.
- ILM aur retention, warna disk full.
- Filebeat, Logstash, Elasticsearch ke beech TLS aur login.
- Requests aur limits, Elasticsearch ko OOM se bachao.
- Anti-affinity, teeno rack ek hi kamre mein nahi.
- ElastAlert2 jaise tool se alerts.
- Bhaari custom shipper ke bajaye Filebeat, Fluentd, Vector.

### 9. Kahan kaam aata hai

- Dard dhoondna: ek error, dasiyon Pods mein, ek search.
- Real-time dashboard.
- Security aur audit.
- Error badhe toh alert.

**Fayde:** ek jagah, scale hota hai, sundar dashboards, dher saare plugins, badi community.
**Dard:** RAM aur disk, capacity planning, shards ki dekhbhaal, security ka setup.

## 💻 Practical / Terminal Touch

ECK se chhota Elasticsearch aur Kibana. Version Elastic ke docs se dekho:

```bash
minikube start -p elk --memory=6g --cpus=4
kubectl create -f https://download.elastic.co/downloads/eck/<version>/crds.yaml
kubectl apply -f https://download.elastic.co/downloads/eck/<version>/operator.yaml
kubectl create namespace logging
```

```yaml
apiVersion: elasticsearch.k8s.elastic.co/v1
kind: Elasticsearch
metadata:
  name: demo
  namespace: logging
spec:
  version: <stack-version>
  nodeSets:
    - name: default
      count: 1
      config:
        node.store.allow_mmap: false
---
apiVersion: kibana.k8s.elastic.co/v1
kind: Kibana
metadata:
  name: demo
  namespace: logging
spec:
  version: <stack-version>
  count: 1
  elasticsearchRef:
    name: demo
```

```bash
kubectl apply -f elk.yaml
kubectl get elasticsearch,kibana -n logging -w

kubectl get secret demo-es-elastic-user -n logging -o jsonpath='{.data.elastic}' | base64 -d; echo
kubectl port-forward svc/demo-kb-http 5601:5601 -n logging

minikube delete -p elk
```

Expected result: dono `green`, phir `https://localhost:5601` par Kibana. User `elastic`. Browser certificate ki warning dega, lab mein theek hai.

**Homework:** note ke 5 steps. Cluster, Elasticsearch plus Kibana, phir Filebeat DaemonSet, sample logs, aur error rate ka dashboard. Screenshot community mein share karo, password chhupa kar!

## 🎯 Summary & Outro

Quick recap question: Logstash pipeline ke teen hisse? Type in the chat!

> 🎤 **Cue:** Answer: input, filter, output.

Aaj humne Filebeat, Logstash, Helm vs ECK vs YAML, aur best practices cover kar liya hai.

**Data sabke paas hota hai. Jeetta wo hai jo use dhoond sakta hai.**

Agle video mein services ke beech ka traffic police: Istio! Milte hain!
