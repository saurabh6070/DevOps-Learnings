# 🎬 Ephemeral vs Persistent Storage — Manuscript

> **Source:** [19-Ephemeral-and-Persistent-Storage.md](../19-Ephemeral-and-Persistent-Storage.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Snapchat ki story 24 ghante mein gayab. Google Photos ki photo saalon baad bhi wahin. Dono data hain, par dono ki **zindagi** alag hai.

Kubernetes mein bhi pehla sawaal yahi hai: ye data kitne din jeena chahiye? Galat jawab diya, toh ya toh paisa barbaad, ya data!

## 💡 Core Concept (What)

Aaj ki analogy: **exam hall**.

- **emptyDir** rough sheet hai. Exam khatam, sheet kachre mein.
- **hostPath** desk par likhi hui baat hai. Wahi desk mili toh dikhegi, doosri mili toh nahi.
- **PersistentVolume** answer sheet hai. Aap ghar chale gaye, wo safe rakhi hai.

> 🖥️ **Screen:** [19-storage-lifetimes.png](../images/19-storage-lifetimes.png)

Picture ka rule: **data Pod se jitna door, utna zyada zinda.**

## 🤔 Why

- Cache aur temporary files ke liye mehngi disk kyun?
- Database ka data Pod ke saath marna nahi chahiye.
- Pod kisi bhi node par ja sakta hai, data bhi milna chahiye.

## 🧬 Variations / Types

**Ephemeral:** `emptyDir`, `configMap`, `secret`, `downwardAPI`. Note `hostPath` ko bhi isi list mein rakhta hai, kyunki wo bharosemand permanent storage nahi hai.

**Persistent:** PersistentVolume, PersistentVolumeClaim, StorageClass.

## 🏗️ Architecture / Deep Dive

### 1. Ephemeral storage

Pod hai toh data hai. Pod delete, data delete. Setup zero, bahar ki koi disk nahi chahiye. Scratch space, cache, aur containers ke beech file share karne ke liye best.

### 2. emptyDir: Rough sheet

Pod node par aaya, ek khaali folder bana. Isliye naam `emptyDir`.

- Pod ke saare containers ise share kar sakte hain.
- Container restart hua? Data **bacha** hai.
- Pod delete ya evict hua? Data **gaya**.
- `medium: Memory` likho toh RAM mein banega. Super fast, par container ki memory limit mein gina jaata hai.

```yaml
  volumes:
  - name: scratch
    emptyDir: {}
```

Use cases: calculation ki temporary files, sidecar ke saath sharing, aur lambi calculation ka checkpoint.

🗣️ Container crash hoke restart hua. emptyDir ka data bacha ya gaya? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: bacha. Sirf Pod jaane par jaata hai.

### 3. hostPath: Desk par likha

Node ka asli folder seedha Pod mein.

- Pod delete hua, folder node par rahega.
- Pod doosre node par gaya? Purana data wahan **nahi** milega.
- ⚠️ Security risk! Pod ko node ki files mil jaati hain. Galat path diya toh poora node khatre mein.

Kab use karein? Node ke logs padhne wale agents, monitoring DaemonSets. Apni normal app mein nahi.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: hostpath-example-linux
spec:
  os:
    name: linux
  nodeSelector:
    kubernetes.io/os: linux
  containers:
  - name: example-container
    image: registry.k8s.io/test-webserver
    volumeMounts:
    - mountPath: /foo
      name: example-volume
      readOnly: true
  volumes:
  - name: example-volume
    hostPath:
      path: /data/foo
      type: Directory
```

Samjho. `nodeSelector` isse Linux node par bhejta hai; `os.name` sirf batata hai ki ye Linux Pod hai. Container ko `/foo` par dikhega, sirf padhne ke liye. Asli folder node par `/data/foo`.

`type: Directory` matlab folder pehle se hona chahiye, warna Pod start nahi hoga. Doosre options: `DirectoryOrCreate`, `File`, `FileOrCreate`.

### 4. Persistent storage: Teen kirdaar

> 🖥️ **Screen:** [19-pod-pvc-pv.png](../images/19-pod-pvc-pv.png)

Kiraye ka ghar dhoondne jaisa hai:

- **PV, PersistentVolume:** asli makaan. AWS EBS, Azure Disk, GCE Persistent Disk ya NFS. Ye poore cluster ka hota hai, kisi namespace ka nahi. Pod se alag zindagi.
- **PVC, PersistentVolumeClaim:** aapki demand. "Mujhe 5 Gi chahiye, read-write." Ye namespace mein hota hai.
- **StorageClass:** builder. "Demand do, main makaan bana kar deta hoon." SSD chahiye ya HDD, wo bhi yahin decide.

Pod sirf PVC ko jaanta hai. Peeche AWS hai ya NFS, use koi matlab nahi. Isliye wahi YAML har jagah chalta hai.

PV banane ke do tareeke: **static**, admin haath se. **Dynamic**, StorageClass khud. Agla video isi par hai.

**Access modes:**

- `ReadWriteOnce`: ek **node** se read-write.
- `ReadOnlyMany`: kai nodes se sirf read.
- `ReadWriteMany`: kai nodes se read-write. NFS jaisi shared storage chahiye, normal EBS se nahi hoga.

Dhyan do, Once ka matlab ek *node* hai, ek *Pod* nahi. Interview trap! Sach mein ek hi Pod chahiye toh `ReadWriteOncePod`.

PVC, PV se judta hai size, access mode aur StorageClass dekhkar. Jud gaya toh status `Bound`.

StorageClass mein teen cheezein hoti hain: provisioner, reclaim policy, aur volume binding mode.

### 5. Comparison

> 🖥️ **Screen:** table dikhao

- **Zindagi:** Pod ke saath vs Pod se alag.
- **Pod delete:** data gaya vs data safe.
- **Setup:** simple vs PV, PVC, StorageClass.
- **Kaam:** cache, scratch vs database.
- **Node badla:** nahi milega vs network storage ho toh milega.

## 💻 Practical / Terminal Touch

emptyDir ki poori zindagi dekho. Ye `scratch.yaml` hai:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: scratch
spec:
  containers:
  - name: c1
    image: busybox:1.36
    command: ["sh", "-c", "sleep 3600"]
    volumeMounts:
    - name: rough
      mountPath: /rough
  volumes:
  - name: rough
    emptyDir: {}
```

```bash
kubectl apply -f scratch.yaml
kubectl wait --for=condition=Ready pod/scratch --timeout=60s
kubectl exec scratch -- sh -c 'echo hello > /rough/a.txt'
kubectl exec scratch -- cat /rough/a.txt

kubectl delete pod scratch
kubectl apply -f scratch.yaml
kubectl wait --for=condition=Ready pod/scratch --timeout=60s
kubectl exec scratch -- ls /rough
kubectl delete pod scratch
```

Expected result: pehle `hello`, aur naye Pod mein folder khaali. Rough sheet kachre mein gayi!

## 🎯 Summary & Outro

Quick recap question: MySQL ka data kahan rakhoge, aur image thumbnails ka cache kahan? Type in the chat!

> 🎤 **Cue:** Answer: MySQL PVC par, cache emptyDir par.

Aaj humne emptyDir, hostPath, PV, PVC, StorageClass aur access modes cover kar liya hai.

**Har data kimti nahi hota. Samajhdaari ye jaanne mein hai ki kaunsa hai.**

Agle video mein static vs dynamic provisioning, apne haathon se. Subscribe, milte hain!
