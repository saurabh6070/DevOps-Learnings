# 🎬 Deployment, ReplicaSet, DaemonSet aur Static Pods — Manuscript

> **Source:** [12-Deployment, ReplicaSet, DaemonSets, Static-Pods.md](<../12-Deployment, ReplicaSet, DaemonSets, Static-Pods.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Instagram roz update hota hai. Kabhi aapne dekha, "App band hai, kal aana, update chal raha hai"? Nahi na!

Crore log scroll kar rahe hain, aur peeche purana version hatkar naya version aa raha hai. Bina ruke. Ye jaadu **Deployment** karta hai. Aur aaj hum uske saare bhai-behen se bhi milenge.

## 💡 Core Concept (What)

Akela Pod ek freelancer hai. Chala gaya toh gaya. Workload controllers ek **company ka HR department** hain, jo staff poora rakhte hain:

- **ReplicaSet:** HR executive. "Teen log chahiye the, do hain, ek aur hire karo."
- **Deployment:** HR manager. ReplicaSet ko sambhaalta hai, aur purane staff ko naye se badalta hai.
- **DaemonSet:** security agency. Har building mein ek guard, zyada nahi, kam nahi.
- **Static Pod:** ghar ka purana kaka. HR se koi lena dena nahi, ghar ke malik ne seedha rakha hai.

## 🤔 Why

- Pod mare toh khud wapas aaye.
- Update bina downtime ho.
- Galat version gaya toh ek command mein rollback.
- Har node par ek agent chahiye, bina haath se lagaye.

## 🏗️ Architecture / Deep Dive

### 1. API group ka chhota sa point

Har object ek API group mein hota hai. `Deployment`, `ReplicaSet` aur `DaemonSet` `apps/v1` mein hain. Note mein `Service` ko bhi `apps/v1` mein likha hai, par Service **`v1`** mein hai. YAML mein galat likha toh error aayega.

Aur `metadata` matlab data ke baare mein data. Naam aur labels yahin rehte hain.

### 2. Deployment banate hi kya hota hai?

> 🖥️ **Screen:** [01-owner-references.png](../images/01-owner-references.png)

3 replicas ka nginx Deployment banaya. Usne ek ReplicaSet banaya. ReplicaSet ne 3 Pods. ReplicaSet ka naam Deployment ke naam ke aage ek suffix lagakar banta hai.

```bash
kubectl create namespace nginx
kubectl create deployment nginx --image=nginx --replicas=3 -n nginx
kubectl get deploy -n nginx
kubectl get pods --show-labels -n nginx
```

Labels mein ek extra cheez dikhegi: `pod-template-hash`. Ye Kubernetes khud lagata hai, har Pod template ke liye alag. Isse pata chalta hai ki kaunsa Pod kis version ka hai. Aap haath se same `app` label ka Pod bana do, tab bhi confusion nahi hoga.

Label se filter:

```bash
kubectl get pods --selector app=MyPod
```

### 3. ReplicaSet aur labels ka rishta

ReplicaSet Pods ko naam se nahi, **labels** se pehchaanta hai. Rules:

- Selector ke **saare** labels Pod par hone chahiye.
- Aapne haath se ek akela Pod banaya jiske labels match karte hain? ReplicaSet use apna maan lega!
- Aur agar ginti zyada ho gayi, toh kisi ek Pod ko delete bhi kar dega.

Isliye selector mein aisa label rakho jo unique ho. Do teams ka label same hua, toh jhagda pakka.

🗣️ ReplicaSet ko 3 chahiye, 3 chal rahe hain. Aapne same label ka chautha Pod banaya. Kya hoga? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: ek Pod delete hoga, aksar aapka naya wala.

### 4. YAML haath se mat likho!

```bash
# Banata bhi hai, aur YAML bhi dikhata hai
kubectl create deployment blue --image=nginx --replicas=3 -o yaml

# Sirf YAML, cluster mein kuch nahi banega
kubectl create deployment blue --image=nginx --replicas=3 --dry-run=client -o yaml > blue.yml
```

⚠️ `--dry-run=client` bhool gaye toh Deployment sach mein ban jayega. Note wali command mein ye flag nahi hai, dhyan rakhna.

### 5. DaemonSet: Har node par ek guard

> 🖥️ **Screen:** [12-daemonset-layout.png](../images/12-daemonset-layout.png)

Naya node juda? Ek Pod wahan apne aap. Node hata? Pod bhi gaya. Replicas likhne ki zaroorat hi nahi.

Use cases: log collection aur monitoring. Real examples: `kube-proxy`, `kube-flannel`, Weave Net.

Scheduling kaise hoti hai? Kubernetes 1.12 se DaemonSet ke Pods bhi **default scheduler** se jaate hain, node affinity ke saath. Aur ye taint wale nodes par apne aap nahi jaate; control plane par guard chahiye toh toleration lagao.

```bash
kubectl get daemonsets
kubectl get ds -n kube-system
```

`ds` short form hai. `DESIRED` column aapke matching nodes ki ginti ke barabar hoga.

**Banaye kaise?** `kubectl create daemonset` command hoti nahi. Toh jugaad:

```bash
kubectl create deployment elasticsearch -n kube-system --image=registry.k8s.io/fluentd-elasticsearch:1.20 --dry-run=client -o yaml > fluentd.yaml
```

Ab file mein `kind: Deployment` ko `kind: DaemonSet` karo. Par itna kaafi nahi! `replicas`, `strategy` aur `status` lines bhi hatao, warna error aayega. Note mein image `k8s.gcr.io` se hai, wo purani registry band ho chuki hai; ab `registry.k8s.io` use hoti hai.

### 6. Static Pods: Ghar ke kaka

> 🖥️ **Screen:** [12-static-pod-flow.gif](../images/12-static-pod-flow.gif)

kubelet ek folder par nazar rakhta hai:

```text
/etc/kubernetes/manifests
```

Usme Pod ki YAML daalo, Pod chalu. File hatao, Pod band. API server nahi, scheduler nahi, etcd nahi, controller manager bhi nahi. kubelet akela kaafi hai.

Folder ka path confirm karo:

```bash
sudo grep staticPodPath /var/lib/kubelet/config.yaml
# ya
sudo cat /var/lib/kubelet/config.yaml | grep staticPodPath
```

Sirf **Pods** chalte hain. Deployment ya ReplicaSet ki file daaloge toh kuch nahi hoga.

Aur sabse mazedaar baat: `etcd`, `kube-apiserver`, `kube-controller-manager`, `kube-scheduler`, kubeadm cluster mein ye sab khud Static Pods hain! Yahi jawab hai us sawaal ka: "Agar Pods API server banata hai, toh API server ka Pod kaun banata hai?" kubelet!

`kubectl get pods` mein Static Pod ke naam ke end mein node ka naam lagta hai. Ye uska **mirror Pod** hai, sirf dekhne ke liye. kubectl se delete karoge, wapas aa jayega.

### 7. Static Pod vs DaemonSet

> 🖥️ **Screen:** comparison table dikhao

- **Kaun banata hai:** Static ko kubelet. DaemonSet ko DaemonSet controller, API server ke through.
- **Kaam:** Static control plane ke liye. DaemonSet logging aur monitoring ke liye.
- **Kahan:** Static usi node par jahan file hai. DaemonSet saare matching nodes par.
- **Scheduler:** Static ko scheduler dekhta hi nahi. DaemonSet ke Pods aaj default scheduler se jaate hain.
- **ConfigMap, Secret, ServiceAccount:** Static Pod refer nahi kar sakta. DaemonSet kar sakta hai.
- **Ephemeral containers:** Static mein nahi. DaemonSet mein haan.

### 8. Static Pod banao

```bash
kubectl run static-busybox --image=busybox --restart=Never --dry-run=client -o yaml --command -- sleep 1000 | sudo tee /etc/kubernetes/manifests/staticpod.yaml
```

Node ke andar chalana hai, jis node par Pod chahiye. `sudo tee` isliye kyunki `sudo` ke saath seedha `>` kaam nahi karta. Aur `--command --` hamesha **end** mein. Uske baad jo likhoge, wo container ki command hai.

Har node ka path alag ho sakta hai, isliye pehle `staticPodPath` check karo.

### 9. Rollout strategies: Staff badalne ke do tareeke

**Recreate:** sabko ek saath nikaalo, phir naye rakho. Beech mein dukaan band, yaani downtime. Kab use karein? Jab do versions ek saath chal hi nahi sakte.

**RollingUpdate:** default.

> 🖥️ **Screen:** [12-rolling-update.gif](../images/12-rolling-update.gif)

Naya ReplicaSet dheere dheere badhta hai, purana dheere dheere ghatta hai. Speed do settings se control hoti hai, dono default 25%:

```yaml
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
```

`maxSurge` matlab kitne extra Pods chalenge. `maxUnavailable` matlab kitne kam ho sakte hain. Aur readiness probe lagao, tabhi zero downtime sach hoga!

```bash
kubectl describe deploy myapps | grep -i strategyType
```

### 10. Rollout ki commands

```bash
# Naya image lagao. Yahan nginx container ka naam hai
kubectl set image deployment/myapp-deployment nginx=nginx:1.9.1

# Progress aur history
kubectl rollout status deployment/myapp-deployment
kubectl rollout history deployment/myapp-deployment

# Gadbad ho gayi? Wapas!
kubectl rollout undo deployment/myapp-deployment

# Dono ReplicaSets dekho
kubectl get deploy
kubectl get replicasets
```

`set image` ka formula: container ka naam, barabar, naya image. `undo` mein `deployment/` lagana mat bhoolna.

Purana ReplicaSet delete nahi hota, 0 Pods ke saath pada rehta hai. Isiliye rollback itna fast hai!

### 11. Self-healing

Do level ki healing hai:

- **Container crash:** kubelet usi Pod mein restart karta hai.
- **Poora Pod ya node gaya:** ReplicaSet naya Pod banata hai. Pehle ye kaam Replication Controller karta tha, ab ReplicaSet.

Aur app hang ho jaye toh? Uske liye liveness aur readiness probes, jo pichle video mein dekhe.

## 💻 Practical / Terminal Touch

```bash
kubectl create deployment web --image=nginx:1.25 --replicas=3
kubectl rollout status deployment/web

# Jaan bujhkar galat image
kubectl set image deployment/web nginx=nginx:galat-version
kubectl get pods

# Bachao!
kubectl rollout undo deployment/web
kubectl rollout status deployment/web
kubectl get replicasets

# Safai
kubectl delete deployment web
kubectl delete namespace nginx
```

Expected result: galat image par ek naya Pod `ErrImagePull` ya `ImagePullBackOff` dikhayega, par purane 3 Pods chalte rahenge. Customer ko kuch pata nahi chala! Undo ke baad sab `Running`.

## 🎯 Summary & Outro

Quick recap question: har node par log agent chahiye. Deployment ya DaemonSet? Type in the chat!

> 🎤 **Cue:** Answer: DaemonSet.

Aaj humne ReplicaSet, Deployment, DaemonSet, Static Pods, rolling update aur rollback cover kar liya hai.

**Deploy karna har koi jaanta hai. Bina dare rollback karna, wahi professional hai.**

Agle video mein aise Pods jo kaam khatam karke ghar chale jaate hain: Jobs aur CronJobs. Milte hain!
