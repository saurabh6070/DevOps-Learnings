# 🎬 Helm: Kubernetes ka App Store — Manuscript

> **Source:** [42-Helm.md](../42-Helm.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. WhatsApp install karna hai. Kya aap 25 files download karke ek ek sahi folder mein rakhte ho? Nahi! Play Store, Install, khatam. Update aaya? Ek tap.

Toh Kubernetes mein Prometheus lagane ke liye 40 YAML files kyun apply karein? Aa gaya **Helm**!

## 💡 Core Concept (What)

Helm Kubernetes ka **package manager** hai. Ubuntu ke `apt` jaisa.

Aaj ki analogy: **Maggi**.

- **Chart:** Maggi ka packet, sab kuch andar.
- **values.yaml:** aapka swaad. Mirchi zyada, namak kam.
- **Release:** aapki plate mein bani hui Maggi.
- **Repository:** dukaan.

Ek packet, har ghar mein alag swaad. Ek chart, har environment mein alag settings.

## 🤔 Why

Bina Helm:

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f configmap.yaml
kubectl apply -f ingress.yaml
```

Ab yahi dev ke liye, staging ke liye, prod ke liye. Teen copies! Ek badli, do bhool gaye. Helm deta hai:

- Template ek, values alag.
- Release ki history.
- Ek command rollback.
- Doosron ke bane charts seedha use.

## 🧬 Variations: Helm 2 vs Helm 3

- **Helm 2:** cluster ke andar **Tiller** baitha tha, aksar poore cluster ka admin. Security ka bada sirdard.
- **Helm 3:** Tiller gaya. Helm sirf aapke laptop par, aapki hi kubeconfig ki permission se.

Interview ka guaranteed sawaal: "Tiller kya tha?" Ab pata hai! Helm 4 bhi aa chuka hai, usme bhi Tiller nahi hai. Aaj ki basics dono mein kaam aati hain, par apne version ke docs dekho.

## 🏗️ Architecture / Deep Dive

### 1. Kaise baat karta hai

Helm CLI, seedha API server, aur cluster. Release ki jaankari kahan? Usi namespace mein **Secret** ban kar.

### 2. Chart ke andar

> 🖥️ **Screen:** [42-chart-structure.png](../images/42-chart-structure.png)

- `Chart.yaml`: packet par likha naam aur version.
- `values.yaml`: default swaad.
- `charts/`: doosre charts jinpar ye depend karta hai.
- `templates/`: asli YAML, khaali jagah ke saath.
- `_helpers.tpl`: baar baar use hone wale tukde.
- `NOTES.txt`: install ke baad dikhne wala message.
- `.helmignore`: kya pack nahi karna.

```yaml
apiVersion: v2
name: mychart
description: A Helm chart for my application
version: 0.1.0
appVersion: "1.0.0"
```

`version` packet ka, `appVersion` andar ki app ka. Alag alag badal sakte hain.

```yaml
replicaCount: 2
image:
  repository: nginx
  tag: "1.25"
service:
  type: ClusterIP
  port: 80
```

### 3. Template ka jaadu

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-deployment
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}
    spec:
      containers:
        - name: {{ .Chart.Name }}
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
```

`{{ }}` matlab khaali jagah, "yahan value bharo". `.Values.replicaCount` seedha `values.yaml` se 2.

> 🎤 **Cue:** Note ke chhote example mein `selector` aur `labels` nahi hain, unke bina Deployment reject hoga. Yahan jod diye hain.

Built-in objects:

- `.Values`: values file ya `--set`.
- `.Release`: naam, namespace, install hai ya upgrade.
- `.Chart`: Chart.yaml ki baatein.
- `.Files`: chart ki doosri files.
- `.Capabilities`: cluster ka version.

> 🖥️ **Screen:** [42-helm-render-flow.gif](../images/42-helm-render-flow.gif)

Template aur values mile, saada YAML bana, API server ko gaya, aur history Secret mein. Rendering **aapki machine** par hoti hai.

### 4. Dukaan: Repositories

```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update
helm search repo nginx
helm repo list
```

Dukaan jodo, stock refresh karo, dhoondo, list dekho. `repo update` bhoole toh purana version milega.

Popular: Bitnami, Prometheus Community, Ingress-Nginx, Elastic.

> 🎤 **Cue:** Bitnami ne 2025 mein apni free images ka tareeka badla hai, kai purani images legacy repo mein chali gayi. Demo se pehle chart test kar lo.

### 5. Install

```bash
helm install my-release bitnami/nginx
helm install my-release ./mychart -f custom-values.yaml
helm install my-release ./mychart --set replicaCount=3
helm install my-release ./mychart -n my-namespace --create-namespace
```

- Dukaan se.
- Apni values file se.
- Ek chhota change, seedha command mein.
- Khaas namespace mein, na ho toh bana do.

Ye chaar alag tareeke hain, chaaron ek saath mat chalana, naam same hai!

🗣️ `values.yaml` mein replicas 2, `-f` file mein 4, `--set` mein 6. Kaun jeetega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: `--set`, yaani 6.

### 6. Dekho

```bash
helm list
helm list -A
helm status my-release
helm get values my-release
helm get manifest my-release
```

`get values` sirf aapke badle hue values, `--all` lagao toh sab. `get manifest` asli YAML jo cluster mein gaya. Debugging mein sona!

### 7. Upgrade aur rollback

> 🖥️ **Screen:** [42-release-lifecycle.gif](../images/42-release-lifecycle.gif)

```bash
helm upgrade my-release ./mychart --set replicaCount=5
helm history my-release
helm rollback my-release 1
```

Dhyan se: rollback revision 1 par **wapas nahi jaata**. Wo **revision 3** banata hai, jisme 1 ki settings hain. History kabhi mit ti nahi.

⚠️ Do cautions: rollback database ka data wapas nahi laata. Aur upgrade mein pehle wale `--set` dobara dena mat bhoolo. Isliye values file Git mein rakho.

CI/CD mein ye use hota hai: `helm upgrade --install`. Nahi hai toh install, hai toh upgrade.

### 8. Hatana

```bash
helm uninstall my-release
```

⚠️ Release ke objects aur history dono gaye. `--keep-history` se history bachti hai. CRDs aur StatefulSet ke PVCs aksar pade rehte hain, alag se dekhna.

### 9. Test aur debug

```bash
helm template ./mychart
helm install --dry-run --debug my-release ./mychart
helm lint ./mychart
```

- `template`: YAML dikhao, cluster ko mat chhuo.
- `--dry-run --debug`: install ka natak.
- `lint`: galti pakdo.

### 10. Apna chart

```bash
helm create mychart
helm package mychart
helm dependency update mychart
```

Naya dhaancha, `.tgz` packet, aur dependencies download. Note mein aakhri command bina path ke hai; tab wo current folder ko chart maanti hai.

### 11. Hooks: Sahi waqt par kaam

- `pre-install`, `post-install`
- `pre-upgrade`, `post-upgrade`
- `pre-delete`, `post-delete`

```yaml
metadata:
  annotations:
    "helm.sh/hook": pre-install
```

Classic use: naya app aane se pehle database migration ka Job. Maggi daalne se pehle paani ubalna chahiye!

### 12. Dependencies

```yaml
dependencies:
  - name: redis
    version: "17.x.x"
    repository: "https://charts.bitnami.com/bitnami"
```

```bash
helm dependency update
```

App ke saath Redis bhi, ek hi install mein.

### 13. Best practices

- Chart version pin karo: `--version x.y.z`.
- Secrets `values.yaml` mein nahi. Helm Secrets, Sealed Secrets, ya External Secrets.
- Har deploy se pehle `lint` aur `template`.
- `values-dev.yaml`, `values-prod.yaml`.
- `helm diff` plugin se pehle fark dekho.
- Naam saaf: `app-env-component`.

### 14. Interview round

> 🎤 **Cue:** Har sawaal ke baad 5 second pause.

1. **Helm kya solve karta hai?** Templating, versions, rollback, sharing.
2. **Helm 2 vs 3?** Tiller gaya, ab client-only.
3. **`values.yaml` kya hai?** Default settings, templates ke `.Values` mein bharti hain.
4. **Failed release ka rollback?** `helm history`, phir `helm rollback <release> <revision>`.
5. **`pre-install` hook kahan?** App se pehle migration ya check.
6. **State kahan rehti hai?** Release ke namespace mein Secrets.

## 💻 Practical / Terminal Touch

```bash
helm create mychart
helm lint ./mychart
helm template ./mychart --set replicaCount=3 | grep replicas

helm install demo ./mychart
kubectl get pods
helm upgrade demo ./mychart --set replicaCount=3
helm history demo
helm rollback demo 1
helm history demo
kubectl get secrets | grep helm

helm uninstall demo
rm -r mychart
```

Expected result: history mein teen revisions, teesre par "Rollback to 1". Pods 1, phir 3, phir 1. Aur Secrets mein `sh.helm.release.v1.demo.v1`, `v2`, `v3`. Helm ki diary pakdi gayi!

## 🎯 Summary & Outro

Quick recap question: chart aur release mein kya fark hai? Comment karo.

> 🎤 **Cue:** Answer: chart packet hai, release usse bani chalti hui cheez.

Aaj humne charts, templates, values, repositories, rollback aur hooks cover kar liya hai.

**Copy-paste se kaam chalta hai. Package banane se career chalta hai.**

Helm install karke chala jaata hai. Agar koi chahiye jo app ki 24 ghante dekhbhaal kare? Agla video: Operators. Milte hain!
