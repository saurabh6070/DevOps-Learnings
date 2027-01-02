# 🔷 Introduction to Azure

This lesson explains what Azure is, where your resources run, and how everything is organised. You create your first resources in the [next lesson](02-Azure-CLI-and-Resource-Groups.md).

## ☁️ 1. What is Azure?

**Microsoft Azure** is a public cloud. Instead of buying servers, you rent computing, storage, networking and ready-made services, and pay for what you use.

Companies often choose Azure because they already use Microsoft products, such as Windows Server, SQL Server or Microsoft 365, or because of its hybrid options for their own data centres.

### 🔹 IaaS, PaaS and SaaS

| Model | You manage | Azure manages | Example |
|---|---|---|---|
| **IaaS** (infrastructure) | Operating system, runtime, application, data | Hardware, virtualization | Virtual Machines |
| **PaaS** (platform) | Application and data | Everything below that | App Service, Azure SQL Database |
| **SaaS** (software) | Your data and who has access | The whole application | Microsoft 365 |

> 🔐 This split is called the **shared responsibility model**. In every model you remain responsible for your data, your accounts and who has access.

## 🌍 2. Where Your Resources Run

| Term | Meaning |
|---|---|
| **Region** | A geographic area with one or more data centres, such as `centralindia` or `westeurope` |
| **Availability zone** | One or more separate data centres inside a region, with their own power, cooling and network |
| **Region pair** | Two regions linked by Microsoft for some recovery features; not every region has one |

Not every region has availability zones, and not every service supports them. Check before you design.

How to choose a region:

1. **Law:** must the data stay in a country?
2. **Distance:** closer to users is faster.
3. **Services:** is what you need available there?
4. **Price:** the same machine costs different amounts in different regions.

## 🗂️ 3. How Azure Is Organised

This is the most important idea in the lesson. Everything in Azure sits in this hierarchy:

![Hierarchy diagram: a tenant contains management groups, which contain subscriptions, which contain resource groups, which contain resources such as virtual machines](images/01-azure-hierarchy.png)

*From the organisation down to one resource*

| Level | What it is | Used for |
|---|---|---|
| **Tenant** | Your organisation's Microsoft Entra ID directory | Users, groups and sign-in |
| **Management group** | A folder for subscriptions; optional | Rules for many subscriptions |
| **Subscription** | A billing and access boundary | Separating production from testing, and their bills |
| **Resource group** | A container for related resources | Managing and deleting them together |
| **Resource** | One item, such as a VM or a database | Doing the work |

Access and policies are **inherited downwards**. Someone who may read a subscription may read every resource group and resource in it.

### 🔹 Rules for resource groups

- Each resource belongs to exactly **one** resource group.
- Put things in the same group if you create and delete them together.
- Resource groups cannot be placed inside each other.
- Resources can be in a different region from their group. The group's region is only where its information is stored.
- Tags on a group are **not** copied to the resources inside it.

> ⚠️ Deleting a resource group deletes **everything** in it. This makes labs easy to clean up, and makes mistakes expensive.

## 🎛️ 4. One Door: Azure Resource Manager

Whatever tool you use, the request goes to **Azure Resource Manager (ARM)**.

![Animated flow: a request from the CLI goes to Azure Resource Manager, which checks identity and permission, then passes it to the resource provider that creates the resource](images/01-arm-request-flow.gif)

*What happens when you create something*

1. You send a request from the portal, the CLI or Terraform.
2. Resource Manager checks with Microsoft Entra ID who you are.
3. It checks whether your role allows this action here.
4. It passes the request to the right resource provider.
5. The provider creates the resource in your resource group.

A **resource provider** is the service behind a type of resource. `Microsoft.Compute` provides virtual machines and `Microsoft.Storage` provides storage accounts. A provider must be **registered** in a subscription before its first use.

| Tool | Good for |
|---|---|
| **Azure portal** | Learning and looking around |
| **Azure CLI** (`az`) | Scripts and quick tasks |
| **Azure PowerShell** | People who already use PowerShell |
| **Bicep / ARM templates** | Infrastructure as code, Azure only |
| **Terraform** | Infrastructure as code for many clouds |

## 🧩 5. Main Services, with AWS Equivalents

If you know [AWS](../08-AWS/README.md), this table gives you a start. The services are similar, not identical.

| Need | Azure | AWS |
|---|---|---|
| Virtual machines | Virtual Machines | EC2 |
| Automatic scaling of VMs | Virtual Machine Scale Sets | Auto Scaling groups |
| Private network | Virtual Network (VNet) | VPC |
| Network firewall rules | Network Security Group | Security group and network ACL |
| Object storage | Blob Storage | S3 |
| Managed relational database | Azure SQL Database, Azure Database for PostgreSQL | RDS |
| Managed Kubernetes | AKS | EKS |
| Container images | Azure Container Registry | ECR |
| Functions | Azure Functions | Lambda |
| Identity for people | Microsoft Entra ID | IAM Identity Center |
| Permissions on resources | Azure RBAC | IAM policies |
| Identity for applications | Managed identity | IAM role |
| Secrets and keys | Key Vault | Secrets Manager and KMS |
| Monitoring | Azure Monitor | CloudWatch |

### 🔹 Three differences that surprise AWS users

1. **Resource groups are mandatory.** Every normal resource must be in one. In AWS, resource groups are optional.
2. **Sign-in and permissions are separate systems.** Entra ID knows who you are; Azure RBAC decides what you may do to resources. An Entra ID administrator does not automatically have access to your VMs.
3. **A subnet covers the whole region.** In Azure a subnet spans all zones of the region. In AWS a subnet belongs to one availability zone.

> 💡 **Microsoft Entra ID** is the new name of **Azure Active Directory (Azure AD)**. Many articles still use the old one.

## 💰 6. Cost: Read This Before Any Lab

- You usually pay while a resource **exists**, not only while you use it.
- A VM that is shut down from *inside* the operating system is still billed for compute. It must be **deallocated** (stopped from Azure). Its disks cost money even then.
- Set a **budget** in *Cost Management* first. A budget sends alerts; it does **not** stop spending.
- Estimate first with the [pricing calculator](https://azure.microsoft.com/pricing/calculator/). The free offers and their limits are on the [free account page](https://azure.microsoft.com/free/).

## 🧪 7. Practice

1. A company has production and testing environments, and wants separate bills. What would you create?
2. A web application has a VM, a disk and a public IP that are always removed together. How many resource groups?
3. Someone has the *Reader* role on a subscription. Can they see a VM in one of its resource groups? Can they restart it?
4. You ran `sudo shutdown now` inside a VM on Friday. Are you still paying on Sunday?

<details>
<summary>Solutions</summary>

1. Two subscriptions, one for each environment. Tags could also split costs, but separate subscriptions give a clear boundary for billing and access.
2. One, because they share the same life cycle.
3. They can see it, because access is inherited. They can't restart it, because Reader only allows viewing.
4. Yes. The VM is stopped but not deallocated. Use `az vm deallocate` or **Stop** in the portal. You still pay for its disks.

</details>

## 🎯 8. Interview Questions

**Q1. What is the difference between a subscription and a resource group?**

A subscription is a boundary for billing, access and limits. A resource group is a container inside a subscription for resources that share a life cycle.

**Q2. What is the difference between a region and an availability zone?**

A region is a geographic area. Zones are physically separate data centres within it. Using several zones protects against a data centre failure; using several regions protects against a regional failure.

**Q3. How would you organise Azure for a company with ten teams?**

Management groups for common policies, separate subscriptions for production and non-production or for each team, and resource groups per application. Give roles to groups instead of single users, at the lowest level that works.

## 📚 9. Official References

- [Azure Resource Manager overview](https://learn.microsoft.com/azure/azure-resource-manager/management/overview)
- [Availability zones](https://learn.microsoft.com/azure/reliability/availability-zones-overview)
- [Azure for AWS professionals](https://learn.microsoft.com/azure/architecture/aws-professional/)
- [Azure roles and Microsoft Entra roles](https://learn.microsoft.com/azure/role-based-access-control/rbac-and-directory-admin-roles)

➡️ **Next:** [Azure CLI and resource groups](02-Azure-CLI-and-Resource-Groups.md)
