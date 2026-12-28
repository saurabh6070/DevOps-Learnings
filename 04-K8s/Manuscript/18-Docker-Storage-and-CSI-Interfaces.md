# 🎬 Docker Storage aur CSI: Data Kahan Rehta Hai? — Manuscript

> **Source:** [18-Docker-Storage-and-CSI-Interfaces.md](../18-Docker-Storage-and-CSI-Interfaces.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Aapne MySQL ka container chalaya, hazaar users ka data daala, container delete kiya. Aur data? Gaya! 😱

Amazon ka order history aise gayab ho jaye toh? Isliye aaj samjhenge ki container ka data asli mein rehta kahan hai, aur use bachate kaise hain.

## 💡 Core Concept (What)

Aaj ki analogy: **kiraye ka flat**.

- **Image layers** building ka structure hai. Aap badal nahi sakte.
- **Container layer** aapka saamaan jo flat mein rakha hai. Flat chhoda, saamaan phenk diya.
- **Volume** bahar ka storage locker hai. Flat badlo, locker wahi rahega.

Docker do tarah ke drivers use karta hai. **Storage driver** image ki layers sambhaalta hai. **Volume driver** aapka permanent data.

## 🤔 Why

- Container kabhi bhi mar sakta hai, data nahi marna chahiye.
- Layers share hone se disk bachti hai.
- Kubernetes ka poora storage system inhi ideas par bana hai.

## 🧬 Variations: Do tarah ke mount

> 🖥️ **Screen:** [18-volume-vs-bind.png](../images/18-volume-vs-bind.png)

- **Volume mount:** locker Docker ka, wahi sambhaalta hai.
- **Bind mount:** host ka koi bhi folder jo aap chuno.

## 🏗️ Architecture / Deep Dive

### 1. Docker ka ghar

> 🖥️ **Screen:** [18-docker-directory.png](../images/18-docker-directory.png)

Sab kuch `/var/lib/docker` mein:

- `aufs`: image layers, purane driver ke liye. Aaj yahan `overlay2` milega.
- `containers`: har container ka folder, logs aur settings.
- `image`: images ki jaankari.
- `volumes`: aapka permanent data.

⚠️ Is folder mein haath se kuch delete mat karna. Naye Docker installs mein images containerd ke paas bhi ho sakti hain, toh folder thoda alag dikhega.

### 2. Layers: Biryani jaisi

> 🖥️ **Screen:** [18-image-layers.png](../images/18-image-layers.png)

Image layers mein banti hai: base OS, uske upar packages, uske upar aapka code. Push ya pull karte waqt Docker dekhta hai kaunsi layers pehle se hain. Sirf nayi layers jaati hain.

Teen fayde: upload fast, storage kam, efficiency zyada.

Image layers **read-only** hain. Container chalao toh upar ek patli **read-write** layer lagti hai. Image ki file badloge toh uski copy is layer mein banti hai. Ise copy-on-write kehte hain. Aur container delete, toh ye layer bhi delete.

🗣️ Ek image se 10 containers. Image ki kitni copies disk par? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: ek. Har container ki sirf apni patli layer hoti hai.

### 3. Volume mount

```bash
docker volume create data_volume
docker run -v data_volume:/var/lib/mysql mysql
```

Pehli command `/var/lib/docker/volumes/` mein folder banati hai. Doosri use container ke `/var/lib/mysql` par lagati hai, jahan MySQL apna data likhta hai. Pehli command skip karo toh bhi chalega, volume khud ban jayega.

> 🎤 **Cue:** MySQL image ko password chahiye, warna container band ho jayega. Live demo mein `-e MYSQL_ROOT_PASSWORD=demo123` jodna.

### 4. Bind mount

```bash
# Purana tareeka
docker run -v /data/mysql:/var/lib/mysql mysql

# Naya, saaf tareeka
docker run --mount type=bind,source=/data/mysql,target=/var/lib/mysql mysql
```

Colon se pehle host ka raasta, baad mein container ka. `--mount` mein har cheez naam se likhi hai, padhna aasaan. Aur ek fark: folder nahi mila toh `-v` khud bana deta hai, `--mount` error deta hai. Error behtar hai, spelling mistake pakdi jaati hai!

### 5. Storage drivers

Naam sun lo: AUFS, ZFS, BTRFS, Device Mapper, Overlay, Overlay2. Docker aapke OS ke hisaab se khud chunta hai.

Note kehta hai Ubuntu ka default AUFS hai. Wo purani baat hai. Aaj lagbhag har Linux par **overlay2** hai, aur AUFS Docker se hat chuka hai. Apna check karo:

```bash
docker info | grep "Storage Driver"
```

### 6. Volume drivers

Storage driver layers ke liye, volume driver aapke data ke liye. Default `local` hai. Doosre: Convoy, gce-docker, Portworx, Azure File Storage, NetApp, RexRay.

AWS EBS disk lagani ho:

```bash
docker run -it --name mysql --volume-driver rexray/ebs --mount src=ebs-vol,target=/var/lib/mysql mysql
```

Matlab data aapki machine par nahi, AWS ki disk par. Volume driver khud batana padta hai, `--volume-driver` se. ⚠️ EBS ka paisa lagta hai. Aur RexRay ab maintain nahi hota, ise concept samajhne ke liye dekho.

### 7. Kubernetes ke teen sockets

Kubernetes khud container nahi chalata, network nahi banata, disk nahi lagata. Usne teen universal sockets bana diye:

- **CRI**, Container Runtime Interface: containerd, CRI-O.
- **CNI**, Container Network Interface: Flannel, Cilium, Calico.
- **CSI**, Container Storage Interface: Amazon EBS, Portworx, Dell EMC.

Runtime, Network, Storage. R, N, S. Yaad ho gaya! Note mein Docker aur Rocket bhi likhe hain; rkt project band ho chuka hai, aur Docker Engine ko aaj alag adapter chahiye.

### 8. CSI ka flow

> 🖥️ **Screen:** [18-csi-flow.gif](../images/18-csi-flow.gif)

Kubernetes driver ko phone calls karta hai, jinhe **RPC** kehte hain:

- **CreateVolume:** nayi disk banao.
- **ControllerPublishVolume:** disk ko us node se jodo jahan Pod hai.
- **NodePublishVolume:** node par mount karke Pod ko do.
- **DeleteVolume:** kaam khatam, disk hatao.

Naya storage vendor aaya? Bas ye calls samajhne wala driver likho. Kubernetes ka code chhedne ki zaroorat nahi!

## 💻 Practical / Terminal Touch

Data bachta hai ya nahi, khud test karo:

```bash
docker volume create demo
docker run --rm -v demo:/data busybox sh -c 'echo "Main zinda hoon" > /data/note.txt'
docker run --rm -v demo:/data busybox cat /data/note.txt
docker volume rm demo
```

Expected result: pehla container mar chuka hai, phir bhi doosre container mein "Main zinda hoon" dikhega. ⚠️ `volume rm` data hamesha ke liye hata deta hai.

## 🎯 Summary & Outro

Quick recap question: volume mount aur bind mount mein kya fark hai? Comment karo.

> 🎤 **Cue:** Answer: volume Docker manage karta hai, bind mount host ka koi bhi folder.

Aaj humne layers, volumes, bind mounts, drivers aur CRI-CNI-CSI cover kar liya hai.

**Container aane jaane wali cheez hai. Data nahi.**

Agle video mein Kubernetes ka storage: ephemeral vs persistent. Milte hain!
