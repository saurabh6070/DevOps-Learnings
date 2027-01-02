# 🎬 Docker Networking aur CNI ka Janam — Manuscript

> **Source:** [34-Docker-Networking-and-CNI.md](../34-Docker-Networking-and-CNI.md)
> **Pehle dekho:** [33-Linux-Networking-Fundamentals.md](33-Linux-Networking-Fundamentals.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Pichle video mein humne 20 commands likh kar do namespaces ko internet diya. Docker ye kaam ek second mein karta hai: `docker run nginx`. Bas!

Par andar wahi 20 commands hain. Aaj Docker ka parda uthayenge, aur jaanenge ki Kubernetes ne Docker ki networking ko "no thank you" kyun bola.

## 💡 Core Concept (What)

Aaj ki analogy: **hostel ke kamre**.

- **None:** kamra, na darwaza na khidki.
- **Host:** warden ke ghar mein hi reh rahe ho, uska gate aapka gate.
- **Bridge:** har kamre ka apna number, sab ek corridor se jude.

> 🖥️ **Screen:** [34-docker-network-modes.png](../images/34-docker-network-modes.png)

## 🤔 Why

- Container ka port bahar kaise khulta hai, ye roz ka sawaal hai.
- Pod networking ki jad yahi hai.
- CNI ke bina naya node `NotReady` hi rahega.

## 🧬 Variations: Teen modes

**None:** koi baat cheet nahi, na host se na doosre container se.

```bash
docker run --network=none nginx
```

**Host:** host ka network seedha use. Container port 80 par, toh host ka port 80. Port mapping ki zaroorat nahi.

```bash
docker run --network=host nginx
```

⚠️ Do nginx ek saath? Nahi! Port 80 ek hi hai, doosra fail. Isolation bhi kam.

**Bridge, default:** private network, `docker0` naam ka chauraha.

```bash
docker run --network=bridge nginx
```

`docker0` host ke liye network card, containers ke liye switch. Aur uska IP containers ka gateway. Pichle video ka `v-net-0` yaad aaya?

## 🏗️ Architecture / Deep Dive

### 1. Docker ki pipe pakdo

Container chalte hi Docker ek namespace banata hai, veth pair banata hai, ek sira bridge mein, ek container mein.

```bash
ip netns
ip link | grep master | grep docker0
ip -n b3165c10a92b link
ip -n b3165c10a92b addr
```

- Pehli: namespace ki ID.
- Doosri: host wala sira, jaise `vethbb1c343@if7`.
- Teesri: container wala sira, `eth0@if8`.
- Chauthi: container ka IP.

`if7` aur `if8`: ye numbers doosre sire ka index batate hain. Isi se jodi milti hai.

> 🎤 **Cue:** Docker apne namespaces `ip netns` se chhupata hai, toh pehli command aksar khaali aayegi. Demo ke liye ye karo:

```bash
PID=$(docker inspect -f '{{.State.Pid}}' <container-name>)
sudo nsenter -t $PID -n ip addr
```

`nsenter` matlab us process ke namespace mein ghus jao. Debugging ka superhero!

### 2. Port mapping

Bridge network ka container bahar se nahi dikhta. Toh darwaza kholo:

```bash
docker run -p 8080:80 nginx
```

Pehle **host** ka port, phir **container** ka. Bahar wala 8080, andar wala 80.

> 🖥️ **Screen:** [34-port-mapping.gif](../images/34-port-mapping.gif)

🗣️ `docker run -p 3000:5000 app`. Browser mein kaunsa port khologe? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: 3000.

Andar kya hua? Wahi DNAT! Hamara haath wala rule:

```bash
iptables -t nat -A PREROUTING -p tcp --dport 80 -j DNAT --to-destination 192.168.15.2:80
```

Aur Docker ka:

```bash
iptables -t nat -A DOCKER -p tcp --dport 8080 -j DNAT --to-destination 172.17.0.2:80
```

Fark sirf chain ka naam, `DOCKER`. Ye rule aapko khud nahi chalana, Docker likhta hai. Dekhne ke liye:

```bash
iptables -nvL -t nat
```

> 🎤 **Cue:** Note ke dono rules mein `-p tcp` nahi hai, uske bina `--dport` error deta hai. Docker ka default subnet aksar 172.17.0.0/16 hota hai.

⚠️ Security ki baat: `-p 8080:80` sab network interfaces par khulta hai, aur aksar `ufw` ko bhi bypass kar jaata hai. Sirf local chahiye toh `-p 127.0.0.1:8080:80`.

### 3. CNI kyun bana?

Docker ne apna tareeka banaya, rkt ne apna, Mesos ne apna. Sab wahi kaam: namespace, veth, IP, route. Har koi pahiya dobara bana raha tha!

Toh ek **contract** bana: **CNI, Container Network Interface**. Runtime ye karega, plugin wo karega. Charger ka USB-C samjho. Koi bhi charger, koi bhi phone.

**Runtime ke paanch kaam:**

1. Network namespace banao.
2. Pata karo kis network se judna hai.
3. Container bana toh plugin bulao.
4. Container hata toh bhi plugin bulao.
5. Config JSON mein do.

**Plugin ke chaar kaam:**

1. `ADD`, `DEL`, `CHECK` samjho.
2. Container ID aur namespace lo.
3. IP address do.
4. Result ek tay format mein lautao.

### 4. Plugins kaun kaun se?

**CNI ke saath aane wale:** Bridge, IPVLAN, MACVLAN, Windows. IP baantne ke liye: Host-Local aur DHCP.

**Third party:** Weave, Flannel, Cilium, VMware NSX, Calico, Infoblox.

Aaj naye clusters mein zyada Calico aur Cilium dikhte hain.

### 5. Twist: Docker CNI use nahi karta!

Interview ka pasandida sawaal. Docker ka apna standard hai: **CNM, Container Network Model**. Do alag bhasha.

### 6. Kubernetes ne kya kiya?

> 🖥️ **Screen:** [34-cni-flow.gif](../images/34-cni-flow.gif)

"Docker bhai, container banao, network mat dena. Wo main dekh lunga."

```bash
docker run --network=none nginx
bridge add 2e34dcf43 /var/run/2e34dcf43
```

Pehle bina network ka container, phir plugin ko bulaya: ID aur namespace ke saath `add`. Doosri command concept dikhane ke liye hai, ise terminal par mat chalao.

> 🎤 **Cue:** Aaj Kubernetes seedha containerd ya CRI-O use karta hai, Docker nahi. Runtime khud CNI plugin bulata hai. Idea wahi: runtime ghar banata hai, plugin sadak.

## 💻 Practical / Terminal Touch

```bash
docker run -d --name web -p 127.0.0.1:8080:80 nginx
curl -I http://127.0.0.1:8080
docker inspect -f '{{.NetworkSettings.IPAddress}}' web
sudo iptables -t nat -nL DOCKER        # Linux host par

docker run --rm --network=none busybox ip addr
docker rm -f web
```

Expected result: `HTTP/1.1 200 OK`. iptables mein 8080 wala DNAT rule. Aur `none` container mein sirf `lo`. Naye Docker mein IP `.NetworkSettings.Networks.bridge.IPAddress` mein milta hai. Mac ya Windows par Docker ek VM mein chalta hai, isliye wahan iptables aur `docker0` seedha nahi dikhenge.

## 🎯 Summary & Outro

Quick recap question: Docker CNI use karta hai ya CNM? Type in the chat!

> 🎤 **Cue:** Answer: CNM.

Aaj humne none, host, bridge, port mapping aur CNI ka contract cover kar liya hai.

**Achhe standards wahi hain jinke baare mein sochna hi na pade.**

Agle video mein ek Pod doosre Pod tak kaise pahunchta hai, poora safar. Milte hain!
