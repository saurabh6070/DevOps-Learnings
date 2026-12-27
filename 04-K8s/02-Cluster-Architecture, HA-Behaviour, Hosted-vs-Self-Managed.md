## ☸️ 1. What is Kubernetes?

Kubernetes (abbreviated **K8s** — because there are 8 letters between the "K" and "s") is an **open-source container orchestration platform** that automates the deployment, scaling, and operational management of containerized applications.

It was originally built by Google, and is now maintained by the **Cloud Native Computing Foundation (CNCF)**.

> **Simple mental model:** Think of Kubernetes as an operating system for your data center. Just like an OS manages processes on a single machine, Kubernetes manages containers across an entire cluster of machines.

---

### 🧩 1.1 The Problem it Solves

Running one container on one machine is easy. Running hundreds of containers across dozens of machines is not. Here's what breaks without an orchestrator:

| Challenge | Without K8s | With K8s |
|---|---|---|
| Container crashes | Manual restart required | Auto-restarted by kubelet |
| High traffic | Manually spin up containers | Auto-scales via HPA |
| Deploying updates | Downtime or manual coordination | Rolling updates, zero downtime |
| Service discovery | Hardcoded IPs | DNS-based service discovery |
| Resource allocation | Guesswork | Scheduler handles bin-packing |
| Configuration management | Files scattered across servers | ConfigMaps & Secrets in cluster |

---

### ⚖️ 1.2 Alternatives & Why Kubernetes Wins

| Tool | Strength | Limitation |
|---|---|---|
| **Docker Swarm** | Simple, fast setup | Limited ecosystem, fewer features |
| **Apache Mesos** | Handles multi-workload (non-container too) | Complex to operate |
| **HashiCorp Nomad** | Lightweight, works with VMs too | Smaller community |
| **Kubernetes** | Full-featured, cloud-native, CNCF-backed | Steeper learning curve |

**Why teams choose Kubernetes:**
- Massive community and ecosystem (Helm, Operators, service meshes)
- Native support on all major clouds (EKS, GKE, AKS)
- Extensible via **Custom Resource Definitions (CRDs)** and controllers
- Enterprise-grade RBAC, multi-tenancy, audit logging

---

## 🏗️ 2. Cluster Architecture

A Kubernetes cluster is made up of two logical layers:

- **Control Plane** — the brain; makes decisions, stores state, manages the cluster
- **Worker Nodes** — the muscle; run your actual containerized applications inside Pods

<img width="533" height="411" alt="k8s" src="https://github.com/user-attachments/assets/4723db6f-f1f4-45e6-90e1-a3af563904a1" />


---

### 🧠 2.1 Control Plane Components

#### 🔹 kube-apiserver

The **front door** of the entire Kubernetes cluster. Every interaction — from `kubectl` commands to internal controller loops — goes through the API server.

- Exposes the Kubernetes REST API
- Authenticates and authorizes every request
- Validates object manifests before persisting them to etcd
- **Horizontally scalable** — run multiple instances for HA

```bash
# All kubectl commands hit the API server
kubectl get pods  →  HTTP GET /api/v1/namespaces/default/pods
```

---

#### 🔹 etcd

A **distributed, consistent key-value store** that holds the entire state of your cluster — every object, every configuration, every secret.

- Built on the Raft consensus algorithm for strong consistency
- Only the API server communicates with etcd directly
- **Critical:** if etcd data is lost without a backup, your cluster state is gone

> ⚠️ **Instructor Tip:** Always set up automated etcd backups before running production workloads. Use `etcdctl snapshot save` on a schedule.

```bash
# Manually backup etcd
ETCDCTL_API=3 etcdctl snapshot save snapshot.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
```

---

#### 🔹 kube-scheduler

Watches for **newly created Pods that have no node assigned** and selects the best node to run them on.

The scheduler considers:
- **Resource requests vs. available capacity** (CPU, memory)
- **Node affinity / anti-affinity** rules
- **Taints and tolerations**
- **Data locality** (keep Pods near their data)
- **Deadlines and priority classes**

> The scheduler does NOT start Pods — it only decides *where* they should run. The kubelet on the selected node does the actual work.

---

#### 🔹 kube-controller-manager

Runs a set of **controller loops** as a single binary process. Each controller watches the cluster state and makes changes to drive it toward the desired state.

| Controller | Responsibility |
|---|---|
| **Node Controller** | Detects and responds when nodes go unreachable |
| **Job Controller** | Creates Pods for one-off batch tasks, tracks completion |
| **ReplicaSet Controller** | Ensures the correct number of Pod replicas are running |
| **Endpoints Controller** | Populates the Endpoints object (connects Services to Pods) |
| **ServiceAccount Controller** | Creates default service accounts in new namespaces |

> **Key concept:** Controllers follow a **reconciliation loop** — observe current state, compare to desired state, act to close the gap.

---

#### 🔹 cloud-controller-manager *(optional)*

Integrates Kubernetes with cloud-provider APIs. It runs only when Kubernetes is deployed on a cloud platform.

- Provisions **cloud load balancers** when a `Service` of type `LoadBalancer` is created
- Manages **cloud storage volumes**
- Updates node objects with cloud metadata (region, zone, instance type)

Supported providers include AWS, GCP, Azure, OpenStack, and more via vendor plugins.

---

### 🖥️ 2.2 Node (Data Plane) Components

Every worker node runs these three components:

#### 🔹 kubelet

The **primary agent** on each node. It communicates with the API server and ensures the containers described in PodSpecs are running and healthy.

- Watches for Pods assigned to its node
- Pulls container images and starts containers via the container runtime
- Reports node and Pod status back to the control plane
- Runs **liveness and readiness probes** to check container health

> The kubelet does NOT manage containers it did not create via Kubernetes (e.g., containers started with plain `docker run`).

##### 🔹 kubelet — Behavior in a Multi-Master Setup

##### 🌐 API Server Connectivity

The kubelet on a Worker node communicates with the Kube API-Server. This raises a natural question: with multiple Masters, which API-Server does the kubelet actually talk to?

- The Kube API-Server runs in **Active-Active** mode, so every instance processes kubelet requests independently.
- When multiple Kube API-Servers exist, a **Load Balancer** sits in front of them to distribute traffic evenly.


##### 🧭 Controller-Manager & Scheduler Behavior

Across multiple masters, the Controller-Manager and Kube-Scheduler run in **Active-Standby** mode rather than Active-Active. A leader election takes place among all the Controller-Manager/Scheduler instances, and leadership is re-verified every **15s**.

![Diagram: a kubelet reaches three API servers through a load balancer; only one scheduler and controller manager pair is the leader while the others stand by](images/02-ha-control-plane.png)

*API servers all work at once; the scheduler and controller manager have one leader*


##### 🗄️ ETCD Behavior

ETCD operates in **Active-Active** mode.

- ETCD-Servers can be co-located on the same Master-Nodes running the other control-plane components, or hosted on a separate set of Master-Nodes.
- Because ETCD only communicates with the Kube API-Server, its IP address is supplied as an argument during `kubeadm` setup.

---

#### 🔹 kube-proxy

A **network proxy** running on each node that maintains network rules to implement Kubernetes **Services**.

- Uses the OS packet filtering layer (e.g., iptables or IPVS) to route traffic
- Enables `ClusterIP`, `NodePort`, and `LoadBalancer` service types to function
- Not responsible for Pod-to-Pod networking — that's handled by the CNI plugin (e.g., Calico, Flannel)

---

#### 🔹 Container Runtime

The software that actually **executes containers** on the node. Kubernetes interfaces with runtimes via the **Container Runtime Interface (CRI)**.

Common runtimes:

| Runtime | Notes |
|---|---|
| **containerd** | Default runtime in most modern clusters (used by EKS, GKE) |
| **CRI-O** | Lightweight, built specifically for Kubernetes |
| **Docker Engine** | Deprecated as a K8s runtime since v1.24; use containerd instead |

---

### 🧩 2.3 Cluster Add-ons

Add-ons extend cluster capabilities beyond the base components. Most are deployed as Pods managed by Deployments or DaemonSets.

| Add-on | Purpose |
|---|---|
| **CoreDNS** | Provides cluster-wide DNS resolution for Services and Pods |
| **Kubernetes Dashboard** | Web UI for managing and monitoring cluster resources |
| **Metrics Server** | Collects resource usage (CPU/memory) — required by HPA |
| **Cluster Logging** | Centralized log collection (e.g., Fluentd → Elasticsearch) |
| **CNI Plugin** | Handles Pod networking (Calico, Flannel, Cilium, Weave) |

---

## 3. ☁️ Turnkey vs. Hosted Kubernetes Solutions (Self-Managed vs. Managed)

Kubernetes clusters can be set up in two broad ways — you build and run everything yourself, or a provider handles the heavy lifting for you.

---

### 🛠️ 3.1. Turnkey Solutions (Self-Hosted)

With this approach, you own the entire setup end-to-end:

- You provision the virtual machines (VMs).
- You configure the VMs yourself.
- You use scripts or tools to deploy the cluster.
- You're responsible for maintaining the VMs.

**📦 Examples:**
Kubernetes on AWS using KOPS, OpenShift (self-hosted), Cloud Foundry Container Runtime, VMware Cloud PKS, Vagrant

---

### 🎛️ 3.2. Hosted Solutions (Managed Services)

With this approach, Kubernetes is delivered as a service, and the provider takes on most of the operational burden:

- Kubernetes is offered as a service.
- The provider provisions the VMs.
- The provider installs and manages Kubernetes.
- The provider maintains the underlying infrastructure.

**📦 Examples:**
Google Kubernetes Engine (GKE), OpenShift Online, Azure Kubernetes Service (AKS), Amazon Elastic Kubernetes Service (EKS)
