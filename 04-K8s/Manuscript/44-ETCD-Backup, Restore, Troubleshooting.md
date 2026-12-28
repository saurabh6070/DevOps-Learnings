# 🎬 etcd: Cluster ka Dimaag, Backup aur Restore — Manuscript

> **Source:** [44-ETCD-Backup, Restore, Troubleshooting.md](<../44-ETCD-Backup, Restore, Troubleshooting.md>)

> 🎤 **Cue:** Ye lamba aur important episode hai. Sections 4, 5 aur 8 CKA ke liye sabse zaroori hain.

## 🎬 Hook

Hey everyone! Welcome to my channel. Phone kho gaya, dukh hua. Par contacts, photos, chats? Google backup se sab wapas. Ab socho backup liya hi nahi tha... 💔

Kubernetes mein saari yaaddaasht ek jagah hai: **etcd**. Wo gaya aur backup nahi, toh cluster ko apna naam bhi yaad nahi rahega. CKA mein bhi ye question lagbhag pakka hai. Dhyan se!

## 💡 Core Concept (What)

etcd ek distributed key-value store hai. Har Pod, Secret, Role, Node, sab isi mein likha hai.

Aaj ki analogy: **bank ka register**. Teller, yaani scheduler aur controllers, register nahi chhoote. Sirf ek aadmi likhta hai: **kube-apiserver**.

- Kahan chalta hai? Aksar control plane par.
- Data kahan? `/var/lib/etcd/`.

## 🤔 Why

- Cluster ki **desired state** yahin hai.
- Backup ek file, aur poora cluster state wapas.
- Upgrade se pehle hamesha backup.

Ek limit: ye backup **PV ke andar ka data** nahi leta. MySQL ka backup alag!

## 🧬 Variations: Stacked vs External

> 🖥️ **Screen:** [44-stacked-vs-external-etcd.png](../images/44-stacked-vs-external-etcd.png)

- **Stacked:** etcd control plane node par hi, Pod ban kar. Simple.
- **External:** apni alag machines par. Zyada mazboot, zyada kharcha.

Kaise pata karein? `kube-system` mein `etcd-*` Pod dikha, stacked. Nahi dikha, external. Aur address API server batayega:

```bash
kubectl describe pod kube-apiserver-controlplane -n kube-system | grep -i "etcd-servers\|2379"
```

Bade clusters mein etcd ko alag nodes par le jaate hain, taaki control plane ka load use slow na kare.

## 🏗️ Architecture / Deep Dive

### 1. etcdctl: Register kholne ki chaabi

```bash
apt-get install etcd-client
export ETCDCTL_API=3
```

Purane versions mein `ETCDCTL_API=3` zaroori tha. Naye mein v3 hi default hai, par likhne mein nuksaan nahi.

etcd TLS se band hai, isliye teen files chahiye:

- `--cacert`: server asli hai?
- `--cert`: main kaun hoon.
- `--key`: mera saboot.
- `--endpoints`: kahan, default `127.0.0.1:2379`.

```bash
etcdctl put name john
etcdctl get name
etcdctl get / --prefix --keys-only
cat /etc/kubernetes/manifests/etcd.yaml | grep -i data-dir
etcdctl snapshot save -h
etcdctl snapshot restore -h
```

⚠️ `put` sirf practice wale etcd mein. Cluster ke etcd mein haath se kuch mat likhna! Aur TLS wale cluster mein har command ke saath certs dene padenge.

### 2. Chaunkane wala sach: Secrets khule pade hain!

```bash
ETCDCTL_API=3 etcdctl \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  get /registry/secrets/default/my-secret | hexdump -C
```

Right side mein password seedha dikhega! Base64 bhi nahi.

> 🎤 **Cue:** Note mein files `ca.cert` aur `server.cert` likhi hain. kubeadm mein extension `.crt` hai.

Encryption at rest on hai?

```bash
ps -aux | grep kube-api | grep "encryption-provider-config"
cat /etc/kubernetes/manifests/kube-apiserver.yaml | grep "encryption-provider-config"
```

Khaali? Matlab taala nahi. On karne ke baad **purane** secrets apne aap encrypt nahi hote, unhe dobara likhna padta hai:

```bash
kubectl get secrets --all-namespaces -o json | kubectl replace -f -
```

⚠️ Pehle backup, phir ye.

### 3. Backup: Step 1, certificates dhoondo

Yaad mat karo, dhoondna seekho:

```bash
kubectl get pods -n kube-system
kubectl describe pod etcd-controlplane -n kube-system | grep -i crt
kubectl describe pod etcd-controlplane -n kube-system | grep -i key
kubectl describe pod etcd-controlplane -n kube-system | grep -i url
```

Mapping:

- `--cert-file` jaata hai `--cert` mein.
- `--key-file` jaata hai `--key` mein.
- `--trusted-ca-file` jaata hai `--cacert` mein.
- `--advertise-client-urls` jaata hai `--endpoints` mein.

`peer` wali files **nahi** leni! Exam ka trap.

### 4. ⭐ Backup: Step 2, snapshot

```bash
ETCDCTL_API=3 etcdctl snapshot save /opt/snapshot-pre-boot.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
```

"Snapshot saved." Jahan setup haath se bana ho, paths alag honge:

```bash
ETCDCTL_API=3 etcdctl snapshot save snapshot.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/etcd/ca.crt \
  --cert=/etc/etcd/etcd-server.crt \
  --key=/etc/etcd/etcd-server.key
```

**Step 3, check karo:**

```bash
ETCDCTL_API=3 etcdctl snapshot status snapshot.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/etcd/ca.crt \
  --cert=/etc/etcd/etcd-server.crt \
  --key=/etc/etcd/etcd-server.key
ls -lrth snapshot.db
ls -lrth /opt/snapshot-pre-boot.db
```

`status` file ko padhta hai, server ko nahi, isliye certs ki zaroorat nahi.

⚠️ Do baatein. Snapshot mein saare Secrets hain, ise password ki tarah bachao. Aur node ke bahar copy rakho; ghar ke saath hi backup jal gaya toh kya fayda?

### 5. ⭐ Restore: Time machine

> 🖥️ **Screen:** [44-etcd-backup-restore.gif](../images/44-etcd-backup-restore.gif)

⚠️ Restore ke baad snapshot ke **baad** ke saare changes gaye. Production mein ye aakhri raasta hai.

**Step 1: API server roko**, taaki koi register mein likhe nahi.

```bash
# Jahan API server Linux service hai
service kube-apiserver stop

# kubeadm cluster, jahan wo static pod hai
mv /etc/kubernetes/manifests/kube-apiserver.yaml /root/
```

> 🎤 **Cue:** kubeadm mein `service kube-apiserver stop` kaam nahi karega. Manifest folder se hatao, kubelet Pod band kar dega.

**Step 2: naye folder mein kholo.** Purane ke upar kabhi nahi!

```bash
ETCDCTL_API=3 etcdctl snapshot restore snapshot.db \
  --data-dir /var/lib/etcd-from-backup/ \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/etcd/ca.crt \
  --cert=/etc/etcd/etcd-server.crt \
  --key=/etc/etcd/etcd-server.key
```

Asal mein bas file aur `--data-dir` kaafi hai, kyunki ye bhi server se baat nahi karta.

Aur naya update: etcd 3.6 mein `snapshot status` aur `snapshot restore` `etcdctl` se hat kar **`etcdutl`** mein chale gaye:

```bash
etcdutl snapshot status snapshot.db -w table
etcdutl snapshot restore snapshot.db --data-dir /var/lib/etcd-from-backup
```

**Step 3: etcd ko naya ghar dikhao**

```bash
cat /etc/kubernetes/manifests/etcd.yaml | grep -i hostpath -A 1 | grep -i var
vi /etc/kubernetes/manifests/etcd.yaml
```

`volumes` mein `hostPath` ka `path`:

```yaml
path: /var/lib/etcd-from-backup/
```

Sirf yahi ek jagah! `--data-dir` aur `mountPath` ko mat chhedo, wo container ke andar ka raasta hai. Dono jagah adha adha badloge toh etcd uthega nahi.

**Step 4: uthne do**

```bash
watch "crictl ps | grep etcd"
```

Static pod hai, kubelet khud naya bana dega, ek do minute lag sakte hain. API server ka manifest hataya tha toh wapas rakho:

```bash
mv /root/kube-apiserver.yaml /etc/kubernetes/manifests/
kubectl get pods -A
```

Atak gaya ho toh:

```bash
kubectl delete pod -n kube-system etcd-controlplane
```

Ye tabhi chalega jab API server up ho. Scheduler aur controller manager ka restart hona normal hai, aur achha bhi, taaki wo purani yaad na rakhein.

**Step 5:** jahan etcd service hai:

```bash
systemctl daemon-reload
service etcd restart
```

Stacked kubeadm mein ye step nahi chahiye.

🗣️ Restore ke baad etcd purana data hi dikha raha hai. Kya bhoole? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: manifest mein `hostPath` badalna.

### 6. External etcd par wahi khel

```bash
ssh 192.36.3.6
ps -ef | grep -i etcd
```

Ye lab ka IP hai. Process ki lambi line mein sab hai: `--data-dir`, `--cert-file`, `--key-file`, `--trusted-ca-file`, URLs. Jasoosi!

```bash
ETCDCTL_API=3 etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/etcd/pki/ca.pem \
  --cert=/etc/etcd/pki/etcd.pem \
  --key=/etc/etcd/pki/etcd-key.pem \
  member list
```

Backup:

```bash
ETCDCTL_API=3 etcdctl snapshot save snapshot.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/etcd/pki/ca.pem \
  --cert=/etc/etcd/pki/etcd.pem \
  --key=/etc/etcd/pki/etcd-key.pem
```

Restore. File ka naam wahi do jo aapne save kiya; note mein ye `cluster2.db` hai:

```bash
ETCDCTL_API=3 etcdctl snapshot restore cluster2.db \
  --data-dir=/var/lib/etcd-data-new \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/etcd/pki/ca.pem \
  --cert=/etc/etcd/pki/etcd.pem \
  --key=/etc/etcd/pki/etcd-key.pem

chown -R etcd:etcd /var/lib/etcd-data-new
vi /etc/systemd/system/etcd.service
systemctl daemon-reload
systemctl restart etcd
systemctl status etcd
```

Do naye steps: `chown`, kyunki folder root ka bana hai aur etcd apne user se chalta hai. Aur service file mein `--data-dir=/var/lib/etcd-data-new`.

Logs mein "became leader" aur "ready to serve client requests". Zinda ho gaya! 🎉

⚠️ Kai members wale etcd mein har member par `--name`, `--initial-cluster` jaise flags ke saath restore karna padta hai. Docs follow karo.

### 7. etcd faisla kaise leta hai? RAFT

> 🖥️ **Screen:** [44-raft-write.gif](../images/44-raft-write.gif)

**Write:** hamesha **leader** ke through. Leader likhta hai, sabko bhejta hai, aur **majority** ne haan boli toh pakka. Teen dost, do ki haan, plan final!

**Quorum:**

| Members | Quorum | Kitne gir sakte hain |
|---|---|---|
| 1 | 1 | 0 |
| 2 | 2 | 0 |
| 3 | 2 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 2 |

3 aur 4 dono ek hi failure jhelte hain. Chautha sirf bill badhata hai. Isliye odd: 3, 5, 7.

**Read:** kisi bhi member se maang sakte ho, par default read mein member leader se pakka karta hai ki uska data latest hai. Tabhi strong consistency milti hai.

**Leader election:** har member ka random timer. Jiska pehle khatam, wo vote maangta hai. Majority mili, leader. Phir heartbeat bhejta rehta hai, "Main zinda hoon!"

> 🎤 **Cue:** Note kehta hai members vote mana nahi kar sakte. Asal mein kar sakte hain: us term mein pehle vote de chuke hon, ya candidate ka data purana ho.

### 8. Haath se etcd install

```bash
wget -q --https-only "https://github.com/coreos/etcd/releases/download/v3.3.9/etcd-v3.3.9-linux-amd64.tar.gz"
tar -xvf etcd-v3.3.9-linux-amd64.tar.gz
mv etcd-v3.3.9-linux-amd64/etcd* /usr/local/bin/
mkdir -p /etc/etcd/ /var/lib/etcd/
cp ca.pem kubernetes-key.pem kubernetes.pem /etc/etcd/
```

> 🎤 **Cue:** v3.3.9 bohot purana hai, project ab `etcd-io/etcd` mein hai, current release lo. Note mein `mv` ka path `etcd-v3.3.9-linux-amd64/etcd/*` hai; binaries seedha folder mein hoti hain, isliye `etcd*`.

### 9. Exam ki paanch galtiyan

1. `ETCDCTL_API=3` bhoolna, purane version mein.
2. Live folder par hi restore.
3. API server na rokna.
4. `hostPath` na badalna.
5. Galat certificates, jaise API server wale ya peer wale.

## 💻 Practical / Terminal Touch

⚠️ Sirf disposable lab cluster! Killercoda jaisa kubeadm playground best hai.

```bash
# Backup se pehle
kubectl create configmap yaad --from-literal=msg="main wapas aaunga"
# Section 4 wala snapshot save chalao, phir:
kubectl delete configmap yaad

# Section 5 ke steps 1 se 4 karo, phir:
kubectl get configmap yaad -o yaml
```

Expected result: delete kiya hua `yaad` ConfigMap wapas! Time machine kaam kar gayi.

## 🎯 Summary & Outro

Exam pattern ek line mein: **describe pod, certs nikaalo, snapshot save, verify.**

Quick recap question: 5 member etcd mein kitne gir sakte hain? Type in the chat!

> 🎤 **Cue:** Answer: 2.

Aaj humne etcdctl, encryption check, backup, restore, external etcd aur RAFT cover kar liya hai.

**Backup wo nahi jo aapne liya. Backup wo hai jo aapne restore karke dekha.**

Agle video mein is backup ka sabse bada use: cluster upgrade. Like, subscribe, milte hain!
