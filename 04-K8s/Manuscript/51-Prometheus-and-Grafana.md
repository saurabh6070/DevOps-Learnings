# 🎬 Prometheus aur Grafana: Cluster ka CCTV — Manuscript

> **Source:** [51-Prometheus-and-Grafana.md](../51-Prometheus-and-Grafana.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Haath mein smartwatch hai? Heart rate, neend, kadam. Aur rate zyada hua toh watch khud vibrate karti hai. Aap bimaar padne se **pehle** jaan jaate ho.

Aapka cluster? Kya wo tab batata hai jab Twitter par log gaali de rahe hote hain? Aaj cluster ko smartwatch pehnate hain: **Prometheus aur Grafana**.

## 💡 Core Concept (What)

- **Prometheus:** watch ka sensor. Number padhta hai, time ke saath store karta hai.
- **Grafana:** watch ki sundar screen, graphs.
- **Alertmanager:** vibration. Sahi insaan tak message.

Prometheus **pull** karta hai. Apps bhejti nahi, Prometheus har thodi der mein khud poochta hai, "nabz dikhao".

## 🤔 Why

- Pods aate jaate rehte hain, IP badalte hain. Prometheus unhe API server se khud dhoondta hai.
- Graph dekho, tukka nahi.
- Kubernetes mein ye industry standard hai, CNCF project.

## 🧬 Variations: Install ke teen raaste

- **kube-prometheus-stack, Helm:** sab ek packet mein. Recommended.
- **Prometheus Operator:** khud control.
- **Manual YAML:** poora control, poora sirdard.

## 🏗️ Architecture / Deep Dive

### 1. Kaun kaun hai

> 🖥️ **Screen:** [51-monitoring-architecture.png](../images/51-monitoring-architecture.png)

- **node-exporter:** machine ki CPU, memory, disk.
- **kube-state-metrics:** Kubernetes objects ki haalat. Kitne replicas chahiye, kitne hain.
- **cAdvisor:** kubelet ke andar, containers ka usage.
- **App Pods:** apna `/metrics` page.
- **Prometheus server** beech mein, **Grafana** upar, **Alertmanager** baaju mein.
- **Service discovery:** targets ki list API server se.

### 2. Number aate kaise hain

> 🖥️ **Screen:** [51-scrape-flow.gif](../images/51-scrape-flow.gif)

API server se list, filter, har target ka `/metrics` kholo, time aur labels ke saath store. Phir Grafana PromQL se poochta hai.

Purana tareeka, annotations:

```yaml
metadata:
  annotations:
    prometheus.io/scrape: "true"
    prometheus.io/port: "9100"
    prometheus.io/path: "/metrics"
```

Ye tabhi chalta hai jab Prometheus ki config inhe padhti ho. Operator wale setup mein default se nahi.

### 3. ServiceMonitor: Naya tareeka

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: my-app-monitor
  labels:
    release: monitoring
spec:
  selector:
    matchLabels:
      app: my-app
  endpoints:
    - port: metrics
      interval: 30s
      path: /metrics
```

Matlab: "`app: my-app` label wali Service, uske `metrics` naam ke port se, har 30 second mein." Port ka **naam** hai, number nahi. Service nahi hai? **PodMonitor**.

⚠️ `release` label aapke **Helm release ke naam** se match hona chahiye. Hum release ka naam `monitoring` rakhenge. Note mein `release: prometheus` hai, wo hamare install ke saath chup-chaap ignore ho jayega! "Target dikh nahi raha" ki number one wajah.

### 4. Install

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

helm install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace
```

Ek command, poora CCTV room.

### 5. Storage

- Apni time-series database, disk par.
- Prometheus ka default **15 din**, `--storage.tsdb.retention.time`. Helm chart ka default alag ho sakta hai, values dekho.
- ⚠️ Chart mein storage set nahi kiya toh data emptyDir mein, Pod gaya toh history gayi. PVC lagao.
- Saalon ka data? **Thanos, Cortex, Mimir**.

### 6. PromQL: Sawaal poochna

> 🖥️ **Screen:** Prometheus UI, ek ek query

```text
up
node_memory_MemAvailable_bytes
rate(container_cpu_usage_seconds_total[5m])
sum(kube_pod_status_phase{phase="Running"}) by (namespace)
kube_deployment_status_replicas_unavailable > 0
```

- `up`: kaun zinda, 1 ya 0. Hamesha isse shuru.
- Node par khaali memory, bytes mein.
- `rate(...[5m])`: CPU counter sirf badhta hai, bike ke odometer jaisa. `rate` use speedometer banata hai.
- Har namespace mein kitne Running Pods.
- Kis Deployment ke replicas gayab hain.

🗣️ `up` ne 0 diya. App mari ya Prometheus pahunch nahi paya? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: dono ho sakta hai. Matlab sirf itna ki scrape fail hua. Targets page par error dekho.

### 7. Grafana

Stack ke saath aa chuka hai. Akela chahiye ho toh:

```bash
helm repo add grafana https://grafana.github.io/helm-charts
helm install grafana grafana/grafana --namespace monitoring
```

⚠️ Dono mat karo, do Grafana ho jayenge! Chart ka current repo Grafana ke docs mein check kar lo.

Password:

```bash
# Akela Grafana
kubectl get secret grafana -n monitoring \
  -o jsonpath="{.data.admin-password}" | base64 --decode

# Hamare stack mein, release ka naam aage lagta hai
kubectl get secret monitoring-grafana -n monitoring \
  -o jsonpath="{.data.admin-password}" | base64 --decode
```

User `admin`. ⚠️ Password screen recording mein mat dikhana.

**Data source:** stack mein pehle se juda hai. Akele Grafana ke liye:

```yaml
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus-operated.monitoring.svc:9090
    isDefault: true
```

**Bane banaye dashboards:** Dashboards, New, Import, ID daalo.

- `315`: cluster overview.
- `1860`: Node Exporter Full, sabka favourite.
- `6417`: Pods.
- `13332`: kube-state-metrics.

Kuch purane hain, naye metric naamon ke saath khaali panel dikha sakte hain.

**Dashboard as code:**

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-dashboard
  labels:
    grafana_dashboard: "1"
data:
  my-dashboard.json: |
    { ... dashboard JSON ... }
```

Label dekh kar Grafana ka sidecar khud load kar leta hai. Dashboard Git mein, haath se banaya hua kabhi khoyega nahi.

### 8. Alerts: Watch vibrate kare

> 🖥️ **Screen:** [51-alert-flow.gif](../images/51-alert-flow.gif)

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: high-cpu-alert
  labels:
    release: monitoring
spec:
  groups:
    - name: cpu-alerts
      rules:
        - alert: HighCPUUsage
          expr: sum(rate(container_cpu_usage_seconds_total[5m])) by (pod) > 0.9
          for: 5m
          labels:
            severity: critical
          annotations:
            summary: "High CPU usage detected on {{ $labels.pod }}"
```

- `expr`: condition. Dhyan: `0.9` matlab **0.9 core**, 90 percent nahi!
- `for: 5m`: paanch minute tak lagataar ho, tabhi. Seedhi chadhne par heart rate badha, uspar ambulance mat bulao.
- Pehle **pending**, phir **firing**.

Kahan bhejna hai, Alertmanager:

```yaml
route:
  receiver: "slack-notifications"
  group_by: ["alertname", "namespace"]
receivers:
  - name: "slack-notifications"
    slack_configs:
      - api_url: "https://hooks.slack.com/services/XXX"
        channel: "#alerts"
```

`group_by`: 50 Pods gire toh 50 message nahi, ek. Raat ki neend bachti hai!

**Prometheus faisla karta hai, Alertmanager pahunchata hai.**

### 9. Security

- Alag ServiceAccount, sirf padhne ki permission.
- Grafana par SSO ya LDAP.
- Grafana TLS wale Ingress ke peeche. Prometheus internet par **kabhi nahi**, usme default login hi nahi hota.
- NetworkPolicy.
- Slack webhook Secret mein, ConfigMap mein nahi.

### 10. Best practices

- Lambi history ke liye remote-write.
- Labels har jagah same: `namespace`, `app`, `team`.
- Annotations se behtar ServiceMonitor.
- Kam aur kaam ke alerts. Roz bajne wala alarm koi nahi sunta.
- Dashboards folders mein, sab kuch Git mein, aur alerts pehle staging mein.

## 💻 Practical / Terminal Touch

Install ke baad:

```bash
# Prometheus Pods
kubectl get pods -n monitoring

# Prometheus UI, localhost:9090
kubectl port-forward svc/prometheus-operated 9090:9090 -n monitoring

# Grafana UI, localhost:3000
kubectl port-forward svc/monitoring-grafana 3000:80 -n monitoring

# Akela Grafana install kiya ho toh Service ka naam grafana hai
kubectl port-forward svc/grafana 3000:80 -n monitoring

kubectl get servicemonitors -n monitoring
kubectl get prometheusrules -n monitoring

# Alertmanager UI, localhost:9093
kubectl port-forward svc/alertmanager-operated 9093:9093 -n monitoring

# Safai
helm uninstall monitoring -n monitoring
kubectl delete namespace monitoring
```

Har port-forward alag terminal mein, `Ctrl+C` se band. Laptop par kam se kam 4 GB memory khaali rakho.

Expected result: Prometheus mein `up` query par kai `1`. Grafana mein bane banaye Kubernetes dashboards, live graphs ke saath. Local cluster mein scheduler ya etcd ke kuch targets down dikh sakte hain, wo normal hai. Uninstall ke baad CRDs reh jaate hain, disposable cluster ho toh cluster hi delete karo.

## 🎯 Summary & Outro

Quick recap question: Prometheus push karta hai ya pull? Type in the chat!

> 🎤 **Cue:** Answer: pull.

Aaj humne metrics, ServiceMonitor, PromQL, Grafana aur alerts cover kar liya hai.

**Jo naapa nahi ja sakta, use sudhaara nahi ja sakta.**

Metrics batate hain *ki* kuch galat hai. *Kya* galat hai, wo logs batayenge. Agla video: EFK stack. Subscribe, milte hain!
