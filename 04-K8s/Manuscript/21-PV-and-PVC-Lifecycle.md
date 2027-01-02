# 🎬 PV aur PVC ka Lifecycle: Bound se Released tak — Manuscript

> **Source:** [21-PV-and-PVC-Lifecycle.md](../21-PV-and-PVC-Lifecycle.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Aapne `kubectl delete pvc` chalaya. Enter dabaya. Aur terminal... atak gaya. Ek minute, do minute. Ctrl+C. PVC abhi bhi `Terminating`.

Kya cluster toot gaya? Nahi! Kubernetes aapka data bacha raha hai. Aaj samjhenge kaise, aur isse nikalte kaise hain.

## 💡 Core Concept (What)

Aaj ki analogy: **kiraye ka makaan**.

- **PV** makaan hai.
- **PVC** rent agreement hai.
- **Pod** kirayedaar hai.
- **Reclaim policy** ye tay karti hai ki agreement khatam hone par makaan ka kya hoga.

Kirayedaar andar baitha ho, toh agreement phaad sakte ho? Nahi. Wahi Terminating ki kahani hai!

## 🤔 Why

- Ek galat reclaim policy, aur production data gaya.
- PVC `Pending` kyun hai, ye debug karna roz ka kaam hai.
- CKA exam mein PV-PVC binding pakka aata hai.

## 🏗️ Architecture / Deep Dive

### 1. Paanch stages

> 🖥️ **Screen:** [21-pv-lifecycle.gif](../images/21-pv-lifecycle.gif)

1. **Provisioning:** makaan bana. Static ya dynamic.
2. **Binding:** agreement sign. Ek PVC, ek PV. Hamesha 1:1.
3. **Using:** Pod andar, data read-write.
4. **Releasing:** PVC delete. Makaan khaali, par saamaan andar pada hai.
5. **Reclaiming:** ab policy decide karegi.

### 2. Binding kab hoti hai?

Checklist:

- PV ka size PVC se **barabar ya zyada**.
- `accessModes` match.
- `storageClassName` match, ya dono mein `""`.
- Chaaho toh `volumeName` ya `claimRef` se zabardasti jodo.

```bash
kubectl get pvc
kubectl get pv
```

Dono par `Bound` dikhna chahiye.

🗣️ PVC ne 50Mi maanga, PV 100Mi ka hai. Bachi hui 50Mi koi doosra PVC le sakta hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi. Binding 1:1 hai, poora PV us ek PVC ka ho gaya.

### 3. Pakki booking: Explicit binding

Chahte ho ki yahi PVC, yahi PV? Dono taraf naam likho.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: foo-pvc
  namespace: foo
spec:
  storageClassName: ""
  volumeName: foo-pv
```

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: foo-pv
spec:
  storageClassName: ""
  claimRef:
    name: foo-pvc
    namespace: foo
```

> 🎤 **Cue:** Bolo ki ye adhoore snippets hain. Apply karne ke liye dono mein `accessModes`, PVC mein `resources.requests.storage`, aur PV mein `capacity` aur volume source, jaise `hostPath`, bhi chahiye.

PVC mein `volumeName`, "mujhe foo-pv chahiye". PV mein `claimRef`, "main sirf foo-pvc ka hoon". Ab beech mein koi aa nahi sakta.

Aur `storageClassName: ""` zaroori hai! Nahi likha toh default StorageClass aa jayegi, aur jodi nahi banegi.

### 4. Poora example, hostPath ke saath

> 🖥️ **Screen:** teeno YAML ek ke baad ek

**Makaan:**

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv-log
spec:
  capacity:
    storage: 100Mi
  accessModes:
    - ReadWriteMany
  persistentVolumeReclaimPolicy: Retain
  hostPath:
    path: /pv/log
```

**Agreement:**

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: claim-log-1
spec:
  storageClassName: ""
  volumeName: pv-log
  resources:
    requests:
      storage: 50Mi
  accessModes:
    - ReadWriteMany
```

`storageClassName: ""` maine joda hai. Note mein nahi hai, aur default StorageClass wale cluster mein iske bina ye bind nahi hoga.

**Kirayedaar:**

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: hostpath-example-linux
spec:
  containers:
    - name: webapp
      image: kodekloud/event-simulator
      volumeMounts:
        - mountPath: /log
          name: myvol
          readOnly: true
  volumes:
    - name: myvol
      persistentVolumeClaim:
        claimName: claim-log-1
```

Pod ke andar `/log`, sirf read. App ko logs likhne hain? Toh `readOnly: true` hatana padega.

Ab `pv-log` Bound, `claim-log-1` Bound. hostPath sirf single-node practice ke liye theek hai, production mein nahi.

### 5. ⭐ PVC Terminating mein atka!

> 🖥️ **Screen:** [21-pvc-stuck-terminating.gif](../images/21-pvc-stuck-terminating.gif)

Pod PVC use kar raha hai. Aapne PVC delete kiya. Kubernetes bola, "Kirayedaar andar hai, main makaan nahi chheen sakta." PVC par ek finalizer hota hai, `kubernetes.io/pvc-protection`. Wahi rok raha hai.

**Fix simple hai:** pehle Pod hatao. PVC khud chala jayega.

Pod kisi Deployment ka hai? Toh Pod delete karoge, naya aa jayega! Deployment ko scale down karo.

Kaun use kar raha hai, ye pata karo:

```bash
kubectl describe pvc claim-log-1 | grep -A2 "Used By"
```

⚠️ Finalizer zabardasti hatane ka shortcut internet par milega. Pod chal raha ho toh mat karna.

### 6. Reclaim policy: Ab makaan ka kya?

- **Retain:** PV `Released` ho jaata hai. Data safe. Par naya PVC ise seedha nahi le sakta, admin ko safai karni padegi. Database ke liye best.
- **Delete:** ⚠️ PV aur asli disk, dono khatam. Dynamic volumes ka default yahi hai!
- **Recycle:** `rm -rf` karke dobara available. Deprecated hai, use mat karo.

Production mein chalte hue PV ki policy badalni ho:

```bash
kubectl patch pv <pv-name> -p '{"spec":{"persistentVolumeReclaimPolicy":"Retain"}}'
```

Ye ek command kisi din aapki naukri bacha sakti hai!

Aur `Released` PV ko dobara use karna ho, toh data check karke `claimRef` hatao, PV phir `Available`.

### 7. Status ki dictionary

- **Available:** khaali, koi bhi le lo.
- **Bound:** agreement ho gaya.
- **Released:** PVC gaya, data abhi hai.
- **Failed:** apne aap safai fail ho gayi.
- **Terminating:** delete maanga, par koi use kar raha hai.

PVC ka ek aur status hota hai, **Pending**. Matlab koi PV match nahi hua, ya `WaitForFirstConsumer` Pod ka intezaar kar raha hai. `kubectl describe pvc` wajah bata dega.

## 💻 Practical / Terminal Touch

Upar ke teeno YAML `pv.yaml`, `pvc.yaml`, `pod.yaml` mein save karo:

```bash
# 1. Sab banao
kubectl apply -f pv.yaml -f pvc.yaml -f pod.yaml
kubectl get pv,pvc

# 2. PVC delete karo, par terminal na atke
kubectl delete pvc claim-log-1 --wait=false
kubectl get pvc

# 3. Pod hatao
kubectl delete pod hostpath-example-linux
kubectl get pvc
kubectl get pv

# 4. Safai
kubectl delete pv pv-log
```

Expected result: step 2 mein `Terminating`. Step 3 ke baad PVC gayab, aur PV `Released`. Poora lifecycle live! Node par `/pv/log` folder phir bhi rahega, use alag se hatana padta hai.

## 🎯 Summary & Outro

Quick recap question: production database ke PV ki reclaim policy kya honi chahiye? Type in the chat!

> 🎤 **Cue:** Answer: Retain, aur backup alag se.

Aaj humne lifecycle, binding, explicit jodi, Terminating ka raaz aur reclaim policies cover kar liya hai.

**Data banana aasaan hai, bachana skill hai.**

Agle video mein poore storage ka hands-on, Ceph ke saath. Like, subscribe, milte hain!
