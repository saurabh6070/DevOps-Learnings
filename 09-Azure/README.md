# 🔷 Azure Notes

Microsoft Azure is a public cloud platform, like AWS. It offers compute, networking, storage, identity and managed Kubernetes services.

## 📌 Before you start

- Know the basics of [Linux](../00-Linux/README.md) and networking.
- If you have studied [AWS](../08-AWS/README.md), many ideas carry over under different names.
- ⚠️ Azure resources can cost money. Delete them when you finish a lab.

## 🧭 Lessons

### 🟢 Start here

| # | Lesson | What it covers |
|---|---|---|
| 01 | [Introduction-to-Azure](01-Introduction-to-Azure.md) | Regions, hierarchy, Resource Manager, services compared with AWS, cost |
| 02 | [Azure-CLI-and-Resource-Groups](02-Azure-CLI-and-Resource-Groups.md) | Azure CLI, resource groups, tags, locks and the Terraform version |
| 03 | [Entra-ID, RBAC, Managed-Identities](03-Entra-ID%2C%20RBAC%2C%20Managed-Identities.md) | Sign-in, roles and scopes, access without passwords |

### 🟡 Core services

| # | Lesson | What it covers |
|---|---|---|
| 04 | [Virtual-Networks-and-NSGs](04-Virtual-Networks-and-NSGs.md) | VNets, subnets, security rules, NAT gateway, private endpoints |
| 05 | [Virtual-Machines-and-Scale-Sets](05-Virtual-Machines-and-Scale-Sets.md) | Sizes, disks, cloud-init, billing states, autoscaling |
| 06 | [Storage-Accounts](06-Storage-Accounts.md) | Blob Storage without keys, redundancy, tiers, versioning |
| 07 | [Load-Balancing-and-DNS](07-Load-Balancing-and-DNS.md) | Choosing among four services, health probes, DNS |
| 08 | [Databases](08-Databases.md) | Managed databases, availability, backup and restore |

### 🔴 Containers and operations

| # | Lesson | What it covers |
|---|---|---|
| 09 | [ACR-and-AKS](09-ACR-and-AKS.md) | Registry, Kubernetes cluster, scaling, upgrades |
| 10 | [Azure-DevOps-Pipelines](10-Azure-DevOps-Pipelines.md) | YAML pipelines, service connections, approvals, templates |
| 11 | [Monitoring, Cost, Interview-Questions](11-Monitoring%2C%20Cost%2C%20Interview-Questions.md) | Azure Monitor, alerts, saving money, questions and scenarios |

## 🔗 Azure in other notes

- [Ansible dynamic inventory](../02-Ansible/14-Dynamic-Inventory.md): see "Azure Dynamic Inventory"
- [AKS setup](../04-K8s/07-Setting-AKS.md): placeholder, not written yet
  - For AKS, use [lesson 09](09-ACR-and-AKS.md) here.
