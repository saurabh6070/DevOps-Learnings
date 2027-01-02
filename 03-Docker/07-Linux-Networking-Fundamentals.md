# 🌐 Linux Networking Fundamentals (Pre-requisite for Kubernetes Networking)

> 📘 **Why this topic matters:** Kubernetes networking is built entirely on top of core Linux networking primitives — IP forwarding, network namespaces, virtual Ethernet pairs, Linux bridges, and iptables NAT rules. Before you can understand how Pods talk to each other, or how a Service routes traffic, you need to understand how plain Linux does it first. This is exactly what CNI plugins (Flannel, Calico, Weave, etc.) automate under the hood.

---

## 🔀 1. IP Forwarding

IP forwarding controls whether a Linux machine is allowed to **forward packets** from one network interface to another — essentially turning the machine into a router.

- 📍 **Config file (kernel parameter):** `/proc/sys/net/ipv4/ip_forward`
- 🔴 **Default value:** `0` (forwarding disabled)
- 🟢 **To enable forwarding:**

```bash
echo 1 > /proc/sys/net/ipv4/ip_forward
```

> ⚠️ **Note:** This setting is critical in Kubernetes — every node must be able to forward traffic between the Pod network and other interfaces, which is why `net.ipv4.ip_forward=1` is a standard requirement on all K8s nodes.

---

## 🛠️ 2. Basic Networking Commands

These are the fundamental `ip` command building blocks used throughout Linux and container networking.

| Command | Purpose |
|---|---|
| `ip link` | List all network interfaces on the host |
| `ip addr` | Show IP addresses assigned to interfaces |
| `ip addr add 192.168.1.10/24 dev eth0` | Assign an IP address to an interface |
| `ip route` | Display the host's routing table |
| `ip route add 192.168.1.0/24 via 192.168.2.1` | Add a static route via a gateway |

---

## 🧭 3. DNS Resolution

When a system needs to resolve a domain name, it follows a defined **lookup order**:

1. 🗂️ First, it checks the local hosts file: **`/etc/hosts`**
2. 🌍 If not found there, it queries the **configured DNS server**

### 🔧 Changing the Lookup Order

This order is **not fixed** — it's configurable via:

📍 **`/etc/nsswitch.conf`**

```
# Default (checks local file first, then DNS)
hosts: files dns

# Reversed (checks DNS first, then local file)
hosts: dns files
```

### 📡 DNS Server Configuration

The actual DNS server addresses that the system queries are stored in:

📍 **`/etc/resolv.conf`**

---

## 📋 4. DNS Record Types

| Record | Description |
|---|---|
| 🅰️ **A-Record** | Maps a domain name to an **IPv4** address |
| 🔷 **AAAA-Record** | Maps a domain name to an **IPv6** address |
| 🔗 **CNAME** | An **alias** for another domain name |

---

## 📦 5. Network Namespaces

A **Network Namespace (NS)** provides an isolated network stack — its own interfaces, routing table, and ARP table — separate from the host and from other namespaces. This is the core Linux primitive that containers (and Kubernetes Pods) are built on.

### ➕ Creating Namespaces

```bash
ip netns add red
ip netns add blue
```

### 📃 Listing Namespaces

```bash
ip netns
```

### 🔌 Viewing Interfaces: Host vs Namespace

```bash
# Host interfaces
ip link

# Interfaces inside a namespace (two equivalent syntaxes)
ip netns exec red ip link
ip -n red link
```

> 💡 **Key behavior:** Interfaces inside a new namespace are completely isolated — the host's IPs are **not visible**. Only the **loopback interface** is present by default. This same isolation applies to containers.

### 🗺️ ARP Tables: Host vs Namespace

```bash
# Host ARP table → shows entries
arp -s

# Namespace ARP table → empty (isolated)
ip netns exec red arp
```

### 🛣️ Routing Tables: Host vs Namespace

```bash
# Host routing table → shows entries
route

# Namespace routing table → empty (isolated)
ip netns exec red route
```

---

## 🔗 6. Connecting Two Namespaces with a Virtual Cable (veth pair)

To let two namespaces talk directly to each other, you create a **veth (virtual Ethernet) pair** — think of it as a virtual patch cable with two ends.

### Step 1 — Create the veth pair and attach each end to a namespace

```bash
ip link add veth-red type peer name veth-blue
ip link set veth-red netns red
ip link set veth-blue netns blue
```

### Step 2 — Assign IP addresses to each end

```bash
ip -n red addr add 192.168.15.1 dev veth-red
ip -n blue addr add 192.168.15.2 dev veth-blue
```

### Step 3 — Bring both ends of the link up

```bash
ip -n red link set veth-red up
ip -n blue link set veth-blue up
```

### Step 4 — Test connectivity

```bash
ip netns exec red ping 192.168.15.2
```

### Step 5 — Verify ARP entries

```bash
ip netns exec red arp
```

> ⚠️ **Limitation:** A veth pair only connects **two** namespaces. To connect **three or more**, you need a virtual switch — see the next section.

---

## 🔀 7. Connecting Multiple Namespaces with a Virtual Switch (Linux Bridge)

When more than two namespaces need to communicate, a single veth pair per connection doesn't scale. Instead, create a **Linux bridge** — a virtual switch that all namespaces plug into.

### Step 1 — Create the bridge (on the host)

```bash
ip link add v-net-0 type bridge
```

### Step 2 — Bring the bridge up

```bash
ip link set dev v-net-0 up
```

### Step 3 — Verify bridge status

```bash
ip link
```

### Step 4 — Attach each namespace to the bridge

First remove the old direct veth link (deleting one end auto-deletes the other):

```bash
ip -n red link del veth-red
```

Then create new veth pairs — one end goes into the namespace, the other attaches to the bridge:

```bash
ip link add veth-red type veth peer name veth-red-br
ip link add veth-blue type veth peer name veth-blue-br

ip link set veth-red netns red
ip link set veth-red-br master v-net-0

ip link set veth-blue netns blue
ip link set veth-blue-br master v-net-0
```

Assign IPs and bring the namespace-side interfaces up:

```bash
ip -n red addr add 192.168.15.1 dev veth-red
ip -n blue addr add 192.168.15.2 dev veth-blue

ip -n red link set veth-red up
ip -n blue link set veth-blue up
```

### Step 5 — Give the bridge itself an IP (so the host can reach the namespaces)

```bash
ping 192.168.15.1      # ❌ fails — bridge has no IP yet

ip addr add 192.168.15.5/24 dev v-net-0

ping 192.168.15.1      # ✅ works now
```

> 💡 Once assigned, `192.168.15.5/24` (the bridge IP) becomes visible in the host's `ip link` output — along with any other IPs in the same subnet.

### Step 6 — Route between subnets via the bridge

```bash
ip netns exec blue ip route add 192.168.1.0/24 via 192.168.15.5

ping 192.168.15.3   # host is unreachable but no longer shows "unreachable" error
```

---

## 🌍 8. NAT & Internet Access for Namespaces

To let namespace traffic reach **external networks** (like the internet), the outside world needs to see traffic as coming from the **host**, not from an internal namespace IP. This requires **NAT (masquerading)**.

### 🔒 Enable NAT on the Host

```bash
iptables -t nat -A POSTROUTING -s 192.168.15.0/24 -j MASQUERADE
```

### 🌐 Connect a Namespace to the Internet (e.g., 8.8.8.8)

```bash
ip netns exec blue ping 8.8.8.8            # ❌ fails initially

ip netns exec blue route                  # inspect current routes

ip netns exec blue route add default via 192.168.15.5   # set default gateway

ip netns exec blue ping 8.8.8.8            # ✅ works now
```

---

## 🚪 9. Port Forwarding into a Namespace

To let **external/internet traffic reach a service running inside a namespace** (e.g., on port 80), configure **DNAT (Destination NAT)** / port forwarding on the host:

```bash
iptables -t nat -A PREROUTING --dport 80 --to-destination 192.168.15.2:80 -j DNAT
```

This tells the host: *"Any incoming traffic on port 80 should be redirected to `192.168.15.2:80` inside the namespace."*

---

## ⚡ 10. Quick Reference: Key Commands

| Task | Command |
|---|---|
| 🔀 Enable IP forwarding | `echo 1 > /proc/sys/net/ipv4/ip_forward` |
| ➕ Create namespace | `ip netns add <name>` |
| 📃 List namespaces | `ip netns` |
| 🔌 Run command inside namespace | `ip netns exec <name> <cmd>` or `ip -n <name> <cmd>` |
| 🔗 Create veth pair | `ip link add <veth1> type peer name <veth2>` |
| 🌉 Create bridge | `ip link add <name> type bridge` |
| 🧷 Attach interface to bridge | `ip link set <iface> master <bridge>` |
| 🌍 Enable NAT (outbound) | `iptables -t nat -A POSTROUTING -s <subnet> -j MASQUERADE` |
| 🚪 Port forward (inbound) | `iptables -t nat -A PREROUTING --dport <port> --to-destination <ip:port> -j DNAT` |
| 🗺️ View DNS lookup order | `/etc/nsswitch.conf` |
| 📡 View configured DNS servers | `/etc/resolv.conf` |
| 🐳 List Docker networks | `docker network ls` |
| 🔎 Inspect a Docker network | `docker network inspect <name>` |
| 🛠️ Create user-defined bridge | `docker network create <name>` |
| 📎 Run container on a network | `docker run --network <name> ...` |

---
