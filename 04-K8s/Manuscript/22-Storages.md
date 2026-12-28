# 🎬 Kubernetes Storage Hands-On: emptyDir se EBS aur Ceph tak — Manuscript

> **Source:** [22-Storages.md](../22-Storages.md)
> **Pehle dekho:** [19](19-Ephemeral-and-Persistent-Storage.md), [20](<20-Static-and-Dynamic-Provisioning, StorageClass.md>) aur [21](21-PV-and-PVC-Lifecycle.md): storage types, provisioning aur lifecycle

## 🎬 Hook

Hey everyone! Welcome to my channel. Cricket ke rules padhne se koi batsman nahi banta. Net practice chahiye!

Teen videos se hum storage ki theory padh rahe hain. Aaj net practice: emptyDir, phir hostPath, phir AWS ki asli disk, aur aakhir mein **Ceph**, jise badi companies aur data centers use karte hain.

## 💡 Core Concept (What)

Aaj ki analogy: **aapka saamaan kahan rakha hai**.

- **emptyDir:** hostel ke kamre ki shared almari. Kamra chhoda, almari khaali.
- **hostPath:** ek hi sheher ke ghar ka store room. Sheher badla, saamaan wahin reh gaya.
- **AWS EBS:** godown, par ek hi zone mein.
- **Ceph:** apna khud ka godown network. Ek godown jal gaya, saamaan doosron mein copy hai.

## 🤔 Why

- Galat storage chuna, toh replicas ka data alag alag ho jayega.
- Cloud disk ek zone mein hoti hai, ye nahi pata toh Pod Pending.
- On-premise mein AWS nahi hota, wahan Ceph jaise systems chalte hain.

## 🧬 Variations / Types

**Ephemeral:** emptyDir, ConfigMap, Secret. **Persistent:** PV, PVC, StorageClass. Detail 19 number video mein hai, seedha practice par aate hain.

## 🏗️ Architecture / Deep Dive

### 1. emptyDir aur replicas ka confusion

> 🖥️ **Screen:** [22-emptydir-per-pod.png](../images/22-emptydir-per-pod.png)

🗣️ Deployment mein `replicas: 3` hai, aur ek emptyDir. Kitni disk banengi, ek ya teen? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: teen! Har Pod ki apni.

Ek kamre ke roommates almari share karte hain. Padosi kamre wale nahi. Matlab **same Pod ke containers** share karte hain, **alag Pods kabhi nahi**.

Do container wala asli example:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-with-emptydir
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx
        command: ["sleep", "infinity"]
        volumeMounts:
        - name: emptydirvolume
          mountPath: /data1
      - name: ubuntu
        image: ubuntu
        command: ["tail", "-f", "/dev/null"]
        volumeMounts:
        - name: emptydirvolume
          mountPath: /data2/
      volumes:
      - name: emptydirvolume
        emptyDir: {}
```

Dekho, nginx ko ye `/data1` par dikhta hai aur ubuntu ko `/data2` par. Raaste alag, almari ek! Isi trick se writer container `/data/out` mein likhta hai, aur reader container `/data/in` se padhta hai. Yahi sidecar pattern hai.

Dono containers mein `sleep` aur `tail` kyun? Taaki container zinda rahe aur hum andar jaakar khel sakein. Isliye is demo mein nginx website serve nahi karega.

**Quick true ya false:**

- Pod start hone par banta hai? True.
- Pod delete par delete? True.
- Container restart par data bachta hai? True.
- Same Deployment ke Pods share karte hain? **False.**
- Pod delete ke baad bhi rehta hai? **False.**

**Kab use karein?** Zip kholna, sidecar ke saath sharing, download kiya hua cache jaise model weights, aur init container se main container ko config dena.

**Kab nahi?**

- Pod jaane ke baad data chahiye: PVC.
- Kai Pods ko ek hi data chahiye: PVC with `ReadWriteMany`.
- Node girne par bhi data chahiye: network storage wala PVC, jaise EBS ya NFS.

### 2. hostPath: Static provisioning

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: local-pv
spec:
  storageClassName: ""
  capacity:
    storage: 5Gi
  accessModes:
    - ReadWriteOnce
  hostPath:
    path: /mnt/data
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: local-pvc
spec:
  storageClassName: ""
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: pod-using-pvc
spec:
  containers:
  - name: app
    image: nginx
    volumeMounts:
    - mountPath: "/usr/share/nginx/html"
      name: storage
  volumes:
  - name: storage
    persistentVolumeClaim:
      claimName: local-pvc
```

Humne PV haath se banaya, isliye ye **static** provisioning hai. `storageClassName: ""` maine joda hai, taaki default StorageClass beech mein na aaye.

nginx ka website folder ab node ke `/mnt/data` se aa raha hai. Node par file badlo, website badal gayi.

⚠️ Par Pod doosre node par gaya, toh data peeche chhoot jayega. Sirf testing aur single-node cluster ke liye.

### 3. AWS EBS: Dynamic provisioning

⚠️ EBS disk aur EKS cluster ka bill lagta hai. Practice ke baad PVC delete karna.

**Step 1: CSI driver**

```bash
kubectl apply -k "github.com/kubernetes-sigs/aws-ebs-csi-driver/deploy/kubernetes/overlays/stable/?ref=release-1.38"
kubectl get pods -n kube-system -l app.kubernetes.io/name=aws-ebs-csi-driver
```

> 🎤 **Cue:** Release number current docs se lo. Note kehta hai EKS mein driver pehle se hota hai; normal EKS mein nahi hota, EBS CSI driver add-on lagana padta hai. EKS Auto Mode mein ye built-in hai.

Driver ko disk banane ke liye **IAM permission** bhi chahiye. Nahi di toh PVC `Pending`, aur events mein "UnauthorizedOperation".

**Step 2: StorageClass**

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: gp3
allowVolumeExpansion: true
provisioner: ebs.csi.aws.com
volumeBindingMode: WaitForFirstConsumer
parameters:
  type: gp3
```

`allowVolumeExpansion`: baad mein disk badi kar sakte ho, chhoti nahi. `WaitForFirstConsumer`: pehle dekho Pod kis zone mein hai, phir wahin disk banao. EBS **zonal** hai, isliye ye line sona hai.

**Step 3: PVC**

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: ebs-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
  storageClassName: gp3
```

**Step 4: Deployment**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pvdeploy
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mypv
  template:
    metadata:
      labels:
        app: mypv
    spec:
      containers:
      - name: shell
        image: ubuntu
        command: ["/bin/bash", "-c", "sleep 10000"]
        volumeMounts:
        - name: mypd
          mountPath: "/tmp/persistent"
      volumes:
      - name: mypd
        persistentVolumeClaim:
          claimName: ebs-pvc
```

Do cheezein maine badli hain. `centos` image ab maintain nahi hoti, isliye `ubuntu`. Aur note mein `replicas: 2` hai, maine 1 rakha. Kyun? EBS `ReadWriteOnce` hai, ek time par ek node. Doosra Pod doosre node par gaya, toh atak jayega. Har replica ko apni disk chahiye? Wo kaam **StatefulSet** karta hai.

Disk types: `gp2`, `gp3`, `io1`. Aam kaam ke liye `gp3`.

### 4. Static vs Dynamic, 30 second mein

> 🖥️ **Screen:** pehle [static](../images/20-static-provisioning.gif), phir [dynamic](../images/20-dynamic-provisioning.gif)

- PV: admin haath se vs Kubernetes khud.
- Timing: pehle se vs zaroorat par.
- StorageClass: zaroori nahi vs zaroori.
- Mehnat: zyada vs kam.

Aaj ka hostPath static tha, EBS dynamic.

### 5. Ceph kya hai?

Ceph ek **distributed storage** hai. Kai servers ki disks milakar ek bada storage. Data ki copies alag alag machines par. Teen tarah se milta hai:

- **RBD:** block, yaani ek disk jaisa.
- **CephFS:** shared folder jaisa.
- **Object Gateway:** S3 jaisa.

Cluster lagane ka idea:

1. Teen EC2 machines, taaki quorum bane, yaani majority vote.
2. Ceph packages: `ceph`, `ceph-mon`, `ceph-osd`, `ceph-mgr`.
3. Monitors aur OSDs configure karo.
4. Health check:

```bash
ceph -s
```

`HEALTH_OK` chahiye. Poora step by step setup agle video mein. ⚠️ Teen EC2 aur unki disks ka bill yaad rakhna.

### 6. Coupling vs Decoupling

> 🖥️ **Screen:** [22-ceph-coupling.png](../images/22-ceph-coupling.png)

**Coupling:** Ceph ka address PV ke andar hi likha hai.

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: ceph-pv
spec:
  capacity:
    storage: 10Gi
  accessModes:
    - ReadWriteOnce
  rbd:
    monitors:
      - 10.0.0.1:6789
      - 10.0.0.2:6789
      - 10.0.0.3:6789
    pool: kube
    image: ceph-image
    user: admin
    secretRef:
      name: ceph-secret
```

`monitors` Ceph ke address, `pool` storage ka hissa, `image` disk ka naam, aur `ceph-secret` mein key. PVC `ceph-pvc` 10Gi maangta hai, aur Pod `pod-ceph-coupled` use `/data` par lagata hai. Monitor ka IP badla? Har PV theek karo. Sirdard!

**Decoupling:** Ceph ki details ek hi jagah, StorageClass mein.

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: ceph-sc
provisioner: kubernetes.io/rbd
parameters:
  monitors: 10.0.0.1:6789,10.0.0.2:6789,10.0.0.3:6789
  pool: kube
  user: admin
  secretRef: ceph-secret
```

PVC `ceph-pvc-decoupled` mein bas `storageClassName: ceph-sc` aur 5Gi. Pod `pod-ceph-decoupled` us PVC ko use karta hai. Developer ko pata hi nahi ki peeche Ceph hai. Kal storage badla, developer ka YAML wahi.

Dono mein ek Secret lagta hai:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: ceph-secret
type: kubernetes.io/rbd
data:
  key: <base64-encoded-ceph-key>
```

> 🎤 **Cue:** Ye zaroor bolo: `rbd:` aur `kubernetes.io/rbd` purane in-tree drivers hain, jo Kubernetes 1.31 se hat chuke hain. Aaj **ceph-csi** use hota hai, provisioner `rbd.csi.ceph.com`. Coupling aur decoupling ka idea wahi hai, sirf driver naya.

## 💻 Practical / Terminal Touch

Roommates wala test. Upar wala Deployment `emptydir.yaml` mein save karo:

```bash
kubectl apply -f emptydir.yaml
kubectl rollout status deployment/nginx-with-emptydir
kubectl get pods -l app=nginx

# POD1 aur POD2 mein asli naam daalo
kubectl exec POD1 -c nginx -- sh -c 'echo "roommate ko hello" > /data1/note.txt'
kubectl exec POD1 -c ubuntu -- cat /data2/note.txt
kubectl exec POD2 -c ubuntu -- ls /data2

kubectl delete -f emptydir.yaml
```

Expected result: POD1 ke ubuntu ko note mil gaya. POD2 ka folder khaali. Roommate haan, padosi nahi!

## 🎯 Summary & Outro

Quick recap question: teen replicas ko **same** files chahiye. emptyDir, EBS ya CephFS? Type in the chat!

> 🎤 **Cue:** Answer: CephFS, kyunki ReadWriteMany chahiye.

Aaj humne emptyDir, hostPath, EBS CSI, Ceph aur coupling-decoupling cover kar liya hai.

**Storage chunne se pehle ek sawaal poocho: ye Pod mar gaya toh data kahan milega?**

Agle video mein Ceph cluster zero se khada karenge. Subscribe, milte hain!
