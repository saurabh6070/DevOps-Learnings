# 🎬 Ingress: Ek Darwaza, Saari Services — Manuscript

> **Source:** [40-Ingress-Controllers-and-Resources.md](../40-Ingress-Controllers-and-Resources.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Amazon par `/books` kholo, books. `/electronics` kholo, mobiles. URL ka ek hi ghar, amazon dot in, par andar alag alag teams ki alag alag apps.

Toh kya har page ke liye alag load balancer? Itna bill aayega ki company band! Kubernetes mein ye kaam karta hai **Ingress**.

## 💡 Core Concept (What)

Ingress **Layer 7** ka smart router hai. HTTP samajhta hai, yaani URL ka path aur domain ka naam padh sakta hai.

Aaj ki analogy: **hospital ka reception**.

- Ek hi main gate.
- "Haddi ka doctor?" Room 5. "Aankh ka?" Room 9.
- Bina reception ke, har doctor ka alag gate, alag guard, alag board.

Do cheezein kabhi mix mat karna:

- **Ingress Controller:** reception par baitha insaan. Asli software, jaise NGINX.
- **Ingress Resource:** uske saamne rakhi list. Rules ki YAML.

List hai par insaan nahi? Kuch nahi hoga. Yahi beginners ki sabse badi galti hai!

## 🤔 Why

> 🖥️ **Screen:** [40-with-and-without-ingress.png](../images/40-with-and-without-ingress.png)

- **Bina Ingress:** har service ka load balancer, har jagah SSL. Mehnga aur uljha hua.
- **Ingress ke saath:** ek entry, SSL ek jagah, naya page matlab bas ek line.

⚠️ Ingress khud ko bahar nahi laata! Controller ke aage NodePort ya cloud load balancer phir bhi chahiye.

## 🧬 Variations: Controllers

NGINX, HAProxy, Traefik, Contour, Istio, aur cloud wale jaise AWS Load Balancer Controller. Cluster mein **default koi nahi** hota.

> 🎤 **Cue:** Bohot important: Kubernetes community ka `ingress-nginx` project retire ho chuka hai, March 2026 ke baad uske updates band karne ka elaan hua tha. Naye project ke liye doosra maintained controller ya Gateway API dekho, aur current status docs mein check karo. F5 ka NGINX Ingress Controller alag project hai.

## 🏗️ Architecture / Deep Dive

### 1. Request ka safar

> 🖥️ **Screen:** [40-ingress-routing.gif](../images/40-ingress-routing.gif)

`my-online-store.com/wear` khola. Load balancer, phir controller. Controller ne path padha, `/wear`, aur wear Service ko bheja. `/watch` hota toh watch Service.

### 2. Controller deploy karna

Note mein pura NGINX controller haath se banaya hai:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-ingress-controller
spec:
  replicas: 1
  selector:
    matchLabels:
      name: nginx-ingress
  template:
    metadata:
      labels:
        name: nginx-ingress
    spec:
      containers:
        - name: nginx-ingress-controller
          image: quay.io/kubernetes-ingress-controller/nginx-ingress-controller:0.21.0
          args:
            - /nginx-ingress-controller
            - --configmap=$(POD_NAMESPACE)/nginx-configuration
          env:
            - name: POD_NAME
              valueFrom:
                fieldRef:
                  fieldPath: metadata.name
            - name: POD_NAMESPACE
              valueFrom:
                fieldRef:
                  fieldPath: metadata.namespace
          ports:
            - name: http
              containerPort: 80
            - name: https
              containerPort: 443
```

`args` mein ConfigMap ka naam. `env` mein Pod apna naam aur namespace khud jaanta hai, ise Downward API kehte hain. Ports 80 aur 443.

⚠️ Note mein `apiVersion: extensions/v1beta1` hai, jo hat chuka hai. Aur `0.21.0` image bohot purani hai. Ise structure samajhne ke liye dekho, lagane ke liye nahi. Asli install Helm chart se.

Bahar laane ke liye Service:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  type: NodePort
  ports:
    - port: 80
      targetPort: 80
      protocol: TCP
      name: http
    - port: 443
      targetPort: 443
      protocol: TCP
      name: https
  selector:
    name: nginx-ingress
```

Aur teen saathi:

- **ConfigMap:** error log, keep-alive, SSL ki settings. Badlo bina image chhede.
- **ServiceAccount, Role, RoleBinding:** controller ko Ingress aur Services padhne ki permission.
- **Service:** bahar ka darwaza.

### 3. Path-based routing

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ingress-wear-watch
spec:
  rules:
    - http:
        paths:
          - path: /wear
            pathType: Prefix
            backend:
              service:
                name: wear-service
                port:
                  number: 80
          - path: /watch
            pathType: Prefix
            backend:
              service:
                name: watch-service
                port:
                  number: 80
```

`pathType` zaroori hai:

- `Prefix`: `/wear` se shuru hone wala sab.
- `Exact`: bilkul wahi.
- `ImplementationSpecific`: controller ki marzi.

Asli project mein `spec.ingressClassName` bhi likho, taaki pata ho kaunsa controller sambhaalega.

### 4. Purana vs naya

> 🖥️ **Screen:** dono syntax side by side

Purane tutorials mein `extensions/v1beta1` dikhega. Teen fark:

- `serviceName: wear-service` ab `service.name`.
- `servicePort: 80` ab `service.port.number`.
- `pathType` ab compulsory.

Purana YAML ab chalega hi nahi. Error aaye, "no matches for kind Ingress in version extensions/v1beta1", toh samajh jao.

### 5. Sirf ek backend

Koi rule nahi, sab ek jagah bhejo:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ingress-wear
spec:
  defaultBackend:
    service:
      name: wear-service
      port:
        number: 80
```

Purane format mein ye `spec.backend` tha.

### 6. Domain-based routing

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ingress-wear-watch
spec:
  rules:
    - host: wear.my-online-store.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: wear-service
                port:
                  number: 80
    - host: watch.my-online-store.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: watch-service
                port:
                  number: 80
```

Path ke rules ek host ke andar. Host ke rules alag alag list items. Dono milakar bhi chalte hain. Aur domain ka DNS load balancer par point hona chahiye.

🗣️ `swiggy.com/food` aur `swiggy.com/instamart`, ye path-based hai ya host-based? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: path-based.

### 7. Command se fatafat

```bash
kubectl create ingress <ingress-name> --rule="host/path=service:port"
kubectl create ingress ingress-test --rule="wear.my-online-store.com/wear*=wear-service:80"
kubectl create ingress -h
```

End mein `*` matlab `Prefix`. Bina `*`, `Exact`. Chhota star, bada fark!

### 8. Dekho aur badlo

```bash
kubectl get ingress -A
kubectl describe ingress ingress-wear-watch -n app-space
kubectl edit ingress ingress-wear-watch -n app-space
```

`HOSTS` mein `*` matlab koi bhi domain naam chalega. Koi rule match nahi hua toh default backend, nahi toh 404. Aur edit save karte hi naya raasta live, delete karne ki zaroorat nahi.

### 9. Lab: Payment app ke liye Ingress

Pehle dekho kya maujood hai:

```bash
kubectl get deploy -n critical-space
kubectl get svc -n critical-space
```

Deployment `webapp-pay`, Service `pay-service`, port `8282`, ClusterIP. Ab rule:

```bash
kubectl create ingress ingress-pay -n critical-space --rule="/pay=pay-service:8282"
kubectl edit ingress ingress-pay -n critical-space
```

Edit mein `metadata` ke neeche:

```yaml
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
```

Kyun? User ne `/pay` maanga. App ke paas `/pay` hai hi nahi, sirf `/` hai. Rewrite ke bina 404! Reception parchi par naya room number likh deta hai. Ye annotation sirf ingress-nginx ka hai, doosre controller ka apna tareeka.

### 10. Poora setup zero se

```bash
kubectl create namespace ingress-space
kubectl create configmap nginx-configuration -n ingress-space
kubectl create serviceaccount ingress-serviceaccount -n ingress-space

kubectl get roles -n ingress-space
kubectl get rolebindings -n ingress-space
kubectl get deploy -n ingress-space

kubectl expose deploy ingress-controller -n ingress-space \
  --name=ingress --port=80 --target-port=80 --type=NodePort

kubectl get svc -n ingress-space
kubectl edit svc ingress -n ingress-space

kubectl get svc -n app-space
kubectl create ingress -n app-space ingress-wear-watch \
  --rule="/wear=wear-service:8080" \
  --rule="/watch=video-service:8080"
kubectl edit ingress ingress-wear-watch -n app-space
```

Kahani: ghar banao, yaani namespace. Settings, ConfigMap. Pehchaan, ServiceAccount. Permissions check. Controller hai? Bahar lao, NodePort se. Port `32741` mila, chaaho toh edit karke `30080`. Phir app ke namespace mein rules, aur aakhir mein annotations:

```yaml
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
    nginx.ingress.kubernetes.io/ssl-redirect: "false"
```

`ssl-redirect: "false"` matlab HTTP ko zabardasti HTTPS mat karo. ⚠️ Sirf lab mein.

Ek baat pakki: Ingress **app wale namespace** mein, kyunki wo usi namespace ki Service dekh sakta hai. Controller kahin bhi ho.

### 11. Aage ka raasta: Gateway API

Ingress API ab naye features nahi le rahi. Kubernetes ka naya standard **Gateway API** hai: `Gateway` aur `HTTPRoute`. Ingress seekhna zaroori hai, kyunki har jagah laga hua hai. Par naye project mein Gateway API zaroor dekho.

## 💻 Practical / Terminal Touch

```bash
minikube start -p store
minikube addons enable ingress -p store
kubectl wait -n ingress-nginx --for=condition=Ready pod -l app.kubernetes.io/component=controller --timeout=180s

kubectl create deployment wear --image=registry.k8s.io/e2e-test-images/agnhost:2.39 -- /agnhost netexec --http-port=8080
kubectl create deployment watch --image=registry.k8s.io/e2e-test-images/agnhost:2.39 -- /agnhost netexec --http-port=8080
kubectl expose deployment wear --port=80 --target-port=8080
kubectl expose deployment watch --port=80 --target-port=8080

kubectl create ingress store --class=nginx \
  --rule="wear.store.test/*=wear:80" \
  --rule="watch.store.test/*=watch:80"
kubectl get ingress store

minikube ssh -p store -- "curl -s -H 'Host: wear.store.test' http://localhost/hostname; echo; curl -s -H 'Host: watch.store.test' http://localhost/hostname; echo; curl -s http://localhost/hostname"

minikube delete -p store
```

Expected result: pehla jawab `wear-...` Pod ka naam, doosra `watch-...`, aur bina host wale ko `404`. Ek darwaza, do dukaan!

## 🎯 Summary & Outro

Quick recap question: Ingress resource banaya, `ADDRESS` khaali hai, kuch nahi chal raha. Pehla shak? Type in the chat!

> 🎤 **Cue:** Answer: Ingress Controller install hi nahi hai, ya ingressClassName galat.

Aaj humne controller, resource, path aur host routing, annotations aur Gateway API ka raasta cover kar liya hai.

**Sau darwaze banana aasaan hai. Ek samajhdaar darwaza banana engineering hai.**

Agle video mein: cloud nahi hai, phir LoadBalancer kaise? MetalLB! Subscribe, milte hain!
