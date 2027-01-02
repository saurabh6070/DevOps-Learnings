# 🐳 Docker — Complete Notes (Beginner to Advanced)

> 🚀 A comprehensive guide to Docker — covering virtualization fundamentals, containerization, Docker architecture, images, containers, networking, volumes, Docker Compose, and production best practices.

---

## 1. 🖥️ Introduction to Virtualization

**Virtualization** is the process of creating virtual instances of computing resources — servers, operating systems, storage, or networks. It is the foundation of modern cloud computing and IT infrastructure.

When implementing virtualization, three key factors must be considered:

| Factor | Description |
|--------|-------------|
| 💰 **Cost Efficiency** | Share physical hardware across multiple virtual machines to reduce hardware costs |
| 🔐 **Security** | Isolated environments limit the blast radius of security breaches |
| ⚙️ **Resource Allocation** | Hypervisors distribute CPU, RAM, and storage efficiently among VMs |

### 1.1 🔐 Security in Virtualization

Virtual machines operate in **isolated environments** and do not have direct access to the host system. This isolation is enforced by the **hypervisor**, which acts as a security boundary between the host and the VMs — giving VMs a security level comparable to dedicated physical servers.

### 1.2 ⚙️ Resource Allocation

Hypervisors manage and allocate physical hardware resources — CPU, memory, disk, and network — to each virtual machine. This ensures:
- Efficient hardware utilization
- Performance isolation between VMs
- No single VM can starve others of resources

### 1.3 🧱 Types of Hypervisor-Based Virtualization

#### Type 1 — Bare-Metal Hypervisor

```
Physical Hardware
      ↓
  Hypervisor          ← Runs DIRECTLY on hardware
      ↓
Virtual Machines
```

- Runs directly on physical hardware — no underlying OS
- High performance and security
- Used in enterprise environments
- **Examples:** VMware ESXi, Microsoft Hyper-V, Xen

#### Type 2 — Hosted Hypervisor

```
Physical Hardware
      ↓
Host Operating System
      ↓
  Hypervisor          ← Runs ON TOP of host OS
      ↓
Virtual Machines
```

- Runs on top of an existing operating system
- Easier to set up; used for development and testing
- Preferred by many cloud providers for flexibility
- **Examples:** VirtualBox, VMware Workstation, KVM

### 1.4 ⚠️ Challenges in Virtual Machine Deployment

| Challenge | Description |
|-----------|-------------|
| 🐘 **OS Overhead** | Each VM needs its own OS → higher licensing, patching, and maintenance cost |
| ⚙️ **Resource Management** | Efficient allocation is critical to avoid bottlenecks |
| 🐢 **Slow Boot Times** | VMs take minutes to boot compared to seconds for containers |
| 🗑️ **Bloated OS** | Guest OS includes many binaries and services the application doesn't need |
| 💰 **Cost** | More OS instances = more cost at scale |

### 1.5 ✅ Benefits of Virtualization

- **Scalability** — Resources scale up or down based on demand
- **Security** — Strong isolation between virtual environments
- **Hardware utilization** — Multiple workloads on a single physical machine
- **Disaster recovery** — VMs can be snapshotted, cloned, and migrated

### 1.6 🧠 Role of the Operating System

```
Applications
     ↓
Operating System     ← Bridge between apps and hardware
     ↓
Hardware
```

The OS manages hardware resources and provides the necessary environment for applications to run. This is the layer that containers share with the host — making them far more lightweight than VMs.

---

## 2. 📦 Introduction to Containerization

### 2.1 🧾 What is a Container?

A **container** is an isolated operating system process that:

- Behaves similarly to a VM but is **much more lightweight**
- Includes only the **application code + its dependencies** — not a full OS
- Shares the host OS kernel (unlike VMs which have their own kernel)
- Starts in **seconds** instead of minutes

```
Virtual Machine:                Container:
┌─────────────┐                 ┌─────────────┐
│  App + Deps │                 │  App + Deps │
├─────────────┤                 ├─────────────┤
│  Guest OS   │  ← Heavy        │  (no OS)    │  ← Lightweight
├─────────────┤                 └─────────────┘
│  Hypervisor │                        ↓
├─────────────┤                  Shared Host OS
│  Hardware   │                        ↓
└─────────────┘                   Hardware
```

### 2.2 🆚 VMs vs Containers — Comparison

| Feature | Virtual Machines | Containers |
|---------|:---------------:|:---------:|
| **OS** | Full OS per VM | Shared host OS kernel |
| **Size** | GBs | MBs |
| **Boot Time** | Minutes | Seconds |
| **Isolation** | Strong (hypervisor) | Process-level (namespaces) |
| **Performance** | Lower (OS overhead) | Near-native |
| **Portability** | Moderate | ✅ High |
| **Use case** | Full OS isolation | App packaging & delivery |

### 2.3 🏗️ Container Architecture

```
Physical Hardware
       ↓
Host Operating System (Linux Kernel)
       ↓
Container Runtime (e.g., runc, containerd)
       ↓
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  Container 1     │  │  Container 2     │  │  Container 3     │
│  App-1 + Deps    │  │  App-2 + Deps    │  │  App-3 + Deps    │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

### 2.4 🧰 Types of Container Runtimes

| Runtime | Description |
|---------|-------------|
| 🐳 **Docker** | Most widely used; developer-friendly; uses `runc` under the hood |
| **containerd** | Industry-standard runtime used by Docker and Kubernetes |
| **runc** | Low-level OCI-compliant runtime; used by Docker/containerd |
| **LXC** | Linux Containers — system containers (closer to VMs) |
| **Podman** | Daemonless, rootless alternative to Docker |
| **CRI-O** | Lightweight runtime designed specifically for Kubernetes |
| **Rkt (Rocket)** | CoreOS's container runtime (now deprecated) |
| **Apache Mesos** | Supports both Linux and Windows containers at scale |

### 2.5 🧩 Linux Kernel Features Behind Containers

Containers work because of two core Linux kernel features:

#### 🧱 Namespaces — Isolation

Namespaces give each container its **own isolated view** of system resources:

| Namespace | What It Isolates |
|-----------|-----------------|
| `pid` | Process IDs — container sees its own process tree |
| `net` | Network interfaces, IP addresses, routing tables |
| `mnt` | File system mount points |
| `uts` | Hostname and domain name |
| `ipc` | Inter-process communication |
| `user` | User and group IDs |

#### 📊 cgroups (Control Groups) — Resource Limits

cgroups **limit and monitor** resource usage for a group of processes:

```bash
# Example: Limit a container to 512MB RAM and 50% CPU:
docker run -m 512m --cpus="0.5" nginx
```

| Resource | Controlled By cgroups |
|----------|----------------------|
| CPU | Limit CPU time per container |
| Memory | Set max RAM usage |
| Disk I/O | Throttle read/write speeds |
| Network | Bandwidth control |

#### 🤔 Why This Matters — Real Example

```
Problem: Process 1 needs Python 2, Process 2 needs Python 3
         → Running both on the same OS causes conflicts

Solution: Containers isolate each process with its own namespace
         → Process 1 sees Python 2 in its container
         → Process 2 sees Python 3 in its container
         → Both run simultaneously on the same host — no conflicts!
```

---
