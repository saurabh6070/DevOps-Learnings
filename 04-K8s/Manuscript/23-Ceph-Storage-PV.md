# 🎬 Ceph Cluster Zero se, aur Kubernetes ke saath CSI — Manuscript

> **Source:** [23-Ceph-Storage-PV.md](../23-Ceph-Storage-PV.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Google Drive ka storage kabhi "full server" nahi bolta. Ek disk kharab hoti hai toh aapki photo gayab nahi hoti. Peeche hazaaron disks ek saath, ek team ki tarah kaam karti hain.

Aaj hum apni khud ki aisi storage team banayenge, **Ceph** se. Aur phir use Kubernetes se jodenge. Lambi journey hai, chai le lo!

## 💡 Core Concept (What)

Ceph software hai jo kai machines ki disks ko milakar ek bada, tikau storage banata hai.

Aaj ki analogy: **ek bank**.

- **MON, monitor:** board of directors. Kaun zinda hai, sab ka naksha inke paas. Faisle majority se.
- **OSD:** tijoriyan. Asli data yahan. Ek disk, ek OSD.
- **MGR, manager:** branch manager. Metrics aur dashboard.
- **MDS:** record keeper. Kaunsi file kahan hai. Sirf CephFS mein chahiye.
- **RGW:** S3 wala counter. Optional.

> 🖥️ **Screen:** [23-ceph-components.png](../images/23-ceph-components.png)

🗣️ MON ki ginti odd kyun rakhte hain, 3 ya 5? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: majority chahiye. 4 MON bhi sirf ek failure jhelte hain, jitna 3. Toh chautha bekaar.

## 🤔 Why

- Ek hi system se block, file aur object storage.
- Disk ya server mare, data ki copies hain.
- Apne data center mein bhi cloud jaisa storage.
- Commodity hardware par chalta hai.

## 🧬 Variations / Types

**Teen interfaces:**

- **RBD:** apna personal locker. `ReadWriteOnce`, database ke liye.
- **CephFS:** shared cupboard. `ReadWriteMany`, kai Pods ek saath.
- **RGW:** S3 jaise buckets, Kubernetes mein `ObjectBucketClaim` se.

**Kubernetes se jodne ke do tareeke:**

- **A. External Ceph + ceph-csi:** Ceph alag machines par. Aaj yahi.
- **B. Rook-Ceph:** Ceph Kubernetes ke andar, operator sab sambhaalta hai.

## 🏗️ Architecture / Deep Dive

### Part A: Ceph cluster

### 1. Taiyaari, har node par

```bash
sudo apt update && sudo apt install -y docker.io python3 lvm2 chrony
sudo systemctl enable --now docker
```

Checklist:

- Kam se kam 3 nodes.
- Har storage node par ek **khaali, raw disk**. Format nahi, partition nahi.
- Nodes ke beech passwordless SSH.
- Time sync, isliye `chrony`. Ceph ko ghadi ka fark bilkul pasand nahi!

⚠️ Cloud par 3 machines aur 3 disks ka bill lagega.

### 2. cephadm install karo

`cephadm` Ceph ka official installer hai. Sab daemons containers mein chalte hain.

```bash
curl --silent --remote-name --location https://github.com/ceph/ceph/raw/quincy/src/cephadm/cephadm
chmod +x cephadm
sudo ./cephadm add-repo --release quincy
sudo ./cephadm install
```

> 🎤 **Cue:** `quincy` purani release hai aur uska support khatam ho chuka hai. Bolo ki docs.ceph.com par active release dekho. Naye releases mein cephadm download karne ka link bhi alag hai.

`ceph` command seedha chalane ke liye client tools bhi chahiye. Ye do raaste hain:

```bash
sudo cephadm install ceph-common
# ya bina install kiye
sudo cephadm shell -- ceph -s
```

### 3. Bootstrap: Bank ka udghaatan 🚀

```bash
sudo cephadm bootstrap --mon-ip <MONITOR_NODE_IP>
```

Ek command, teen kaam:

- Pehla MON aur MGR.
- SSH key aur config, `/etc/ceph/ceph.conf` aur keyring.
- Dashboard, URL aur password ke saath.

⚠️ Dashboard ka password screen par aata hai. Save karo, aur video mein blur karo!

### 4. Baaki nodes ko jodo

```bash
ssh-copy-id -f -i /etc/ceph/ceph.pub root@<NODE_IP>
ceph orch host add <NODE_NAME> <NODE_IP>
```

Pehle Ceph ki public key naye node par. Phir node register. `NODE_NAME` us machine ke asli `hostname` se match hona chahiye. `orch` matlab orchestrator.

### 5. Tijoriyan lagao: OSD

```bash
ceph orch device ls

# Option 1: saari khaali disks
ceph orch apply osd --all-available-devices

# Option 2: ek khaas disk
ceph orch daemon add osd <NODE_NAME>:/dev/sdb
```

⚠️ Option 1 har khaali disk ko le leta hai, aur **aage jo nayi disk lagaoge use bhi**! Shuruaat Option 2 se karo. Disk ka purana data gaya samjho.

### 6. Health check

```bash
ceph -s
```

`health: HEALTH_OK`. Ye do shabd dekhkar jo sukoon milta hai na! `HEALTH_WARN` aaye toh `ceph health detail` wajah batayega.

### 7. Pool aur filesystem

**RBD ke liye:**

```bash
ceph osd pool create rbdpool 128
rbd pool init rbdpool
```

Pool matlab storage ka ek hissa. `128` placement groups ki ginti, yaani data kitne tukdon mein baantega. Naye Ceph mein autoscaler ise khud adjust karta hai, toh number chhod bhi sakte ho.

**CephFS ke liye:**

```bash
ceph fs volume create cephfs
```

Data pool, metadata pool aur MDS, sab khud ban gaye.

### Part B: Kubernetes se jodo

### 8. Do CSI parts

> 🖥️ **Screen:** [23-ceph-csi-flow.gif](../images/23-ceph-csi-flow.gif)

- **Provisioner, ek Deployment:** head office. PVC aaya, Ceph mein disk banwayi. Delete hua, disk hatwayi. RBD ka naam `csi-rbdplugin-provisioner`, CephFS ka `csi-cephfsplugin-provisioner`.
- **Node plugin, ek DaemonSet:** har node par ek helper. Disk ko us node par laakar Pod mein mount karta hai. `csi-rbdplugin` aur `csi-cephfsplugin`.

Provisioner banata hai, node plugin lagata hai. Bas!

### 9. Ceph se teen jaankari lo

```bash
ceph mon dump                    # MON ke address
ceph auth get-key client.admin   # key
ceph fsid                        # cluster ki ID
```

⚠️ Admin key bank ki master chaabi hai. Seekhne ke liye theek. Production mein Kubernetes ke liye alag user banao, sirf `rbdpool` ki permission ke saath.

### 10. ConfigMap aur Secret

```bash
kubectl create namespace ceph-csi
```

Ye command note mein nahi hai, par iske bina aage error aayega.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: ceph-csi-config
  namespace: ceph-csi
data:
  config.json: |-
    [
      {
        "clusterID": "<CEPH_CLUSTER_FSID>",
        "monitors": [
          "10.0.0.11:6789",
          "10.0.0.12:6789",
          "10.0.0.13:6789"
        ]
      }
    ]
---
apiVersion: v1
kind: Secret
metadata:
  name: csi-rbd-secret
  namespace: ceph-csi
stringData:
  userID: admin
  userKey: "<ceph-auth-get-key-output>"
```

ConfigMap batata hai bank **kahan** hai. Secret batata hai andar **kaise** jaana hai. `clusterID` mein fsid, `userKey` mein key.

### 11. CSI driver deploy karo

```bash
git clone https://github.com/ceph/ceph-csi.git
cd ceph-csi/deploy/rbd/kubernetes

kubectl apply -f csi-provisioner-rbac.yaml
kubectl apply -f csi-nodeplugin-rbac.yaml
kubectl apply -f csi-rbdplugin-provisioner.yaml
kubectl apply -f csi-rbdplugin.yaml

kubectl get pods -n ceph-csi
```

Pehle do files permissions, teesri provisioner, chauthi node plugin.

> 🎤 **Cue:** Yahan students sabse zyada atakte hain. Do cheezein dikhao. Ek: in files mein namespace `default` likha hota hai, use `ceph-csi` karna padega. Do: driver ko do aur ConfigMaps chahiye, `ceph-config` aur `ceph-csi-encryption-kms-config`, jo repo ke docs mein hain. Nahi toh Pods `ContainerCreating` mein atke rahenge. Aur `main` ki jagah koi release tag checkout karo.

Expected: provisioner ke 3 Pods, aur har worker node par ek `csi-rbdplugin`.

### 12. StorageClass

**RBD:**

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: ceph-rbd-sc
provisioner: rbd.csi.ceph.com
parameters:
  clusterID: "<CEPH_CLUSTER_FSID>"
  pool: rbdpool
  imageFeatures: layering
  csi.storage.k8s.io/provisioner-secret-name: csi-rbd-secret
  csi.storage.k8s.io/provisioner-secret-namespace: ceph-csi
  csi.storage.k8s.io/controller-expand-secret-name: csi-rbd-secret
  csi.storage.k8s.io/controller-expand-secret-namespace: ceph-csi
  csi.storage.k8s.io/node-stage-secret-name: csi-rbd-secret
  csi.storage.k8s.io/node-stage-secret-namespace: ceph-csi
reclaimPolicy: Delete
allowVolumeExpansion: true
```

Kaunsa cluster, kaunsa pool, aur kaunsi chaabi. `controller-expand` wali do lines maine jodi hain: `allowVolumeExpansion: true` ko sach mein chalane ke liye ye chahiye.

⚠️ `reclaimPolicy: Delete`, matlab PVC gaya toh Ceph ki disk bhi gayi.

**CephFS:**

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: ceph-cephfs-sc
provisioner: cephfs.csi.ceph.com
parameters:
  clusterID: "<CEPH_CLUSTER_FSID>"
  fsName: cephfs
  csi.storage.k8s.io/provisioner-secret-name: csi-cephfs-secret
  csi.storage.k8s.io/provisioner-secret-namespace: ceph-csi
  csi.storage.k8s.io/node-stage-secret-name: csi-cephfs-secret
  csi.storage.k8s.io/node-stage-secret-namespace: ceph-csi
reclaimPolicy: Delete
```

`pool` ki jagah `fsName`. Aur dhyan: iske liye CephFS ka driver `deploy/cephfs/kubernetes` se, aur `csi-cephfs-secret` alag se banana padega. Note ne sirf RBD wala banaya hai.

### 13. PVC aur Pod

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: rbd-pvc
spec:
  storageClassName: ceph-rbd-sc
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi
```

Shared storage chahiye? `cephfs-pvc`: `storageClassName: ceph-cephfs-sc`, `ReadWriteMany`, 10Gi. Bas teen lines ka fark.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: app-with-ceph-storage
spec:
  containers:
    - name: app
      image: nginx
      volumeMounts:
        - mountPath: "/data"
          name: ceph-storage
  volumes:
    - name: ceph-storage
      persistentVolumeClaim:
        claimName: rbd-pvc
```

Ye Pod dekho. Isme kahin "Ceph" ki koi setting hai? Nahi! Yahi Kubernetes storage ki khoobsurti hai.

### 14. Troubleshooting ki dictionary

**Kubernetes side:**

```bash
kubectl get sc
kubectl get pvc
kubectl get pv
kubectl describe pvc rbd-pvc
kubectl get pods -n ceph-csi
```

**Ceph side:**

```bash
ceph -s
ceph osd tree
rbd ls rbdpool
```

`osd tree` kaunsi disk kis host par, up hai ya down. `rbd ls` mein PVC ke liye bani images dikhengi, `csi-vol-` se shuru.

PVC Pending hai? Pehle `describe pvc` ke events, phir provisioner ke logs. Aksar galat `clusterID`, galat key, ya nodes se MON tak network band.

## 💻 Practical / Terminal Touch

Sab set hai? Ek PVC ka safar dono taraf se dekho:

```bash
kubectl apply -f rbd-pvc.yaml -f app-pod.yaml
kubectl get pvc rbd-pvc
rbd ls rbdpool

kubectl exec app-with-ceph-storage -- sh -c 'echo "Ceph mein hoon" > /data/a.txt'
kubectl delete pod app-with-ceph-storage
kubectl apply -f app-pod.yaml
kubectl wait --for=condition=Ready pod/app-with-ceph-storage --timeout=120s
kubectl exec app-with-ceph-storage -- cat /data/a.txt

# ⚠️ Safai: PVC ke saath Ceph ki image bhi hategi
kubectl delete pod app-with-ceph-storage
kubectl delete pvc rbd-pvc
```

Expected result: PVC `Bound`, `rbd ls` mein ek image, aur Pod naya hone ke baad bhi file maujood.

## 🎯 Summary & Outro

Poora safar aath steps mein: bootstrap, hosts aur disks, pool, CSI driver, ConfigMap aur Secret, StorageClass, PVC, Pod.

Quick recap question: Ceph mein asli data kis component mein rehta hai? Type in the chat!

> 🎤 **Cue:** Answer: OSD.

Aaj humne Ceph cluster, cephadm, CSI plugins aur dynamic volumes cover kar liya hai. Aur ye sab haath se karna bhaari laga? Isiliye **Rook** bana hai, jo yahi kaam Kubernetes ke andar operator se karta hai.

**Ek disk par bharosa kismat hai. Kai disks par baanta hua data engineering hai.**

Agle video mein CPU aur memory: requests aur limits. Milte hain!
