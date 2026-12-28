# 🎬 Network Policy: Pods ka Security Guard — Manuscript

> **Source:** [39-Network-Policy.md](../39-Network-Policy.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Aapki society mein guard hai. "Kis flat mein jaana hai? Naam? Register mein sign karo." Ab socho society mein guard hi na ho, koi bhi kisi bhi ghar mein ghus jaye!

Shocking baat: aapka Kubernetes cluster by default aisa hi hai. Frontend, backend, database, kisi ka bhi Pod kisi se bhi baat kar sakta hai. Aaj guard bithate hain: **NetworkPolicy**.

## 💡 Core Concept (What)

NetworkPolicy Pod level ka firewall hai.

- **Ingress:** andar kaun aa sakta hai.
- **Egress:** bahar kahan ja sakte ho.

Aur sabse important rule, guard ke bina aur guard ke saath:

- Koi policy nahi: sab allowed.
- Ek bhi policy lagi: us direction mein **sirf wahi allowed jo list mein hai**. Baaki sab band.

"Deny" naam ka rule hota hi nahi. Guard ke paas sirf mehmaano ki list hai.

## 🤔 Why

- Ek Pod hack hua, toh hacker database tak na pahunche.
- Payment system ko baaki apps se alag rakhna.
- Compliance audit mein yahi poocha jaata hai.

## 🧬 Variations: Kis kis ko pehchaan sakte hain?

- `podSelector`: isi namespace ke Pods, label se.
- `namespaceSelector`: poore namespace, label se.
- `ipBlock`: IP range, `except` ke saath kuch hisse hata sakte ho.

## 🏗️ Architecture / Deep Dive

### 1. Pehle guard sach mein hai kya?

NetworkPolicy sirf ek kaagaz hai. Lagu **CNI plugin** karta hai.

- **Haan:** Calico, Cilium, aur purana Weave Net.
- **Nahi:** akela Flannel.

⚠️ Khatarnak baat: Flannel par policy lagaoge, "created" aayega, koi error nahi. Aur asar? Zero! Board laga hai "Guard on duty", par kursi khaali hai.

### 2. Chaar hisse

- `podSelector`: **kiski** suraksha. `{}` matlab namespace ke saare Pods.
- `policyTypes`: Ingress, Egress, ya dono.
- `ingress`: andar aane ki list.
- `egress`: bahar jaane ki list.

### 3. Ingress example

> 🖥️ **Screen:** [39-policy-check.gif](../images/39-policy-check.gif)

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-http-https-ingress
  namespace: default
spec:
  podSelector: {}
  ingress:
  - from:
    - podSelector:
        matchLabels:
          role: frontend
    ports:
    - protocol: TCP
      port: 80
    - protocol: TCP
      port: 443
  policyTypes:
  - Ingress
```

Hindi mein padho: "`default` namespace ke **saare** Pods tak, sirf `role: frontend` wale Pods aa sakte hain, aur sirf port 80 ya 443 par."

Frontend agar port 22 par aaya? Band. Koi doosra Pod port 80 par? Band. Aur bahar jaane par koi rok nahi, kyunki Egress nahi likha.

Band hone par kya dikhta hai? "Permission denied" nahi. Bas **timeout**. Guard bolta kuch nahi, bas darwaza nahi kholta. Isliye debug mein log confuse hote hain!

Port yahan **Pod** ka hota hai, Service ka nahi.

### 4. Egress example

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-egress-to-ip-range
  namespace: default
spec:
  podSelector: {}
  egress:
  - to:
    - ipBlock:
        cidr: 192.168.1.0/24
  policyTypes:
  - Egress
```

Saare Pods sirf `192.168.1.0/24` par ja sakte hain. Google? Nahi. DNS? Wo bhi nahi! Isko yaad rakhna, abhi kaam aayega.

### 5. ⭐ Ek dash ka khel: AND vs OR

Interview aur CKA ka sabse bada trap.

> 🖥️ **Screen:** dono YAML side by side, dash ko laal gole mein

```yaml
# OR: do alag items
  - from:
    - namespaceSelector:
        matchLabels:
          env: production
    - podSelector:
        matchLabels:
          role: frontend
```

```yaml
# AND: ek hi item
  - from:
    - namespaceSelector:
        matchLabels:
          env: production
      podSelector:
        matchLabels:
          role: frontend
```

Pehla: production namespace ka **koi bhi** Pod, **ya** apne namespace ka frontend. Doosra: production namespace ka **sirf frontend** Pod. Ek `-` ka fark, aur security poori khul gayi!

🗣️ Aapko sirf production ke frontend Pods allow karne hain. Pehla ya doosra? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: doosra, AND wala.

### 6. Deny-all: Pehle sab band

**Andar aana band:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: default
spec:
  podSelector: {}
  policyTypes:
  - Ingress
```

`ingress` ki list hai hi nahi, toh koi mehmaan allowed nahi. `default-deny-egress` mein bas `Egress` likho. Aur dono band:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: default
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
```

Best practice: pehle deny-all, phir ek ek zaroori raasta kholo. Kai policies hon toh unka **jod** lagta hai; koi ek bhi allow kare, toh allowed.

⚠️ Chalte production par seedha deny-all mat maarna. Pehle allow rules taiyaar karo, test namespace mein dekho.

### 7. 🪤 DNS ka jaal

> 🖥️ **Screen:** [39-dns-egress-gotcha.gif](../images/39-dns-egress-gotcha.gif)

Deny-all egress lagaya, phir database ka port 5432 khola. App phir bhi fail: "could not resolve host". Kyun?

App ko pehle `db-service` ka IP chahiye. Uske liye CoreDNS se poochna padta hai. Wo bhi **bahar jaana** hai, aur band hai! Fix:

```yaml
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
    ports:
    - protocol: UDP
      port: 53
    - protocol: TCP
      port: 53
```

UDP **aur** TCP, dono. Aur `kubernetes.io/metadata.name` label har namespace par khud lagta hai.

Yaad rakho: dono taraf band ho, toh bhejne wale ka egress **aur** lene wale ka ingress, dono kholne padte hain. Jawab ke liye alag rule nahi chahiye.

### 8. Commands

```bash
kubectl apply -f allow-http-https-ingress.yaml
kubectl get networkpolicy -n default
kubectl describe networkpolicy allow-http-https-ingress -n default
```

`netpol` short form hai. `describe` sirf rules dikhata hai, ye nahi ki wo sach mein lagu hain. Test hamesha asli connection se karo: ek allowed Pod se, ek not-allowed se.

## 💻 Practical / Terminal Touch

Policy samajhne wala CNI chahiye:

```bash
minikube start -p guard --cni calico
kubectl create deployment web --image=nginx
kubectl expose deployment web --port=80

# Guard se pehle
kubectl run ajnabi --image=busybox:1.36 --rm -it --restart=Never -- wget -qO- -T 3 http://web

# Guard lagao
kubectl apply -f allow-http-https-ingress.yaml

# Ajnabi phir aaya
kubectl run ajnabi --image=busybox:1.36 --rm -it --restart=Never -- wget -qO- -T 3 http://web

# Frontend aaya
kubectl run front --image=busybox:1.36 --labels=role=frontend --rm -it --restart=Never -- wget -qO- -T 3 http://web

minikube delete -p guard
```

Expected result: pehle page khula. Policy ke baad ajnabi ko `download timed out`. Frontend ko page mil gaya. Guard kaam par hai!

## 🎯 Summary & Outro

Quick recap question: deny-all egress ke baad sabse pehle kaunsa port kholna chahiye? Type in the chat!

> 🎤 **Cue:** Answer: 53, UDP aur TCP, DNS ke liye.

Aaj humne ingress, egress, AND-OR ka khel, deny-all aur DNS ka jaal cover kar liya hai.

**Security ka matlab sabko rokna nahi. Matlab hai ye pata hona ki kisko aane diya.**

Agle video mein bahar ki duniya ko andar laane ka sahi darwaza: Ingress. Milte hain!
