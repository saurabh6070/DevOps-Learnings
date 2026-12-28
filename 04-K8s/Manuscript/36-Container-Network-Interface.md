# 🎬 CNI Node par Kaise Dikhta Hai: Jasoosi Episode — Manuscript

> **Source:** [36-Container-Network-Interface.md](../36-Container-Network-Interface.md)
> **Pehle dekho:** [34-Docker-Networking-and-CNI.md](34-Docker-Networking-and-CNI.md): CNI kya hai aur Docker ka CNM

## 🎬 Hook

Hey everyone! Welcome to my channel. CID mein ACP Pradyuman kehte hain, "Daya, kuch toh gadbad hai!" Cluster mein Pods `ContainerCreating` mein atke hain, aur humein pata karna hai ki network ka mujrim kaun hai.

Aaj hum jasoos hain. Node par jaakar sabooth dhoondenge: kaunsa CNI, kaunsi range, kaunsa port, kaunsa raasta.

## 💡 Core Concept (What)

**CNI** ek contract hai runtime aur network plugin ke beech. Khud kuch nahi karta, sirf rules batata hai.

Jasoosi ki analogy: contract **FIR ka format** hai. Runtime FIR likhta hai, plugin jaanch karke kaam poora karta hai. Format same, isliye koi bhi officer kaam kar sakta hai.

> 🖥️ **Screen:** [36-cni-responsibilities.png](../images/36-cni-responsibilities.png)

- **Runtime:** namespace banaye, network pehchaane, plugin ko add aur delete par bulaye, JSON config de.
- **Plugin:** `ADD`, `DEL`, `CHECK` samjhe, container ID aur namespace le, IP de, result lautaye.

## 🤔 Why

- Naya cluster `NotReady`? Aksar CNI nahi laga.
- Pod ko IP nahi mila? Config yahin hai.
- CKA mein "kaunsa CNI laga hai" pakka sawaal.

Teen kanoon jo har plugin ko nibhane hain: har Pod ka apna IP, same node par baat, aur alag node par bhi **bina NAT** ke baat.

## 🧬 Variations: Plugins

- **Built-in:** Bridge, IPVLAN, MACVLAN, Windows. IP ke liye Host-Local, DHCP.
- **Third-party:** Weave, Flannel, Cilium, VMware NSX, Calico, Infoblox.

Docker? Wo CNM bolta hai, CNI nahi. Isliye Kubernetes pehle bina network ka container banwata tha, `docker run --network=none nginx`, phir plugin ko `bridge add <container-id> /var/run/<container-id>` jaisa bulata tha. 34 mein detail hai.

## 🏗️ Architecture / Deep Dive

### 1. Plugin ko kaun bulata hai?

> 🖥️ **Screen:** [36-kubelet-cni-invoke.gif](../images/36-kubelet-cni-invoke.gif)

Do folder yaad rakho:

- **`/etc/cni/net.d`**: config. "Kaunsa plugin?"
- **`/opt/cni/bin`**: programs. "Plugin khud."

Config mein `type: bridge` likha hai, toh `/opt/cni/bin/bridge` chalega. Simple!

Kai config files hain? **Alphabetical order mein pehli** jeetegi. Isliye naam `10-` se shuru hota hai.

Purane clusters mein ye kubelet ke flags the:

```bash
--network-plugin=cni
--cni-bin-dir=/opt/cni/bin
--cni-conf-dir=/etc/cni/net.d
```

> 🎤 **Cue:** Ye flags Kubernetes 1.24 mein hat chuke hain. Ab containerd ya CRI-O ye folders padhta hai aur plugin bulata hai, kubelet nahi. Note mein ek jagah `--cni-bin-dir=/etc/cni/bin` likha hai; common path `/opt/cni/bin` hai.

Plugin ko bulana kuch aisa hota hai:

```bash
./net-script.sh add container-name namespace
```

Purane cluster mein flags check karne ke liye:

```bash
ps -aux | grep -i kubelet
```

### 2. Sabooth number 1: Programs

```bash
ls /opt/cni/bin
```

bridge, dhcp, flannel, host-local, loopback, portmap, weave-net... Dhyan do, ye sab **maujood** hain, sab **use** nahi ho rahe.

### 3. Sabooth number 2: Config

```bash
ls /etc/cni/net.d
cat /etc/cni/net.d/10-bridge.conf
```

```json
{
    "cniVersion": "0.2.0",
    "name": "mynet",
    "type": "bridge",
    "bridge": "cni0",
    "isGateway": true,
    "ipMasq": true,
    "ipam": {
        "type": "host-local",
        "subnet": "10.22.0.0/16",
        "routes": [
            { "dst": "0.0.0.0/0" }
        ]
    }
}
```

- `type`: kaunsa plugin.
- `bridge`: chaurahe ka naam, `cni0`.
- `isGateway`: bridge ko IP do, gateway banao.
- `ipMasq`: bahar jaate waqt NAT karo.
- `ipam`: IP kaun baantega, kis range se.

Note mein `"isMasq": "true"` hai. Sahi naam `ipMasq` hai, aur `true` bina quotes ke.

### 4. Sabooth number 3: Node ka IP aur bridge

```bash
kubectl get no -o wide
ip address show eth0
ip address show type bridge
```

Pehle `INTERNAL-IP` dekho. Phir kaunse interface par hai, aur MAC address. Interface ka naam `ens5` jaisa kuch bhi ho sakta hai, `ip a` se dhoondo. Teesri command sirf bridges dikhati hai, `cni0`, aksar `.1` par khatam hone wala IP.

Bridge nahi mila? Ghabrao mat. Calico aur Cilium aksar `cni0` banate hi nahi.

### 5. Sabooth number 4: Control plane ke ports

```bash
netstat -npl | grep -i scheduler
netstat -npl | grep -i etcd
```

Scheduler `10259`. etcd `2379` clients ke liye aur `2381` metrics ke liye. Members ke beech `2380` bhi. Process ka naam dekhne ke liye `sudo` lagao. `netstat` nahi hai? `ss -plnt`.

🗣️ etcd ke 2379 aur 2380 mein kya fark hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: 2379 client, yaani API server ke liye. 2380 etcd members ke beech.

### 6. Sabooth number 5: Pod ka default gateway

```bash
ls /etc/cni/net.d/
kubectl get pods -n kube-system | grep -i weave
kubectl describe pod weave-net-qbfu43 -n kube-system | grep -i IPALLOC_RANGE
```

Pehle CNI pata karo. Phir uske Pod se IP range. Pod ka naam aapke yahan alag hoga. Ab worker node par:

```bash
route -n
```

Jis line ka destination us range se match kare, uska gateway dekho. Case solved!

### 7. Sabooth number 6: Service aur Pod ranges

**Service range:**

```bash
cat /etc/kubernetes/manifests/kube-apiserver.yaml | grep ip-range
```

`--service-cluster-ip-range=10.96.0.0/12`.

**kube-proxy ka mode:**

```bash
kubectl logs kube-proxy-bqzvv -n kube-system
```

"Using iptables proxy" dhoondo.

**Pod range, kube-proxy ke hisaab se:**

```bash
kubectl get pods -n kube-system | grep -i kube-proxy
kubectl describe pod kube-proxy-bwtfb -n kube-system
kubectl get cm -n kube-system
kubectl describe cm kube-proxy -n kube-system | grep -i clusterCIDR
```

`describe pod` se pata chala ki config `/var/lib/kube-proxy/config.conf` se aati hai, jo ek ConfigMap hai. Usme `clusterCIDR`, jaise `10.240.0.0/16`.

⚠️ CNI ki range aur ye range **match** honi chahiye. Nahi hui, toh ajeeb ajeeb problems, aur ghanton ka sirdard.

### 8. Weave Net: Purana case file

> 🖥️ **Screen:** [37-weave-cross-node.gif](../images/37-weave-cross-node.gif)

Har node par ek Weave agent. Agents aapas mein jaankari baantte hain. Node 1 ka agent packet ko lifafe mein daalta hai, Node 2 ka kholta hai. Default range `10.32.0.0/12`, har node ko uska hissa.

Install karne ke do tareeke note mein hain:

```bash
kubectl apply -f "https://cloud.weave.works/k8s/net?k8s-version=$(kubectl version | base64 | tr -d '\n')"
```

```bash
wget https://github.com/weaveworks/weave/releases/download/v2.8.1/weave-daemonset-k8s.yaml
ls
```

> 🎤 **Cue:** Weaveworks company 2024 mein band ho gayi. Pehla URL ab kaam nahi karta, aur project maintain nahi hota. Naye cluster mein Calico ya Cilium lo. Ye purane clusters samajhne ke liye hai.

Range badalni ho toh downloaded file mein `weave` container ke env mein:

```yaml
containers:
  - name: weave
    command:
      - /home/weave/launch.sh
    env:
      - name: IPALLOC_RANGE
        value: 10.240.0.0/16
```

`clusterCIDR` wali value yahan. Match!

## 💻 Practical / Terminal Touch

Minikube par jasoosi:

```bash
minikube ssh
sudo ls /etc/cni/net.d
sudo ls /opt/cni/bin
ip address show type bridge
ip route
exit

kubectl get pods -A -o wide
```

Expected result: ek config file, dher saare programs, aur bridge ka IP. Docker driver par `kindnet` ya `bridge` config dikhna normal hai. Kaam ye hai: `type` field dhoondo aur batao aapka CNI kaunsa hai!

## 🎯 Summary & Outro

Quick recap question: cluster ne kaunsa CNI chuna, ye kis folder se pata chalega? Type in the chat!

> 🎤 **Cue:** Answer: `/etc/cni/net.d`.

Aaj humne CNI config, binaries, bridge, ports aur IP ranges ki jaanch cover kar liya hai.

**Achha engineer guess nahi karta, sabooth dhoondta hai.**

Agle video mein Weave Net thoda aur andar se, aur doosre plugins se muqabla. Milte hain!
