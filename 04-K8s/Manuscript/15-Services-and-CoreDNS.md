# 🎬 Service Types aur Troubleshooting Masterclass — Manuscript

> **Source:** [15-Services-and-CoreDNS.md](../15-Services-and-CoreDNS.md)
> **Pehle dekho:** [14-Networking.md](14-Networking.md): kube-proxy, IP ranges aur DNS ki basics

## 🎬 Hook

Hey everyone! Welcome to my channel. Pod `Running` hai. Service bani hui hai. Par browser bolta hai: "This site can't be reached." 😭 Ye har Kubernetes engineer ke saath hua hai.

Aaj ke baad aap random cheezein try nahi karoge. Aapke paas char steps ka formula hoga jo zyadatar Service problems pakad lega.

## 💡 Core Concept (What)

Service ek **stable virtual IP** aur **DNS naam** hai, jo matching aur ready Pods par traffic baantta hai.

Aaj ki analogy: **mall ke andar ki dukaan**.

- **ClusterIP:** mall ke staff ka andar wala raasta.
- **NodePort:** mall ka side gate, number wala.
- **LoadBalancer:** main road par bada entrance, bahar signboard ke saath.

## 🤔 Why

- Pods aate jaate hain, IP badalte rehte hain.
- Ek app ke kai replicas hote hain.
- Client ko sirf ek address chahiye.

## 🧬 Variations / Types: Teeno Services

> 🖥️ **Screen:** [15-service-types.png](../images/15-service-types.png)

Ye picture dimaag mein chhaap lo. LoadBalancer ke andar NodePort, NodePort ke andar ClusterIP. Russian doll jaisa!

**1. ClusterIP.** Sirf cluster ke andar. Frontend se backend, app se database.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-service
spec:
  type: ClusterIP
  selector:
    app: backend
  ports:
    - port: 80
      targetPort: 8080
```

Service 80 par sunti hai, Pod 8080 par. `type` na likho toh bhi ClusterIP hi banega.

**2. NodePort.** Har node par same port khulta hai, 30000 se 32767 ke beech.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web-service
spec:
  type: NodePort
  selector:
    app: web
  ports:
    - port: 80          # Service ka port
      targetPort: 8080  # Pod ka port
      nodePort: 30080   # har node par khulega
```

```bash
curl http://<any-node-ip>:30080
```

Teen ports, teen darwaze. Bahar se `nodePort`, beech mein `port`, andar `targetPort`. Aur kisi bhi node ka IP chalega, chahe Pod us node par na ho. Firewall ya security group mein port khula hona chahiye. Dev, test aur on-premise ke liye theek hai.

**3. LoadBalancer.** Cloud aapko ek asli load balancer deta hai.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: public-web-service
spec:
  type: LoadBalancer
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 8080
```

> 🖥️ **Screen:** [15-loadbalancer-path.gif](../images/15-loadbalancer-path.gif)

User, load balancer, node ka port, aur phir Pod, jo kisi doosre node par bhi ho sakta hai. Kuch cloud setups load balancer se seedha Pod IP par bhi bhejte hain.

⚠️ Cloud par har LoadBalancer Service ka alag bill aata hai, test ke baad delete karo. Aur apne data center mein ye `<pending>` hi rahega, jab tak **MetalLB** jaisa tool na lagao.

🗣️ Database Pod ke liye kaunsa type use karoge? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: ClusterIP. Database ko internet par kabhi nahi!

## 🏗️ Architecture / Deep Dive

### 1. Endpoints: Duty list

> 🖥️ **Screen:** [15-endpoints-update.gif](../images/15-endpoints-update.gif)

Pod mara, naya aaya, naya IP. EndpointSlice update hui, kube-proxy ne rules badle, aur client ko kuch pata nahi chala. Service ka IP wahi ka wahi.

```bash
kubectl describe svc backend-service
```

Isme ye line dhoondo:

```text
Endpoints: 10.244.1.5:8080, 10.244.2.7:8080
```

⚠️ Ye line khaali hai, toh Service ke paas traffic bhejne ke liye koi hai hi nahi. Aadhi problems yahin milti hain!

### 2. DNS ek nazar mein

Naam ka format `<service>.<namespace>.svc.cluster.local`.

- Same namespace: `db-service`
- Doosra namespace: `db-service.other-namespace`
- Poora: `db-service.other-namespace.svc.cluster.local`

Chhota naam kaise chalta hai? Pod ke andar jhaanko:

```bash
kubectl exec -it <pod-name> -- cat /etc/resolv.conf
```

```text
nameserver 10.96.0.10
search default.svc.cluster.local svc.cluster.local cluster.local
options ndots:5
```

`nameserver` CoreDNS ki Service ka IP hai. `search` wali line jaadu hai: aap `db-service` likhte ho, system peeche se baaki address jod jodkar try karta hai. `ndots:5` matlab naam mein paanch se kam dots hain, toh pehle search list try karo.

> 🖥️ **Screen:** [14-coredns-lookup.gif](../images/14-coredns-lookup.gif)

CoreDNS API server ko watch karta rehta hai, toh naye records khud ban jaate hain. Normal Service ka naam **ClusterIP** deta hai, Pod ka IP nahi. Pod ka apna record bhi ho sakta hai, dash wale IP se: `<pod-ip-with-dashes>.<namespace>.pod.cluster.local`.

### 3. Real world: App ko database se jodo

Database ke liye app ko teen cheezein chahiye: host, username, password.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web-app
spec:
  containers:
  - name: web-app
    image: myapp:latest
    env:
    - name: DB_Host
      value: "mysql-service"
    - name: DB_User
      valueFrom:
        secretKeyRef:
          name: db-credentials
          key: username
    - name: DB_Password
      valueFrom:
        secretKeyRef:
          name: db-credentials
          key: password
```

`DB_Host` mein IP nahi, **Service ka naam**. Database ka Pod kahin bhi chala jaye, app chalti rahegi. Username aur password `db-credentials` naam ke **Secret** se aa rahe hain, YAML mein khule nahi likhe.

`DB_Host`, `DB_User`, `DB_Password`, ye naam app ka code decide karta hai. Spelling aur capital letters exact match hone chahiye.

```bash
kubectl describe pod web-app
```

`Environment:` section dekho. Secret ki value nahi dikhegi, sirf ye dikhega ki kis Secret se aa rahi hai.

### 4. ⭐ Troubleshooting ka 4-step formula

> 🎤 **Cue:** Ye section slow aur clear bolo. Log ise screenshot karenge.

Pehle do second ka check: Pod `1/1 Running` hai? Aur Service ke Endpoints bhare hain?

**Step 1: Seedha try karo**

```bash
curl http://<node-ip>:<node-port>/
```

NodePort ke saath hamesha **node ka IP** use hota hai, Service ka IP nahi.

**Step 2: Endpoints dekho**

```bash
kubectl describe svc <svc-name> -n <namespace-name> | grep Endpoints
```

Khaali? Mubarak ho, problem mil gayi. Step 3 par jao.

**Step 3: Selector aur labels milao**

```bash
kubectl get svc <svc-name> -o yaml | grep -A3 selector
kubectl get pods --show-labels
```

Service bol rahi hai `app: web`, Pod par hai `app: webapp`. Ek shabd ka fark, poori app down!

Labels match hain, phir bhi khaali? Toh Pod ready nahi hoga. Readiness probe dekho.

**Step 4: Pod aur logs**

```bash
kubectl get pods -n <namespace-name>
kubectl logs <pod-name> -n <namespace-name>
```

Endpoints bhare hain par connection refused? Toh `targetPort` check karo. App 8080 par sun rahi hai aur aapne 80 likha hai, ye bohot common galti hai.

Poora flow ek line mein:

```text
curl fail → Endpoints khaali? → selector vs labels → Pod 1/1? → logs → targetPort
```

## 💻 Practical / Terminal Touch

Jaan bujhkar todte hain!

```bash
# 1. Sahi setup
kubectl create deployment web --image=nginx
kubectl expose deployment web --port=80
kubectl describe svc web | grep Endpoints

# 2. Selector bigaado
kubectl patch svc web -p '{"spec":{"selector":{"app":"galat"}}}'
kubectl describe svc web | grep Endpoints

# 3. Theek karo
kubectl patch svc web -p '{"spec":{"selector":{"app":"web"}}}'
kubectl describe svc web | grep Endpoints

# 4. Safai
kubectl delete svc,deployment web
```

Expected result: step 1 mein IP, step 2 mein khaali, step 3 mein IP wapas.

## 🎯 Summary & Outro

Quick recap question: Service hai, Pod Running hai, par Endpoints khaali. Sabse pehle kya check karoge? Type in the chat!

> 🎤 **Cue:** Answer: selector aur Pod labels match karte hain ya nahi.

Aaj humne teeno Service types, Endpoints, DNS search path, database connection aur troubleshooting cover kar liya hai.

**Problem ka solution guess karne se nahi, sahi order mein check karne se milta hai.**

Agle video mein ConfigMaps aur Secrets: config ko code se alag kaise rakhein. Like, subscribe, milte hain!
