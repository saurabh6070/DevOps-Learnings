# 🎬 Scheduler Internals: Node ka Swayamvar — Manuscript

> **Source:** [50-Scheduler-Internals-and-Troubleshooting.md](../50-Scheduler-Internals-and-Troubleshooting.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Shaadi.com par filter lagaya: same city, same profession. 500 mein se 20 bache. Phir un 20 ko compare kiya, aur sabse best chuna.

Kubernetes scheduler har Pod ke liye yahi karta hai! Filter, score, rishta pakka. Aaj uska dimaag kholte hain.

## 💡 Core Concept (What)

Scheduler sirf ek faisla leta hai: **ye Pod kis node par?** Chalata nahi, wo kubelet ka kaam hai.

Analogy: **rishta karane wali aunty**. Biodata dekhti hai, mismatch hataati hai, baaki ko number deti hai, sabse achha rishta pakka karti hai. Ghar basana dulha-dulhan ka kaam!

## 🤔 Why

- Pod `Pending` hai, toh samajh aana chahiye aunty kahan atki.
- Kabhi scheduler khud band hota hai.
- Khaas workload ko khaas rule chahiye.

## 🧬 Variations: Node chunne ke teen tareeke

- Default scheduler, 99 percent cases.
- `nodeName`: love marriage, aunty ko poocha hi nahi.
- `schedulerName`: doosri aunty.

## 🏗️ Architecture / Deep Dive

### 1. `nodeName`: Seedha rishta

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx
spec:
  nodeName: Node001
  containers:
  - image: nginx
    name: nginx
```

Scheduler skip. Us node ka kubelet Pod utha leta hai. Asli node ke naam chhote akshar mein hote hain, jaise `node001`, `kubectl get nodes` se dekho.

⚠️ Koi check nahi hota! Node ka naam galat, toh Pod chalega nahi. Jagah nahi, toh kubelet reject kar dega.

### 2. Aunty chhutti par: Scheduler band

Nishaani:

- Naye Pods `Pending`.
- `kubectl describe pod <pod-name>` mein `Node: <none>`, aur **Events khaali**.

Ye khaali Events hi sabse bada clue hai. Scheduler zinda hota toh `FailedScheduling` likhta. Purane Pods chalte rehte hain, unka rishta ho chuka hai.

**Tareeka 1:** `nodeName` daalo. Maujooda Pod mein badal nahi sakte, delete karke naya.

**Tareeka 2:** Binding object, scheduler ki nakal:

```bash
curl --header "Content-Type:application/json" \
     --request POST \
     --data '{"apiVersion":"v1", "kind": "Binding", ....}' \
     http://$SERVER/api/v1/namespaces/default/$PODNAME/binding/
```

> 🎤 **Cue:** Note ke URL mein `pods/` chhoot gaya hai. Aur `....` ki jagah asli data chahiye. Chalne wala version, `kubectl proxy` ke saath:

```bash
kubectl proxy --port=8001 &
curl --header "Content-Type:application/json" --request POST \
  --data '{"apiVersion":"v1","kind":"Binding","metadata":{"name":"nginx"},"target":{"apiVersion":"v1","kind":"Node","name":"node01"}}' \
  http://localhost:8001/api/v1/namespaces/default/pods/nginx/binding/
kill %1
```

### 3. Doosri aunty: Custom scheduler

Cluster mein ek se zyada scheduler ho sakte hain, Deployment ya static Pod ban kar, har ek ka **alag naam**.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx
spec:
  schedulerName: my-scheduler
  containers:
  - image: nginx
    name: nginx
```

```bash
kubectl get events -o wide
kubectl logs my-scheduler -n kube-system
```

Events mein `SOURCE` dekho: `my-scheduler` ya `default-scheduler`. Pata chal jayega kisne rishta karaya. Lab ke liye course ke Lectures 79 aur 80 dekho.

🗣️ `schedulerName` mein typo ho gaya, waisa scheduler hai hi nahi. Pod ka status? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: Pending, hamesha, bina kisi event ke.

### 4. ⭐ Andar ki kahani: Pipeline

> 🖥️ **Screen:** [50-scheduling-pipeline.gif](../images/50-scheduling-pipeline.gif)

1. **Queue:** naya Pod line mein.
2. **Queue sort:** zyada **priority** wala aage. VIP entry!
3. **Filter:** jagah nahi, taint, affinity mismatch? Node bahar.
4. **Score:** bache nodes ko number. Ek ka 60, doosre ka 85.
5. **Bind:** sabse zyada number wale ke saath rishta pakka.

Score mein sirf khaali jagah nahi ginti. Image pehle se hai? Pods bante hue hain? Affinity pasand hai? Sabke marks.

Filter mein sab bahar? Tab message: `0/3 nodes are available`.

### 5. Plugins aur extension points

Har step chhote **plugins** se bana hai. Aur har step par ek socket hai, **extension point**, jahan apna plugin laga sakte ho. Poori aunty badalne ki zaroorat nahi, bas uski checklist mein ek line jodo.

### 6. Kai schedulers vs profiles

Do alag schedulers ek saath? Do problem:

- **Race condition:** dono ne ek hi node ki aakhri jagah do alag Pods ko de di.
- Do process, do binary, do guna dekhbhaal.

**Ilaaj, Kubernetes 1.18 se: Scheduler Profiles.** Ek hi scheduler, andar kai profile, har ek ka apna `schedulerName`. Ek aunty, do alag checklist:

```yaml
apiVersion: kubescheduler.config.k8s.io/v1
kind: KubeSchedulerConfiguration
profiles:
  - schedulerName: default-scheduler
  - schedulerName: no-scoring-scheduler
    plugins:
      preScore:
        disabled:
        - name: '*'
      score:
        disabled:
        - name: '*'
```

### 7. 🚑 Kiski galti?

- **Pod ko node nahi mila:** Scheduler.
- **Replicas ban hi nahi rahe:** Controller Manager.

Farq pakdo: Pod **hai** par Pending, toh scheduler. Pod **hai hi nahi**, toh controller manager.

Dono static Pods hain, manifest yahan:

```bash
ls /etc/kubernetes/manifests/
kubectl get pods -n kube-system | grep -E "scheduler|controller-manager"
```

File theek karo, save karo, kubelet khud naya Pod bana dega. `kubectl edit` se nahi hoga.

## 💻 Practical / Terminal Touch

Aunty ko chhutti par bhejo, sirf lab mein:

```bash
minikube start -p rishta
minikube ssh -p rishta -- "sudo mv /etc/kubernetes/manifests/kube-scheduler.yaml /tmp/"
sleep 20
kubectl run kunwara --image=nginx
kubectl get pod kunwara
kubectl describe pod kunwara | tail -3

minikube ssh -p rishta -- "sudo mv /tmp/kube-scheduler.yaml /etc/kubernetes/manifests/"
sleep 30
kubectl get pod kunwara -o wide
minikube delete -p rishta
```

Expected result: pehle `Pending`, Events `<none>`. Scheduler wapas aate hi `Running`. Rishta pakka! 🎉

## 🎯 Summary & Outro

Quick recap question: Filter aur Score, pehle kaun? Type in the chat!

> 🎤 **Cue:** Answer: Filter.

Aaj humne nodeName, binding, custom schedulers, pipeline, profiles aur troubleshooting cover kar liya hai.

**Achha faisla do step mein hota hai: pehle jo nahi chalega use hatao, phir jo best hai use chuno.**

Agle video mein cluster ka CCTV: Prometheus aur Grafana! Milte hain!
