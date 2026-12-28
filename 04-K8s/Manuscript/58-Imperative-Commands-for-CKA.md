# 🎬 CKA Cheat Sheet: YAML Mat Likho, Banwao — Manuscript

> **Source:** [58-Imperative-Commands-for-CKA.md](../58-Imperative-Commands-for-CKA.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. CKA exam. Do ghante. Lagbhag 15 se 20 sawaal. Aap ek Deployment ka YAML haath se likh rahe ho, ek space galat, error, dobara... 8 minute gaye. Padosi ne wahi 20 second mein kar diya. 😱

Fark gyaan ka nahi, **tareeke** ka hai. Aaj wahi tareeka!

## 💡 Core Concept (What)

Kubernetes ko bolo: "Tum YAML likho, main sirf edit karunga." Jaise Instagram reel ka **template**: poora scratch se nahi banate, template lo, photo badlo.

> 🖥️ **Screen:** [58-dry-run-workflow.gif](../images/58-dry-run-workflow.gif)

Mantra: `--dry-run=client -o yaml > file.yaml`

- `--dry-run=client`: banao mat, bas socho.
- `-o yaml`: YAML dikhao.
- `> file.yaml`: save karo.

Generate, edit, apply, **verify**.

## 🤔 Why

- Naam, labels, selectors khud sahi.
- Indentation ki galti nahi.
- Exam mein waqt hi number hai.

## 🧬 Variations: Imperative vs Declarative

- **Imperative:** seedha command. Exam aur debugging.
- **Declarative:** YAML aur `apply`. Naukri aur Git.

Production mein haath se `create` mat karna, team ko pata nahi chalega.

## 🏗️ Architecture / Deep Dive

### 0. Exam ka pehla minute

```bash
alias k=kubectl
export do="--dry-run=client -o yaml"
```

`k` alias exam mein aksar pehle se hota hai. Har sawaal par pehle dekho: sahi cluster, sahi namespace!

### 1. Pods

```bash
kubectl run mypod --image=nginx
kubectl run mypod --image=nginx --dry-run=client -o yaml > pod.yaml
```

### 2. Deployments

```bash
kubectl create --help
kubectl create deployment --help
kubectl create deployment mydep --replicas=3 --image=busybox --dry-run=client
kubectl create deployment mydep --image=nginx
kubectl scale deployment mydep --replicas=3
kubectl create deployment mydep --image=nginx --dry-run=client -o yaml > dep.yaml
```

`--help` exam mein allowed hai, aur usme examples hote hain! Teesri command mein `-o yaml` nahi hai, toh sirf "created (dry run)" dikhega.

> 🎤 **Cue:** Note mein `deployment` ki spelling galat hai, ye command error degi:

```text
kubectl create deployemt mydep --replicas=3 --image=busybox --dry-run=client
```

### 3. Services

```bash
kubectl expose deployment mydep --port=80 --target-port=80
kubectl expose deployment mydep --port=80 --target-port=80 --type=NodePort
kubectl create service nodeport mysvc --tcp=8080:8080 --node-port=30080
```

`expose` Deployment ka selector khud utha leta hai. `create service` sirf `app=mysvc` lagata hai, chahe aisa Pod ho ya nahi. Toh rule: **expose pehli pasand**. Par `expose` mein nodePort number nahi de sakte; YAML banao aur edit karo.

Pehli do ek ke baad ek mat chalana, naam same hai.

🗣️ `--port` aur `--target-port`, kaunsa container ka hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: target-port.

### 4. ConfigMaps aur Secrets

```bash
kubectl create configmap myconfig --from-literal=key=value
kubectl create configmap myconfig --from-file=config.txt
kubectl create secret generic mysecret --from-literal=DB_PASS=passwd
kubectl create secret generic mysecret --from-literal=DB_PASS=passwd --dry-run=client -o yaml > secret.yaml
```

Secret ka Base64 kubectl khud karta hai. Haath se encode karne ki galti khatam!

### 5. Namespaces

```bash
kubectl create namespace dev
kubectl run mypod --image=nginx -n dev
kubectl config set-context --current --namespace=dev
```

Teesri bonus: ab har baar `-n dev` nahi likhna. Agle sawaal mein wapas badalna mat bhoolna!

### 6. Scheduling

```yaml
spec:
  nodeName: node01
```

```bash
kubectl taint nodes node01 key=value:NoSchedule
kubectl taint nodes node01 key=value:NoSchedule-
```

Aakhir ka chhota sa `-` matlab hatao.

### 7. Resources

```yaml
spec:
  containers:
  - name: nginx
    image: nginx
    resources:
      requests:
        cpu: "100m"
        memory: "128Mi"
      limits:
        cpu: "200m"
        memory: "256Mi"
```

`requests` aur `limits`, `resources` ke **andar**. Note mein indentation bigdi hui hai, isse dekh kar likho. Maujooda Deployment par command se bhi:

```bash
kubectl set resources deployment mydep --requests=cpu=100m,memory=128Mi --limits=cpu=200m,memory=256Mi
```

### 8. DaemonSet ka jugaad

`kubectl create daemonset` hota hi nahi! Toh:

```bash
kubectl create deployment myds --image=nginx --dry-run=client -o yaml > ds.yaml
```

File mein: `kind: DaemonSet`, aur **teen lines hatao**: `replicas`, `strategy`, `status`. Note sirf kind badalne ko kehta hai, par `replicas` aur `strategy` rahe toh error aayega.

### 9. Jobs aur CronJobs

```bash
kubectl create job myjob --image=busybox -- sleep 10
kubectl create cronjob mycj --image=busybox --schedule="*/1 * * * *" -- sleep 10
```

`--` ke baad container ki command. Schedule: har minute. CronJob ko turant test karo:

```bash
kubectl create job test --from=cronjob/mycj
```

### 10. Rollouts

```bash
kubectl set image deployment/mydep nginx=nginx:1.19
kubectl rollout status deployment/mydep
kubectl rollout undo deployment/mydep
```

`nginx=nginx:1.19`: pehla **container ka naam**, doosra image. Version udaharan hai, purana hai.

### 11. Node maintenance

```bash
kubectl cordon node01
kubectl drain node01 --ignore-daemonsets --force
kubectl uncordon node01
```

⚠️ `--force` akele Pods hamesha ke liye uda deta hai. Exam mein bhi pehle bina `--force`.

### 12. Debugging

```bash
kubectl describe pod mypod
kubectl logs mypod
kubectl exec -it mypod -- /bin/sh
kubectl get events -o wide
```

Events ko time se: `--sort-by=.lastTimestamp`. Aur field ka naam bhoole? `kubectl explain pod.spec.containers.livenessProbe`. Browser kholne se tez!

## 💻 Practical / Terminal Touch

Stopwatch nikaalo! ⏱️ Target: 3 minute.

**Problem:** `exam` namespace mein `web` Deployment, nginx, 3 replicas, CPU request 100m, port 80 par Service. Phir image badlo aur wapas aao. Video pause karo, khud karo!

```bash
kubectl create namespace exam
kubectl create deployment web --image=nginx:1.27 --replicas=3 -n exam
kubectl set resources deployment web --requests=cpu=100m -n exam
kubectl expose deployment web --port=80 -n exam
kubectl set image deployment/web nginx=nginx:1.28 -n exam
kubectl rollout status deployment/web -n exam
kubectl rollout undo deployment/web -n exam

# Verify, exam mein ye kabhi mat chhodna
kubectl get deploy,svc,endpointslices -n exam
kubectl get deploy web -n exam -o jsonpath='{.spec.template.spec.containers[0].image}'; echo

kubectl delete namespace exam
```

Expected result: `3/3`, teen IP, aur image wapas `nginx:1.27`. YAML ki ek line nahi likhi! Apna time comment mein daalo.

## 🎯 Summary & Outro

Quick recap question: wo jaadui flag kaunse hain jo YAML banwate hain? Type in the chat!

> 🎤 **Cue:** Answer: `--dry-run=client -o yaml`.

Aaj humne Pods se debugging tak, CKA ke saare imperative commands cover kar liya hai.

Aur iske saath poori Kubernetes series bhi! Pehle video mein aapko Pod ka matlab nahi pata tha. Aaj aap cluster banate ho, todte ho, theek karte ho, aur secure karte ho.

**Kubernetes padhne se nahi aata. Todne aur jodne se aata hai. Ab jao, kuch todo!**

Series pasand aayi toh subscribe karo, us dost ko bhejo jo DevOps seekh raha hai, aur batao agli series kis par ho. Milte hain!
