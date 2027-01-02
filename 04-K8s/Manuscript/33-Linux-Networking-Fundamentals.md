# 🎬 Linux Networking: Kubernetes ke Neeche ki Duniya — Manuscript

> **Source:** [33-Linux-Networking-Fundamentals.md](../33-Linux-Networking-Fundamentals.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Log kehte hain, "Kubernetes networking bohot mushkil hai." Main kehta hoon, nahi! Bas Linux ke paanch purane tools hain, aur Kubernetes unhe automatic kar deta hai.

Aaj hum khud apne haath se "container network" banayenge. Bina Docker, bina Kubernetes. Ek baar ye kar liya, toh Pod networking khilona lagegi.

## 💡 Core Concept (What)

Aaj ki analogy: **ek nayi colony basana**.

- **Network namespace:** ek ghar, apni deewarein.
- **veth pair:** do gharon ke beech ki pipe, do sire.
- **Bridge:** mohalle ka chauraha, sab raaste yahan milte hain.
- **Routing table:** signboard, kaunsa raasta kahan.
- **NAT:** colony ka main gate. Bahar sabko sirf gate ka pata dikhta hai.

## 🤔 Why

- Har Pod asal mein ek network namespace hai.
- CNI plugin yahi commands chalata hai.
- Service aur NodePort iptables jaise rules hi hain.
- Pod ping nahi kar raha? Debug yahin hoga.

⚠️ Ye sab commands root se, aur ek **test VM** mein chalao. Office server par nahi!

## 🏗️ Architecture / Deep Dive

### 1. IP forwarding: Machine ko router banao

Linux default mein doosron ki chithi aage nahi badhata. Usko bolna padta hai:

```bash
cat /proc/sys/net/ipv4/ip_forward
echo 1 > /proc/sys/net/ipv4/ip_forward
```

`0` matlab band, `1` matlab chalu. Reboot par wapas `0`! Hamesha ke liye:

```bash
echo "net.ipv4.ip_forward = 1" | sudo tee /etc/sysctl.d/k8s.conf
sudo sysctl --system
```

Har Kubernetes node par ye chalu hona zaroori hai.

### 2. `ip` command ka parivaar

```bash
ip link
ip addr
ip addr add 192.168.1.10/24 dev eth0
ip route
ip route add 192.168.1.0/24 via 192.168.2.1
```

- `ip link`: kaunse network cards hain.
- `ip addr`: unke IP.
- `ip addr add`: IP do.
- `ip route`: signboard dekho.
- `ip route add ... via`: naya signboard, "is network ke liye us gateway se jao".

⚠️ SSH se jude ho toh `eth0` ya routes mat chhedna, connection kat sakta hai.

### 3. Naam se IP: DNS

Pehle Linux ghar ki diary dekhta hai, `/etc/hosts`. Nahi mila, toh DNS server se poochta hai.

Ye order `/etc/nsswitch.conf` tay karta hai:

```text
hosts: files dns
```

Ulta karna ho toh `hosts: dns files`.

Aur `/etc/resolv.conf`? Note kehta hai isme DNS server ke records hote hain. Asal mein ye **client** par hoti hai, aur isme likha hota hai ki **kis DNS server se poochna hai**. Records DNS server ki zone files mein hote hain.

Teen records:

- **A:** naam se IPv4.
- **AAAA:** naam se IPv6.
- **CNAME:** naam ka doosra naam.

### 4. Namespace: Do ghar banao

```bash
ip netns add red
ip netns add blue
ip netns
```

Do ghar taiyaar. Ab andar aur bahar ka fark dekho:

```bash
# Host
ip link

# Red ke andar, do tareeke
ip netns exec red ip link
ip -n red link
```

Red ke andar sirf `lo`. Host ka `eth0` dikh hi nahi raha! Yahi container isolation hai.

ARP table, yaani IP se MAC address ki list:

```bash
arp -n
ip netns exec red arp
```

> 🎤 **Cue:** Note mein host ke liye `arp -s` hai. `-s` entry **set** karta hai, dekhne ke liye `arp -n` ya `ip neigh`.

Aur routes:

```bash
route
ip netns exec red route
```

Red ke andar dono khaali. Ghar bana, par sadak nahi.

### 5. Do gharon ke beech pipe: veth pair

> 🖥️ **Screen:** [33-veth-pair.png](../images/33-veth-pair.png)

```bash
# 1. Pipe banao
ip link add veth-red type veth peer name veth-blue

# 2. Ek ek sira ghar mein
ip link set veth-red netns red
ip link set veth-blue netns blue

# 3. IP do
ip -n red addr add 192.168.15.1/24 dev veth-red
ip -n blue addr add 192.168.15.2/24 dev veth-blue

# 4. Chalu karo
ip -n red link set veth-red up
ip -n blue link set veth-blue up

# 5. Ping!
ip netns exec red ping -c 3 192.168.15.2
ip netns exec red arp
```

> 🎤 **Cue:** Note mein do cheezein chhoot gayi hain, zaroor bolo. `type` ke baad `veth` shabd chahiye, warna command fail. Aur IP ke saath `/24` chahiye, warna Linux ise akela address samjhega aur ping nahi hoga.

Note wali lines comparison ke liye:

```bash
ip link add veth-red type peer name veth-blue
ip -n red addr add 192.168.15.1 dev veth-red
ip -n blue addr add 192.168.15.2 dev veth-blue
ip netns exec red ping 192.168.15.2
```

Do ghar toh jud gaye. Par 50 ghar hon toh? Har ek se har ek ki pipe? 1225 pipes! 😵

### 6. Chauraha: Linux bridge

> 🖥️ **Screen:** [33-linux-bridge.png](../images/33-linux-bridge.png)

```bash
# Chauraha banao aur chalu karo
ip link add v-net-0 type bridge
ip link set dev v-net-0 up
ip link

# Purani pipe hatao, doosra sira khud hat jayega
ip -n red link del veth-red

# Nayi pipes: ek sira ghar, ek chauraha
ip link add veth-red type veth peer name veth-red-br
ip link add veth-blue type veth peer name veth-blue-br

ip link set veth-red netns red
ip link set veth-blue netns blue

ip link set veth-red-br master v-net-0
ip link set veth-blue-br master v-net-0

# IP, phir se /24 ke saath
ip -n red addr add 192.168.15.1/24 dev veth-red
ip -n blue addr add 192.168.15.2/24 dev veth-blue

# Dono taraf up karo
ip -n red link set veth-red up
ip -n blue link set veth-blue up
ip link set veth-red-br up
ip link set veth-blue-br up
```

Aakhri do lines note mein nahi hain. Bridge wala sira band raha toh ping kabhi nahi chalega! `master` matlab "is chaurahe se jud jao".

Ab host se:

```bash
ping 192.168.15.1
```

Fail! Kyun? Host ke paas is colony mein koi pata nahi. Bridge ko IP do:

```bash
ip addr add 192.168.15.5/24 dev v-net-0
ping 192.168.15.1
```

Chal gaya! 🎉 Bridge host ke liye network card hai, aur gharon ke liye switch.

🗣️ Docker mein aisa hi ek bridge khud ban jaata hai. Naam? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: `docker0`.

### 7. Bahar ke network ka raasta

Office LAN `192.168.1.0/24` hai. Blue ko signboard do:

```bash
ip netns exec blue ip route add 192.168.1.0/24 via 192.168.15.5
```

Ab "network unreachable" nahi aata, par jawab bhi nahi aata. Kyun? Chithi pahunch gayi, par us par lautne ka pata `192.168.15.2` hai. LAN wale ko ye colony pata hi nahi!

(Note mein test IP `192.168.15.3` likha hai, LAN test ke liye `192.168.1.x` wala asli IP use karo.)

### 8. NAT: Main gate ka pata

> 🖥️ **Screen:** [33-nat-masquerade.gif](../images/33-nat-masquerade.gif)

```bash
iptables -t nat -A POSTROUTING -s 192.168.15.0/24 -j MASQUERADE
```

Host har chithi par apna pata likh deta hai, aur yaad rakhta hai kiski thi. Jawab aaya, sahi ghar tak pahunchaya. Aapke ghar ka WiFi router bhi yahi karta hai!

Ab internet:

```bash
ip netns exec blue ping 8.8.8.8
ip netns exec blue route
```

Fail, kyunki 8.8.8.8 ka signboard nahi hai. Default route do:

```bash
ip netns exec blue ip route add default via 192.168.15.5
ip netns exec blue ping -c 3 8.8.8.8
```

> 🎤 **Cue:** Note mein `route add default via` hai, wo do alag commands ka mix hai. Sahi: `ip route add default via ...`, ya purana `route add default gw ...`. Docker installed ho aur ping phir bhi na chale, toh iptables FORWARD policy check karo.

Default route matlab: "jiska pata nahi, use is gate se bhejo."

### 9. Bahar se andar: Port forwarding

Red ya blue mein web server chal raha hai. Internet se kaise aayein?

```bash
iptables -t nat -A PREROUTING -p tcp --dport 80 -j DNAT --to-destination 192.168.15.2:80
```

Host ke port 80 par aaye, toh `192.168.15.2:80` par bhej do. `-p tcp` zaroori hai, note mein ye chhoot gaya hai:

```text
iptables -t nat -A PREROUTING --dport 80 --to-destination 192.168.15.2:80 -j DNAT
```

Masquerade jaate waqt **source** badalta hai. DNAT aate waqt **destination**. NodePort yahi hai!

### 10. Kubernetes se rishta

> 🖥️ **Screen:** mapping table badi karke

- IP forwarding: node Pods ka traffic aage badhata hai.
- Namespace: har **Pod** ka apna.
- veth pair: Pod se node tak.
- Bridge: CNI ka `cni0`.
- NAT: Pod internet par kaise jaata hai.
- DNAT: Service aur NodePort.

Dekha? Aapne aadha CNI plugin haath se likh diya!

## 💻 Practical / Terminal Touch

Test VM mein upar ke sections 4, 6 aur 8 chalao, phir ye check:

```bash
ip netns exec red ping -c 2 192.168.15.2
ip netns exec red ip route
bridge link
```

Expected result: ping ka jawab, aur `bridge link` mein `veth-red-br` aur `veth-blue-br`.

Safai zaroori hai:

```bash
ip netns del red
ip netns del blue
ip link del v-net-0
iptables -t nat -D POSTROUTING -s 192.168.15.0/24 -j MASQUERADE
```

Port forwarding rule lagaya tha toh use bhi `-A` ki jagah `-D` se hatao.

## 🎯 Summary & Outro

Quick recap question: do se zyada namespaces jodne ke liye kya chahiye? Type in the chat!

> 🎤 **Cue:** Answer: bridge.

Aaj humne forwarding, namespaces, veth, bridge, NAT aur port forwarding cover kar liya hai.

**Jaadu tab tak jaadu hai, jab tak aapne use khud na bana liya ho.**

Agle video mein dekhenge Docker yahi sab kaise karta hai, aur CNI kahan se aaya. Milte hain!
