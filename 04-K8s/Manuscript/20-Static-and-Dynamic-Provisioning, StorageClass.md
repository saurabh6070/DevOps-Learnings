# 🎬 Static vs Dynamic Provisioning aur StorageClass — Manuscript

> **Source:** [20-Static-and-Dynamic-Provisioning, StorageClass.md](<../20-Static-and-Dynamic-Provisioning, StorageClass.md>)
> **Pehle dekho:** [19-Ephemeral-and-Persistent-Storage.md](19-Ephemeral-and-Persistent-Storage.md): PV, PVC aur StorageClass kya hain

## 🎬 Hook

Hey everyone! Welcome to my channel. Pehle taxi chahiye hoti thi toh ek din pehle phone karke book karni padti thi. Aaj Uber kholo, button dabao, gaadi aa gayi.

Kubernetes storage mein bhi yahi kranti hui hai. Purana tareeka: admin pehle se disk bana kar rakhe. Naya tareeka: button dabao, disk haazir. Aaj dono dekhenge.

## 💡 Core Concept (What)

- **Static provisioning:** admin pehle se disk aur PV banata hai. Advance booking.
- **Dynamic provisioning:** aap PVC banate ho, disk aur PV khud bante hain. Uber.
- **StorageClass:** Uber ka app. Mini chahiye ya SUV, yahin tay hota hai.

## 🤔 Why dynamic?

- 100 developers, har hafte nayi disk. Admin paagal ho jayega!
- Pehle se banayi disk khaali padi hai, phir bhi bill aa raha hai.
- Size galat andaza lagaya, disk waste.

## 🏗️ Architecture / Deep Dive

### 1. Static: Char steps

> 🖥️ **Screen:** [20-static-provisioning.gif](../images/20-static-provisioning.gif)

1. Admin cloud par disk banata hai, ya NFS share.
2. Admin PV banata hai jo us disk ko point kare.
3. User PVC banata hai.
4. Pod PVC use karta hai.

**PV:**

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv-static-demo
spec:
  capacity:
    storage: 5Gi
  accessModes:
    - ReadWriteOnce
  persistentVolumeReclaimPolicy: Retain
  storageClassName: ""
  gcePersistentDisk:
    pdName: my-precreated-gce-disk
    fsType: ext4
```

`capacity` size. `accessModes` kaun kaise use karega. `Retain` matlab PVC delete hone par bhi data rakho. Aur `gcePersistentDisk` us asli Google disk ka naam.

> 🎤 **Cue:** `gcePersistentDisk` purana in-tree format hai. Naye clusters CSI driver use karte hain: `csi.driver: pd.csi.storage.gke.io`. Concept bilkul same hai.

**PVC:**

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: pvc-static-demo
spec:
  storageClassName: ""
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi
```

Dono mein maine `storageClassName: ""` joda hai, note mein ye nahi hai. Kyun? Kyunki bohot clusters mein ek default StorageClass hoti hai. PVC mein khaali string na likho, toh wo apni **nayi** disk bana lega, aur aapka PV akela baitha rahega!

**Pod:**

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: pod-static-demo
spec:
  containers:
    - name: app
      image: nginx
      volumeMounts:
        - mountPath: "/data"
          name: static-storage
  volumes:
    - name: static-storage
      persistentVolumeClaim:
        claimName: pvc-static-demo
```

`claimName` mein PVC ka naam. Pod ko pata hi nahi ki peeche Google hai.

Drawback saaf hai: har nayi disk ke liye admin ko uthana padega.

### 2. Dynamic: Uber mode

> 🖥️ **Screen:** [20-dynamic-provisioning.gif](../images/20-dynamic-provisioning.gif)

1. StorageClass banao, sirf ek baar.
2. PVC mein uska naam likho.
3. Kubernetes disk **aur** PV dono khud banata hai.
4. Pod mein PVC use karo.

Aapko sirf teen cheezein apply karni hain: StorageClass, PVC, Pod. PV gayab!

**StorageClass:**

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: google-storage
provisioner: kubernetes.io/gce-pd
parameters:
  type: pd-standard
  fstype: ext4
reclaimPolicy: Delete
volumeBindingMode: Immediate
```

Paanch cheezein:

- `provisioner`: disk kaun banayega. Yahi driver hai.
- `parameters`: disk ka type. Har provider ke alag.
- `reclaimPolicy: Delete`: ⚠️ PVC delete kiya, toh disk aur data bhi delete! Production database ke liye `Retain` socho.
- `volumeBindingMode: Immediate`: PVC bante hi disk.
- `WaitForFirstConsumer`: jab Pod kisi node par lage, tab disk. Cloud mein yahi behtar, kyunki disk usi zone mein banegi jahan Pod hai.

🗣️ Disk zone A mein bani, Pod zone B mein. Kya hoga? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: normal zonal disk nahi lagegi, Pod Pending rahega. Isliye WaitForFirstConsumer.

**PVC:**

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: pvc-dynamic-demo
spec:
  storageClassName: google-storage
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
```

Poora jaadu ek line mein hai: `storageClassName: google-storage`. Ise likhte hi provisioner jaag jaata hai.

**Pod** bilkul pehle jaisa. Bas `claimName: pvc-dynamic-demo`. Pod ko farak hi nahi pata ki disk static hai ya dynamic. Kitna saaf design!

### 3. Common provisioners

> 🖥️ **Screen:** list dikhao

- `kubernetes.io/gce-pd`: Google. Naya naam `pd.csi.storage.gke.io`.
- `kubernetes.io/aws-ebs`: AWS EBS. Naya `ebs.csi.aws.com`.
- `kubernetes.io/azure-disk`: Azure. Naya `disk.csi.azure.com`.
- `kubernetes.io/no-provisioner`: local disks. Dynamic nahi hota, PV aap banate ho.
- `pxd.portworx.com`: Portworx.

Pehle teen purane built-in naam hain. Naye clusters mein **CSI driver** wale naam use karo, aur driver install hona chahiye. EKS par EBS CSI driver alag se lagana padta hai.

### 4. Seedha comparison

- **Disk:** haath se pehle vs khud, zaroorat par.
- **PV:** admin vs provisioner.
- **Apply:** PV, PVC, Pod vs StorageClass, PVC, Pod.
- **Scale:** kam vs zyada.
- **Kab:** pehle se maujood ya fixed storage vs cloud aur roz badalti zaroorat.

Static bekaar nahi hai. Purani disk jisme data pehle se hai, use jodna ho toh static hi chahiye.

## 💻 Practical / Terminal Touch

Minikube mein default StorageClass free mein milti hai. `pvc.yaml` banao:

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mera-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
```

```bash
kubectl get storageclass
kubectl get pv
kubectl apply -f pvc.yaml
kubectl get pvc,pv
kubectl delete pvc mera-pvc
kubectl get pv
```

Expected result: PV aapne banaya nahi, phir bhi ek aa gaya, status `Bound`. PVC delete karte hi PV bhi gayab, kyunki policy `Delete` hai. Ab socho agar wo production ka data hota!

Cloud cluster par ho toh PVC delete karna mat bhoolna, warna disk ka bill chalega. ⚠️

## 🎯 Summary & Outro

Quick recap question: dynamic provisioning mein PV kaun banata hai? Type in the chat!

> 🎤 **Cue:** Answer: provisioner, StorageClass ke hisaab se.

Aaj humne static, dynamic, StorageClass, binding mode aur provisioners cover kar liya hai.

**Accha system wo hai jahan developer maange aur storage mil jaye, bina admin ko jagaye.**

Agle video mein PV aur PVC ki poori zindagi, aur wo PVC jo Terminating mein atak jaata hai. Milte hain!
