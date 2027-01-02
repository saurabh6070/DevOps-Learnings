# 🌐 Docker Networking

## 1. 🌐 Docker Networking

Docker networking allows containers to communicate with each other, the host, and the outside world.

### 1.1 Default Network Drivers

| Driver | Description | Use Case |
|--------|-------------|---------|
| `bridge` | Default. Creates isolated network; NAT for external access | Single host, most apps |
| `host` | Container shares host's network stack; no isolation | High-performance networking |
| `none` | No networking — completely isolated | Batch jobs, security testing |
| `overlay` | Multi-host networking for Docker Swarm | Distributed/multi-host apps |
| `macvlan` | Container gets its own MAC/IP on physical network | Legacy apps, direct LAN access |

### 1.2 Network Commands

```bash
# List networks:
docker network ls

# Create a custom network:
docker network create mynetwork
docker network create --driver bridge --subnet 172.20.0.0/16 mynetwork

# Inspect a network:
docker network inspect mynetwork

# Connect/disconnect container from network:
docker network connect mynetwork webserver
docker network disconnect mynetwork webserver

# Remove a network:
docker network rm mynetwork

# Remove all unused networks:
docker network prune
```

### 1.3 🌉 Default Bridge Network (`docker0`) — Deep Dive

Docker automatically creates the **`docker0`** bridge network during installation. All containers that don't specify a network are attached to it by default.

**Check the docker0 interface on your host:**

```bash
ip addr show
# Look for: docker0: inet 172.17.0.1/16
# docker0 is the virtual bridge interface on the host

docker network ls
# Shows: bridge, host, none (default networks)

docker inspect bridge | grep Subnet
# Output: "Subnet": "172.17.0.0/16"
```

**Communication flows on the default bridge:**

```
Container → Internet:
  Container A (172.17.0.2) → docker0 (172.17.0.1) → eth0 → Internet

Container A → Container B (same bridge):
  Container A (172.17.0.2) → docker0 → Container B (172.17.0.3)
```

**Running containers on the default bridge:**

```bash
# Start two containers on the default bridge:
docker run -td --name contA alpine
docker run -td --name contB alpine

# Check contA's IP:
docker attach contA
ip addr show eth0   # Likely: 172.17.0.2
# Detach: Ctrl + P + Q

# Check contB's IP:
docker attach contB
ip addr show eth0   # Likely: 172.17.0.3

# ❌ Ping contB from contA by NAME fails:
ping contB
# ping: bad address 'contB' — DNS is NOT supported on the default bridge!

# ✅ Ping by IP works:
ping 172.17.0.3
```

> ⚠️ **Limitation of default bridge:** Containers **cannot resolve each other by name**. You must use IP addresses — which can change between restarts.

### 1.4 🔗 User-Defined Bridge Network — DNS Support

Custom bridge networks solve the DNS problem. Containers on the same user-defined network can **communicate by container name**.

```bash
# Create a user-defined bridge network:
docker network create my-bridge

# Inspect the new network:
docker network inspect my-bridge
# Shows subnet, gateway, and connected containers

# Run containers on the custom network:
docker run -td --name contA --network my-bridge alpine
docker run -td --name contB --network my-bridge alpine

# ✅ Now ping by NAME works!
docker attach contA
ping contB      # ✅ Works! Docker's built-in DNS resolves container names
# Detach: Ctrl + P + Q
```

**Why user-defined bridges are better:**

| Feature | Default Bridge | User-Defined Bridge |
|---------|:--------------:|:------------------:|
| DNS / name resolution | ❌ No | ✅ Yes |
| Container isolation | Shared with all | ✅ Network-scoped |
| Connect/disconnect live | ❌ No | ✅ Yes |
| Custom subnet/gateway | ❌ No | ✅ Yes |

### 1.5 Container Communication

```bash
# Containers on the SAME custom network can communicate by name:
docker network create app-network

docker run -d --name database --network app-network mysql:8.0
docker run -d --name webserver --network app-network myapp

# webserver can now reach database by hostname "database":
# mysql -h database -u root -p
```

### 1.6 Network Architecture Diagram

```
┌──────────────────────────────────────────────────────┐
│                    Docker Host                       │
│                                                      │
│  ┌──────────────────────────────────────────────┐   │
│  │           bridge network (docker0)           │   │
│  │                                              │   │
│  │  ┌────────────┐         ┌────────────┐       │   │
│  │  │ Container1 │         │ Container2 │       │   │
│  │  │ 172.17.0.2 │         │ 172.17.0.3 │       │   │
│  │  └────────────┘         └────────────┘       │   │
│  └──────────────────────────────────────────────┘   │
│                      ↕ NAT                           │
│               Host: 192.168.1.100                    │
└──────────────────────────────────────────────────────┘
                         ↕
                   External Network
```

---

> 🔗 **Section numbers below:** from here on, "Section N" uses the numbering of the original networking note. Sections 1 to 9 are in [lesson 07](07-Linux-Networking-Fundamentals.md) under the same numbers. Sections 10 to 14 are sections 2 to 6 of this lesson.

## 🐳 2. Docker Container Networking Modes

When running a container, you choose one of the following networking modes:

### 🚫 None
The container is not attached to any network at all.
- ❌ Cannot communicate with the host
- ❌ Cannot communicate with other containers

### 🖥️ Host
The container shares the **host's network stack** directly.
- ✅ A service on container port 80 is exposed on the host's IP with **no port-forwarding needed**
- ⚠️ **Limitation:** Two containers of the same type (both listening on port 80) **cannot** run simultaneously on the same host, since they'd conflict on the same port

### 🌉 Bridge (default)
Docker creates an **internal private network** that the Docker host and all containers attach to.

- Docker calls this network the **"bridge"** network
- On the host, this appears in `ip a` as an interface named **`docker0`**
- `docker0` acts like:
  - An **interface** to the Docker host
  - A **switch** for all containers/namespaces on that host
- The IP assigned to `docker0` becomes the **gateway** for the bridge network

---

## 🔍 3. How Docker Implements Bridge Networking Internally

Every time a container is created, Docker automatically creates a **network namespace** for it — exactly like the manual `ip netns add` steps covered earlier.

### Inspecting Docker's Auto-Created Networking

```bash
# List namespaces → shows the container's auto-generated NS
ip netns
# Output: b3165c10a92b

# Find the host-side end of the veth pair attached to docker0
ip link | grep master | grep docker0
# Output: vethbb1c343@if7

# Find the container-side end of the veth pair
ip -n b3165c10a92b link
# Output: eth0@if8

# Check the container's assigned IP
ip -n b3165c10a92b addr
```

> 🔗 **How the pair connects:** `if7` and `if8` are two ends of the **same veth pair** — `if7` lives on the Docker host side (attached to `docker0`), and `if8` lives inside the container as `eth0`. This is precisely the veth-pair + bridge pattern from Section 7, just automated by Docker.

---

## 🌉 4. Default Bridge Network (`docker0`) in Practice

Section 10 introduced the **bridge** mode conceptually. Now let's see the default bridge — `docker0` — in action, and revisit it through the **namespace lens** from Sections 5–7: `docker0` is just a **Linux bridge**, and every container attached to it is just a **network namespace** connected via a **veth pair**, exactly as you built manually.

### 🔄 Communication Flows

- **Container → Internet:**

  ```
  Container A → docker0 → eth0 → Internet
  ```
  (This is the same MASQUERADE/NAT path from Section 8 — `docker0` plays the role of your `v-net-0` bridge, and Docker adds the NAT rule automatically.)

- **Container A → Container B (same bridge):**

  ```
  Container A → docker0 → Container B
  ```
  (Identical to the veth-pair-via-bridge flow from Section 7 — traffic never has to leave the host.)

### 🔍 Inspecting the Default Bridge

```bash
ip addr show                        # Check docker0 (e.g., 172.17.0.1)
docker network ls                   # Shows default networks
docker inspect bridge | grep Subnet
```

> 💡 `docker0`'s IP (e.g. `172.17.0.1`) is the **gateway** for the bridge network — same role as the `192.168.15.5/24` IP you assigned to `v-net-0` in Section 7, Step 5.

### 🚀 Running Containers on the Default Bridge

```bash
docker run -td --name contA alpine
docker run -td --name contB alpine

docker attach contA        # Check IP: likely 172.17.0.2
# Detach without stopping the container: Ctrl + P, then Ctrl + Q

docker attach contB        # Check IP: likely 172.17.0.3
```

### ❌ Known Limitation: No DNS on the Default Bridge

```bash
# Inside contA:
ping contB
```

This **fails** — the default `docker0` bridge network does **not support automatic DNS resolution** between containers by name. Containers can only reach each other by **IP address**, not by container name.

> ⚠️ This is exactly why the default bridge is rarely used in real deployments — and why Kubernetes relies on **CoreDNS** + Services instead of manual IP tracking. It's also why Docker introduced **user-defined bridge networks**, covered next.

---

## 🛠️ 5. User-Defined Bridge Networks

Custom (user-defined) bridge networks solve the default bridge's biggest weakness: they provide **built-in DNS resolution** by container name, plus **better isolation** between groups of containers.

| Feature | Default Bridge (`docker0`) | User-Defined Bridge |
|---|---|---|
| 🌉 Bridge type | Auto-created, single shared bridge | You create it, one per application/stack |
| 🔎 DNS by container name | ❌ Not supported | ✅ Supported out of the box |
| 🔒 Isolation | All containers share one flat network | Only containers on the same custom network can reach each other by default |
| 🧩 Underlying mechanism | Linux bridge + veth pairs (Sections 6 & 7) | Same Linux bridge + veth pair mechanism, just a **separate bridge interface** per network |

### 🛠️ Create and Inspect a Custom Bridge Network

```bash
# Create a new user-defined bridge network
docker network create my-bridge

# Inspect it — shows subnet, gateway, and connected containers
docker network inspect my-bridge
```

> 💡 **Under the hood:** `docker network create` does exactly what you did manually in Section 7 — it runs the equivalent of `ip link add <name> type bridge` and gives it its own gateway IP. Any container you attach with `docker run --network my-bridge ...` gets its own namespace + veth pair, connected to this new bridge — resolvable by container name via Docker's embedded DNS server.

---

## 🔁 6. Docker Port Mapping / Port Forwarding

If a container exposes a service on port 80, that service can be published to the **outside world on any host port** (e.g., `8080`) using **port mapping**.

Any traffic hitting the host on port `8080` gets forwarded to port `80` inside the container — using the exact same DNAT mechanism we configured manually in Section 9.

### ✋ Manual command (what we did ourselves):

```bash
iptables -t nat -A PREROUTING --dport 80 --to-destination 192.168.15.2:80 -j DNAT
```

### 🤖 Equivalent command Docker runs internally:

```bash
iptables -t nat -A DOCKER --dport 8080 --to-destination 192.168.15.2:80 -j DNAT
```

### 🔎 Viewing All Docker-Created NAT Rules

```bash
iptables -nvL -t nat
```

---

## ✅ Key Takeaways for Kubernetes Networking

- 🧩 **Pods = Network Namespaces.** Every Kubernetes Pod gets its own network namespace, just like `ip netns add`.
- 🌉 **CNI plugins = automated bridges + veth pairs.** What Flannel/Calico/Weave do under the hood is exactly Sections 6, 7, 11 & 12, automated across every node.
- 🔁 **kube-proxy = iptables/IPVS rules.** Service routing in Kubernetes is built on the same DNAT/MASQUERADE concepts from Sections 8 & 9.
- 🐳 **Docker's `docker0` bridge model** is the direct ancestor of how the Kubernetes Pod network operates on a single node.
- 📛 **CoreDNS solves the same gap as user-defined bridge networks.** Just as a custom Docker bridge (Section 13) gives you DNS-by-name instead of tracking raw IPs, Kubernetes' CoreDNS gives every Pod/Service a resolvable name instead of relying on ever-changing Pod IPs.

> 🎯 Master these Linux fundamentals first — once they're second nature, Kubernetes networking concepts (Pod-to-Pod communication, Services, CNI) will feel like a natural extension rather than new magic.
