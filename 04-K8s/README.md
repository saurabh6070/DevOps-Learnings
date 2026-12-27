# ☸️ Kubernetes Notes

All the Kubernetes notes in one folder, numbered in study order. Work through them from top to bottom; each part relies on the ones before it.

## 📌 Before you start

- Know the basics of [Linux](../00-Linux/Topicwise-Notes/README.md) and [Docker](../03-Docker/01-Introduction.md).
- You need only one cluster to practise on. Minikube (lesson 03) is the simplest; choose the manual setup (05) to learn how a cluster is built.
- ⚠️ EC2 machines and EKS clusters cost money. Delete them when you finish.
- Some topics have two notes: a shorter one and a detailed one, or an overview and a deep dive. They are listed next to each other.

## 🧭 Part 1: Foundations

| # | Lesson | What it covers |
|---|---|---|
| 01 | [Introduction](01-Introduction.md) | Architecture, core objects and essential commands |
| 02 | [Cluster-Architecture, HA-Behaviour, Hosted-vs-Self-Managed](02-Cluster-Architecture%2C%20HA-Behaviour%2C%20Hosted-vs-Self-Managed.md) | Control plane and nodes again, plus multi-master behaviour and self-managed vs. managed clusters |

## 🛠️ Part 2: Set up a cluster

| # | Lesson | What it covers |
|---|---|---|
| 03 | [Setting-Minikube](03-Setting-Minikube.md) | Single-node practice cluster |
| 04 | [Setting-Kind](04-Setting-Kind.md) | Placeholder, not written yet |
| 05 | [Manual-Setting-Up-K8s-Cluster](05-Manual-Setting-Up-K8s-Cluster.md) | kubeadm cluster on Ubuntu EC2 machines with Calico |
| 06 | [Setting-Up-EKS](06-Setting-Up-EKS.md) | Managed cluster on AWS |
| 07 | [Setting-AKS](07-Setting-AKS.md) | Placeholder, not written yet |
| 08 | [Setting-GKE](08-Setting-GKE.md) | Placeholder, not written yet |

## 📦 Part 3: Objects, Pods and workloads

| # | Lesson | What it covers |
|---|---|---|
| 09 | [Kubernetes-Objects-Management](09-Kubernetes-Objects-Management.md) | Spec and status, labels, namespaces, JSONPath, API versions |
| 10 | [Containers-and-Images](10-Containers-and-Images.md) | Containers, init containers, sidecars, image pull policy |
| 11 | [Probes-Liveness, Readiness, Startup](11-Probes-Liveness%2C%20Readiness%2C%20Startup.md) | Health checks: liveness, readiness and startup |
| 12 | [Deployment, ReplicaSet, DaemonSets, Static-Pods](12-Deployment%2C%20ReplicaSet%2C%20DaemonSets%2C%20Static-Pods.md) | Running and updating applications; rollouts and self-healing |
| 13 | [Jobs-and-CronJobs](13-Jobs-and-CronJobs.md) | One-off and scheduled tasks |

## 🔌 Part 4: Services

| # | Lesson | What it covers |
|---|---|---|
| 14 | [Networking](14-Networking.md) | Overview of Services, DNS and CoreDNS |
| 15 | [Services-and-CoreDNS](15-Services-and-CoreDNS.md) | Service types, endpoints and DNS in more depth, with troubleshooting |

## 🗂️ Part 5: Configuration and secrets

| # | Lesson | What it covers |
|---|---|---|
| 16 | [ConfigMaps, Secrets, SecretManager, Vault](16-ConfigMaps%2C%20Secrets%2C%20SecretManager%2C%20Vault.md) | Configuration and secrets, then AWS Secrets Manager and Vault |
| 17 | [ConfigMaps, Secrets, Vault-Detailed-Explanation](17-ConfigMaps%2C%20Secrets%2C%20Vault-Detailed-Explanation.md) | The same topics with fuller explanations |

> 💡 Sections 5 and 6 of both notes (AWS Secrets Manager and Vault) use Helm and access control. On a first reading, stop after section 4 and return after lessons 31 and 42.

## 💾 Part 6: Storage

| # | Lesson | What it covers |
|---|---|---|
| 18 | [Docker-Storage-and-CSI-Interfaces](18-Docker-Storage-and-CSI-Interfaces.md) | How Docker stores data; CRI, CNI and CSI |
| 19 | [Ephemeral-and-Persistent-Storage](19-Ephemeral-and-Persistent-Storage.md) | Temporary and lasting storage compared |
| 20 | [Static-and-Dynamic-Provisioning, StorageClass](20-Static-and-Dynamic-Provisioning%2C%20StorageClass.md) | Creating volumes by hand or automatically |
| 21 | [PV-and-PVC-Lifecycle](21-PV-and-PVC-Lifecycle.md) | Binding, reclaim policies and stuck PVCs |
| 22 | [Storages](22-Storages.md) | Recap of all storage types, with Ceph examples |
| 23 | [Ceph-Storage-PV](23-Ceph-Storage-PV.md) | Building a Ceph cluster and connecting it through CSI |

## ⚖️ Part 7: Resources and scheduling

| # | Lesson | What it covers |
|---|---|---|
| 24 | [Requests, Limits, LimitRange](24-Requests%2C%20Limits%2C%20LimitRange.md) | CPU and memory for containers |
| 25 | [Resource-Quotas](25-Resource-Quotas.md) | Limits for a whole namespace |
| 26 | [Metrics-Server-and-cAdvisor](26-Metrics-Server-and-cAdvisor.md) | Measuring usage with `kubectl top` |
| 27 | [HPA](27-HPA.md) | Scaling Pods automatically; needs Metrics Server (26) |
| 28 | [NodeSelector, Node-Affinity, Anti-Affinity](28-NodeSelector%2C%20Node-Affinity%2C%20Anti-Affinity.md) | Choosing the nodes a Pod runs on |
| 29 | [Taint, Toleration, Drain, Cordon, Uncordon](29-Taint%2C%20Toleration%2C%20Drain%2C%20Cordon%2C%20Uncordon.md) | Keeping Pods off nodes and emptying nodes safely |

## 🔐 Part 8: Access control

| # | Lesson | What it covers |
|---|---|---|
| 30 | [ServiceAccounts-and-Tokens](30-ServiceAccounts-and-Tokens.md) | Identities for Pods |
| 31 | [RBAC-Roles, ClusterRoles, Bindings](31-RBAC-Roles%2C%20ClusterRoles%2C%20Bindings.md) | Who can do what in the cluster |
| 32 | [Certificates-TLS, K8s-CA, Client-Certificates](32-Certificates-TLS%2C%20K8s-CA%2C%20Client-Certificates.md) | TLS, the cluster CA and client certificates |

## 🌐 Part 9: Networking in depth

| # | Lesson | What it covers |
|---|---|---|
| 33 | [Linux-Networking-Fundamentals](33-Linux-Networking-Fundamentals.md) | Namespaces, veth pairs, bridges and NAT |
| 34 | [Docker-Networking-and-CNI](34-Docker-Networking-and-CNI.md) | Docker network modes and the CNI standard |
| 35 | [K8s-Networking-Fundamentals](35-K8s-Networking-Fundamentals.md) | Pod-to-Pod and Pod-to-Service traffic |
| 36 | [Container-Network-Interface](36-Container-Network-Interface.md) | How kubelet calls CNI plugins |
| 37 | [Weave-Net-CNI](37-Weave-Net-CNI.md) | One CNI plugin in detail |
| 38 | [Ports-and-CNI-Inspection](38-Ports-and-CNI-Inspection.md) | Component ports and inspecting CNI on a node |
| 39 | [Network-Policy](39-Network-Policy.md) | Controlling traffic between Pods |
| 40 | [Ingress-Controllers-and-Resources](40-Ingress-Controllers-and-Resources.md) | HTTP routing into the cluster |
| 41 | [MetalLB-Installation](41-MetalLB-Installation.md) | LoadBalancer Services without a cloud provider |

## ⛵ Part 10: Packaging and operators

| # | Lesson | What it covers |
|---|---|---|
| 42 | [Helm](42-Helm.md) | Packaging and installing applications |
| 43 | [K8s-Operators](43-K8s-Operators.md) | Automating complex applications with custom resources |

## 🔧 Part 11: Backup and upgrades

| # | Lesson | What it covers |
|---|---|---|
| 44 | [ETCD-Backup, Restore, Troubleshooting](44-ETCD-Backup%2C%20Restore%2C%20Troubleshooting.md) | Backing up and restoring cluster state; do this before any upgrade |
| 45 | [Cluster-Maintenance-and-Upgrades](45-Cluster-Maintenance-and-Upgrades.md) | Node maintenance, version rules and upgrades |
| 46 | [Control-Plane-Upgrade](46-Control-Plane-Upgrade.md) | Control plane upgrade, step by step |

## 🚑 Part 12: Troubleshooting

| # | Lesson | What it covers |
|---|---|---|
| 47 | [Pod-Troubleshooting](47-Pod-Troubleshooting.md) | ImagePullBackOff, CrashLoopBackOff and Pending |
| 48 | [Node-Level-Troubleshooting](48-Node-Level-Troubleshooting.md) | Node conditions and resource pressure |
| 49 | [Kubelet-Troubleshooting](49-Kubelet-Troubleshooting.md) | When a node or the control plane does not come up |
| 50 | [Scheduler-Internals-and-Troubleshooting](50-Scheduler-Internals-and-Troubleshooting.md) | How scheduling works and what to do when it fails |

## 📊 Part 13: Monitoring and logging

| # | Lesson | What it covers |
|---|---|---|
| 51 | [Prometheus-and-Grafana](51-Prometheus-and-Grafana.md) | Metrics, dashboards and alerts |
| 52 | [EFK-Stack](52-EFK-Stack.md) | Logging with Elasticsearch, Fluentd and Kibana |
| 53 | [ELK-Stack](53-ELK-Stack.md) | Logging with Elasticsearch, Logstash and Kibana |

## 🛡️ Part 14: Advanced topics

| # | Lesson | What it covers |
|---|---|---|
| 54 | [Istio](54-Istio.md) | Service mesh: traffic control, mTLS and observability |
| 55 | [DevSecOps-Kubernetes](55-DevSecOps-Kubernetes.md) | Securing a cluster end to end, including Kyverno |
| 56 | [Inompleted-Lab-Vault-Certs-Manager-Integration](56-Inompleted-Lab-Vault-Certs-Manager-Integration.md) | Unfinished rough notes on cert-manager and Vault |

## ⌨️ Part 15: Command references

| # | Lesson | What it covers |
|---|---|---|
| 57 | [Imperative-Commands-Daily-Use](57-Imperative-Commands-Daily-Use.md) | Everyday `kubectl` commands |
| 58 | [Imperative-Commands-for-CKA](58-Imperative-Commands-for-CKA.md) | Fast commands for the CKA exam |

