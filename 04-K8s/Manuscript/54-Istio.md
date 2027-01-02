# 🎬 Istio: Microservices ka Traffic Police — Manuscript

> **Source:** [54-Istio.md](../54-Istio.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Netflix naya recommendation system laaya. Kya ek saath sab users ko de diya? Bilkul nahi! Pehle 5 percent ko. Sab theek? 20. Phir 50. Phir sab.

Ye traffic ko percentage mein baantna, wo bhi bina code badle, kaise? Aaj milte hain **Istio** se.

## 💡 Core Concept (What)

Istio ek **service mesh** hai. Services ke beech ki baatcheet sambhaalta hai.

Aaj ki analogy: **bade netaaon ke secretary**. Do neta seedha baat nahi karte. Neta A apne secretary ko bolta hai, wo secretary B ko, aur wo neta B ko.

- **Neta:** aapki app.
- **Secretary:** Envoy proxy, har Pod mein ek.
- **Head office:** istiod, jo saare secretaries ko rules deta hai.

Secretary call record karta hai, pehchaan check karta hai, code language mein baat karta hai, phone na uthe toh dobara lagata hai. Neta ko kuch pata nahi!

## 🤔 Why

- Service ka pata aur load balancing.
- Kaun kisse baat kar raha hai, dikhta nahi tha.
- Services ke beech baat khuli thi, encrypt nahi.
- Failure test karna mushkil.
- "Kaun kisko bula sakta hai" ka control nahi.

Paanch problem, ek mesh, zero code change.

## 🧬 Variations: Sidecar vs Ambient

- **Sidecar mode:** har Pod mein apna secretary. Aaj ka topic, sabse common.
- **Ambient mode:** har node par ek shared proxy, zaroorat ho toh alag waypoint. Kam memory. Naya, ab stable.

Interview mein ambient ka naam le liya, toh impression pakka!

## 🏗️ Architecture / Deep Dive

### 1. Do planes

> 🖥️ **Screen:** [54-istio-architecture.png](../images/54-istio-architecture.png)

**Control plane, istiod.** Pehle teen alag the, ab ek:

- **Pilot:** traffic ke rules.
- **Citadel:** certificates.
- **Galley:** config check.

**Data plane, Envoy sidecars.** Asli traffic yahin se: load balancing, TLS, retries, circuit breaking, metrics.

### 2. Ek call ka safar

> 🖥️ **Screen:** [54-sidecar-request.gif](../images/54-sidecar-request.gif)

1. App A ne B ko bulaya, call chupke se apne Envoy ke paas gayi.
2. Envoy A ne rules dekhe, Pod chuna.
3. Encrypt karke bheja, dono ne ID dikhayi: **mTLS**.
4. Envoy B ne check kiya, "A ko permission hai?", phir app ko diya.
5. Sab kuch note ho gaya.

### 3. Gateway: Main gate

```yaml
apiVersion: networking.istio.io/v1
kind: Gateway
metadata:
  name: my-gateway
spec:
  selector:
    istio: ingressgateway
  servers:
    - port:
        number: 80
        name: http
        protocol: HTTP
      hosts:
        - "*"
```

Mesh mein bahar se ghusne ka darwaza. Kaunsa port, kaunsa domain. Aage kahan jaana hai, ye agla object batayega.

> 🎤 **Cue:** Note mein `v1beta1` hai, wo ab bhi chalta hai. Naye Istio mein `v1`. Aur Istio ab Kubernetes Gateway API bhi support karta hai; naam same, `apiVersion` alag, confuse mat hona.

### 4. VirtualService: Rasta

> 🖥️ **Screen:** [54-canary-routing.gif](../images/54-canary-routing.gif)

```yaml
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: reviews-route
spec:
  hosts:
    - reviews
  http:
    - route:
        - destination:
            host: reviews
            subset: v1
          weight: 80
        - destination:
            host: reviews
            subset: v2
          weight: 20
```

Netflix wala khel! 80 purane par, 20 naye par. Theek raha toh weight badhao. Gadbad? `20` ko `0` karo, ek second mein sab safe.

### 5. DestinationRule: v1 hai kaun?

```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: reviews-destination
spec:
  host: reviews
  subsets:
    - name: v1
      labels:
        version: v1
    - name: v2
      labels:
        version: v2
```

VirtualService ne bola "v1 ko bhejo". Ye batata hai v1 matlab `version: v1` label wale Pods. Load balancing aur connection ki settings bhi yahin.

Dono saath chahiye. Ye wala bhoole toh traffic ko raasta nahi milega, 503 error!

🗣️ Weight 80 aur 20. 10 request bheji, theek 2 hi v2 par jayengi? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: zaroori nahi, ye average hai. 1000 bhejo toh 20 percent ke kareeb.

### 6. Do aur

- **ServiceEntry:** bahar ki service, jaise payment gateway, ko mesh ki list mein jodo.
- **PeerAuthentication:** encryption zaroori ya nahi.
- **AuthorizationPolicy:** kaun kisko bula sakta hai.

### 7. Traffic ke chhe superpower

- **Canary:** 90 aur 10.
- **A/B testing:** header ya cookie dekh kar.
- **Timeouts aur retries:** atak gaya toh dobara.
- **Circuit breaking:** bimaar Pod ko traffic band. Ghar ka MCB!
- **Fault injection:** jaan boojh kar delay ya error, test ke liye.
- **Mirroring:** asli traffic ki copy naye version ko, user ko pata bhi nahi.

### 8. Security

```yaml
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
spec:
  mtls:
    mode: STRICT
```

- mTLS apne aap, certificate khud badalte hain.
- Har service ki pakki ID, SPIFFE.
- AuthorizationPolicy se method aur path tak control.

Default mode **PERMISSIVE** hai: encrypted bhi chalega, khula bhi. `STRICT` mein sirf encrypted. Ye YAML jis namespace mein lagao, wahin tak. Poore mesh ke liye `istio-system` mein.

⚠️ STRICT se pehle dekho sab Pods mein sidecar hai, warna bina sidecar wale atak jayenge.

### 9. Observability

Bina code ke:

- Metrics: Prometheus, Grafana.
- Tracing: Jaeger, Zipkin. App ko bas trace headers aage bhejne padte hain.
- Naksha: **Kiali**, sabse mazedaar!
- Access logs: Envoy.

`samples/addons/` mein sab ready hai.

### 10. Install

```bash
curl -L https://istio.io/downloadIstio | sh -
cd istio-*
export PATH=$PWD/bin:$PATH

istioctl install --set profile=demo -y
kubectl label namespace default istio-injection=enabled
kubectl apply -f samples/bookinfo/platform/kube/bookinfo.yaml
kubectl get pods
```

- Download, folder, PATH.
- `demo` profile seekhne ke liye, production ke liye `default`.
- Label: "is namespace mein har naye Pod ko secretary do".
- Bookinfo sample app.
- Aur dekho `2/2`: app plus proxy!

⚠️ Label sirf **naye** Pods par asar karta hai. Purane Pods ho toh `kubectl rollout restart deployment`. `1/1` dikhe toh yahi wajah.

### 11. Kubernetes vs Istio

- Service discovery: dono mein.
- Load balancing: basic vs weight aur location ke hisaab se.
- mTLS: nahi vs automatic.
- Traffic split: mushkil vs aasaan.
- Observability: khud lagao vs built-in.
- Retry: app likhe vs sidecar kare.

**Fayde:** code nahi badla, ek security policy, poori visibility, safe release, multi-cluster.
**Dard:** ek aur system sambhaalo, thodi latency aur memory, seekhna mushkil, debug ke naye tools.

3 services hain? Istio mat lagao. 300 hain? Tab socho.

### 12. Roz ke commands

```bash
istioctl analyze
istioctl proxy-status
istioctl dashboard kiali
kubectl get pods -n istio-system
kubectl label namespace <ns> istio-injection=enabled
```

Galti dhoondo, secretaries sync hain, naksha kholo, head office dekho, injection on karo. `analyze` sabse pehle chalao!

## 💻 Practical / Terminal Touch

Section 10 ke baad:

```bash
kubectl wait --for=condition=Ready pod --all --timeout=300s
kubectl exec "$(kubectl get pod -l app=ratings -o jsonpath='{.items[0].metadata.name}')" -c ratings -- curl -sS productpage:9080/productpage | grep -o "<title>.*</title>"

kubectl apply -f samples/addons
kubectl rollout status deployment/kiali -n istio-system
istioctl dashboard kiali

# Safai
kubectl delete -f samples/bookinfo/platform/kube/bookinfo.yaml
kubectl delete -f samples/addons
istioctl uninstall --purge -y
kubectl delete namespace istio-system
kubectl label namespace default istio-injection-
```

⚠️ `--purge` poora Istio hata deta hai, sirf apne lab cluster par.

Expected result: `<title>Simple Bookstore App</title>`. Phir page ko kuch baar chalao aur Kiali mein services ka live naksha dekho. Laptop par 4 CPU aur 8 GB memory rakho.

## 🎯 Summary & Outro

Exam revision: service mesh. istiod plus Envoy. Gateway, VirtualService, DestinationRule, ServiceEntry. Automatic mTLS. Kiali.

Quick recap question: Pod `1/1` dikha raha hai, sidecar nahi aaya. Do wajah? Type in the chat!

> 🎤 **Cue:** Answer: namespace par label nahi, ya Pod label se pehle ka hai.

Aaj humne service mesh, architecture, canary, mTLS aur Kiali cover kar liya hai.

**Code apna kaam kare, network apna. Yahi achhi architecture hai.**

Agle do videos: Kubernetes security, poora qila. Subscribe, milte hain!
