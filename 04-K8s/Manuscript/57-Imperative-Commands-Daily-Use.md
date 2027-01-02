# 🎬 Roz ke kubectl Commands — Manuscript

> **Source:** [57-Imperative-Commands-Daily-Use.md](../57-Imperative-Commands-Daily-Use.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Subah office pahunche, chai aayi, aur manager ka message: "Cluster theek hai na?"

Aapke paas do minute hain. Aaj wahi commands jo Kubernetes engineer sach mein **roz** chalata hai. Chai thandi hone se pehle poora health check!

## 💡 Core Concept (What)

Doctor ka **morning round**. Pehle poora ward, phir jo mareez bimaar lage, uske paas. Hum bhi: cluster, phir node, phir Pod, phir container.

## 🤔 Why

- Problem user se pehle aapko dikhe.
- Raat ko incident mein haath khud chalein.
- Ye sab commands sirf **padhte** hain, kuch todte nahi. Befikr practice karo!

## 🧬 Variations: Teen flag jo sab badal dete hain

- `-A` ya `--all-namespaces`: poora cluster.
- `-n`: ek namespace.
- `-o wide`: IP aur node bhi.

## 🏗️ Architecture / Deep Dive

### 1. Ward ka chakkar

```bash
kubectl cluster-info
kubectl get nodes -o wide
kubectl get ns
kubectl get services --all-namespaces
kubectl get deployments --all-namespaces
kubectl get cs
```

- API server zinda, aur kahan hai.
- Nodes `Ready`, unka version, IP, OS.
- Namespaces, Services, Deployments. `READY` mein `2/3` dikhe toh wahin ruk jao.
- `get cs`: scheduler, controller-manager, etcd ki haalat.

> 🎤 **Cue:** `get cs` 1.19 se deprecated hai aur galat "Unhealthy" bhi dikha sakta hai. Behtar:

```bash
kubectl get --raw='/readyz?verbose'
kubectl get pods -n kube-system
```

### 2. Pods ki haazri

```bash
kubectl get pods -A -o wide
kubectl get pods -n <namespace> -o wide
kubectl get pods --field-selector=status.phase=Running --all-namespaces
kubectl get pods --field-selector='status.phase!=Running' --all-namespaces
```

Aakhri wali: jo Running nahi hain. Quotes isliye ki `!` kuch shells ko pareshaan karta hai.

⚠️ Do dhokhe! Poore ho chuke Jobs, `Succeeded`, bhi yahan aate hain, jo bimaar nahi. Aur `CrashLoopBackOff` wala aksar **nahi** aata, kyunki uska phase `Running` hi hota hai! Isliye ye bhi:

```bash
kubectl get pods -A | grep -vE 'Running|Completed'
```

🗣️ Pod `Running` hai, `READY 0/1`. Traffic milega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: Service se nahi, wo ready nahi hai.

### 3. Kaun kitna kha raha hai

```bash
kubectl top pods -A
kubectl top pod <pod_name> -n <namespace> --containers
```

Pehla sabka CPU aur memory. Doosra ek Pod ke andar har container ka. Sidecar chor nikalta hai aksar! metrics-server zaroori.

### 4. Ek mareez ki poori jaanch

```bash
kubectl describe pod <pod_name> -n <namespace>
kubectl logs <pod-name> -n <namespace>
kubectl get pod --template '{{.status.initContainerStatuses}}' --namespace=<namespace> <pod-name>
```

`describe` mein Events, `logs` mein app ki awaaz. Teesri: Pod `Init:0/1` par atka hai toh init container ki haalat.

### 5. Kaunsi image, kaunsa container

```bash
kubectl get pods -o='custom-columns=PODS:.metadata.name,Images:.spec.containers[*].image' -A
kubectl get pods -o='custom-columns=PODS:.metadata.name,CONTAINERS:.spec.containers[*].name' -A
```

"Kahin purani nginx toh nahi chal rahi?" Security team ka sawaal, ek command mein jawab. `custom-columns` matlab apni table khud banao: heading, colon, field ka raasta.

### 6. Khaas Pods

```bash
kubectl get pods -n kube-system|grep calico
kubectl get pod -n <namespace_of_portworx>
```

Network wale aur storage wale. Operator se laga Calico `calico-system` mein hota hai. Portworx nahi use karte? Apne storage ka namespace daalo.

### 7. ⭐ Service ke peeche kaun hai?

> 🖥️ **Screen:** [09-labels-selectors.png](../images/09-labels-selectors.png)

"Service hai, par app nahi khulti." Do step:

```bash
kubectl get svc <service-name> -n <namespace> -o yaml | grep -i selector
kubectl get pods -n <namespace> -l app=my-app
kubectl get endpoints
```

- Selector dekho. Value agli line mein hoti hai, toh `grep -A3 selector` better.
- Usi label ke Pods dhoondo.
- Endpoints khaali? Toh label match nahi, ya Pod ready nahi. **Yahi 90 percent case hai!**

Naye versions mein `kubectl get endpointslices`, kyunki Endpoints API 1.33 se deprecated hai.

## 💻 Practical / Terminal Touch

Do minute ka morning round:

```bash
kubectl get nodes
kubectl get pods -A | grep -vE 'Running|Completed'
kubectl get deployments -A
kubectl get events -A --sort-by=.lastTimestamp | tail -10
kubectl top nodes
```

Expected result: nodes `Ready`, doosri command mein sirf heading, Deployments poore, events mein koi ganda `Warning` nahi. Manager ko reply: "Sab green!" ☕

## 🎯 Summary & Outro

Quick recap question: Service hai par endpoints khaali. Pehla shak? Type in the chat!

> 🎤 **Cue:** Answer: selector aur Pod ke labels match nahi, ya Pods ready nahi.

Aaj humne nodes se container tak, roz ke saare commands cover kar liya hai.

**Achha doctor dawai se nahi, sahi sawaalon se pehchaana jaata hai.**

Agla aur is series ka aakhri video: CKA cheat sheet. Aana zaroor!
