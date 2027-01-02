# 🪪 Entra ID, RBAC and Managed Identities

Most cloud break-ins start with a stolen or too powerful account, not with a clever attack. This lesson shows who can sign in, what they may do, and how applications work without passwords.

## 🧠 1. Two Systems, Two Questions

![Animated flow: a user signs in to Entra ID and gets a token, sends it to Resource Manager, which checks the role assignment before allowing the action](images/03-rbac-flow.gif)

*From sign-in to action*

1. You sign in to Microsoft Entra ID, with a second factor.
2. Entra ID gives you a token that proves who you are.
3. You send a request with this token to Resource Manager.
4. Azure RBAC looks for a role that allows this action at this place.
5. If there is one, the action runs. If not, you get `AuthorizationFailed`.

| | Microsoft Entra ID | Azure RBAC |
|---|---|---|
| Question | Who are you? | What may you do to Azure resources? |
| Manages | Users, groups, applications, sign-in rules | Role assignments |
| Example role | User Administrator | Virtual Machine Contributor |

These roles are separate. A *Global Administrator* of Entra ID can't manage your VMs by default, and a subscription *Owner* can't create users.

## 👥 2. Identities

| Identity | For |
|---|---|
| **User** | A person |
| **Group** | Several people. Give roles to groups, not to single users |
| **Service principal** | An application or a pipeline |
| **Managed identity** | An application *in Azure*. Azure manages its credentials, and nobody ever sees a password |

> 🔐 Turn on **multi-factor authentication** for everyone. Keep two emergency administrator accounts, protect them strongly, and raise an alert whenever they are used.

## 📜 3. Role Assignments

A role assignment has three parts:

```text
WHO  (principal)   +   WHAT  (role)   +   WHERE  (scope)
group shop-devs        Reader             resource group rg-shop-prod
```

| Role | May |
|---|---|
| **Owner** | Everything, including giving access to others |
| **Contributor** | Create and change everything, but not give access |
| **Reader** | Only look |
| **Role Based Access Control Administrator** | Give access, but not change resources |
| Special roles, such as *Storage Blob Data Reader* | One precise task |

Access is inherited downwards: a role on a subscription also counts for all its groups and resources. So choose the **smallest scope** and the **smallest role** that are enough.

### 🔹 Control plane and data plane

This surprises almost everybody: a **Contributor** on a storage account can delete the account, but can't read its files with their own Entra ID identity. Reading needs a *data* role such as **Storage Blob Data Reader**.

| | Control plane | Data plane |
|---|---|---|
| Is about | The resource itself | The content |
| Example | Create a Key Vault | Read a secret in it |
| Role | Contributor | Key Vault Secrets User |

> ⚠️ A Contributor can often list the *account keys* of a storage account, and with a key read everything. Turn off shared key access where possible (lesson 06).

## 🧪 4. Lab: Give Access

> 💰 Role assignments are free. You need *Owner* or *User Access Administrator* in your subscription, and permission to read users in Entra ID.

```bash
az group create --name rg-iam-lab --location centralindia

# Your own ID, as an example. For a real case use a group:
# az ad group show --group shop-devs --query id --output tsv
ME=$(az ad signed-in-user show --query id --output tsv)
SCOPE=$(az group show --name rg-iam-lab --query id --output tsv)

az role assignment create \
  --assignee-object-id "$ME" \
  --assignee-principal-type User \
  --role "Reader" \
  --scope "$SCOPE"
```

**Verify:**

```bash
az role assignment list --scope "$SCOPE" --include-inherited \
  --query "[].{who:principalName, role:roleDefinitionName, where:scope}" --output table
```

`--include-inherited` also shows roles from the subscription. This is important, because they count too.

In the portal: open the resource group, then **Access control (IAM) → Check access**.

Find the right role and see what it allows:

```bash
az role definition list --query "[?contains(roleName, 'Blob')].roleName" --output tsv
az role definition list --name "Storage Blob Data Reader" \
  --query "[0].permissions[0]" --output json
```

## 🤖 5. Managed Identities

An application on a VM needs to read files from Blob Storage. The bad way is a key in a configuration file: it can be copied, lands in Git, and nobody replaces it.

![Animated flow: an application on a VM asks the local metadata service for a token, gets it from Entra ID, and calls Blob Storage, which checks the role](images/03-managed-identity-flow.gif)

*Access without a password*

1. The application asks Azure's local metadata service for a token.
2. Entra ID issues a short-lived token for the VM's identity.
3. The application calls Blob Storage with the token.
4. Storage checks the role and returns the data.

| | System-assigned | User-assigned |
|---|---|---|
| Created | With the resource | As its own resource |
| Deleted | With the resource | Separately |
| Used by | Exactly one resource | Many resources |
| Good for | One VM with its own rights | Scale sets, or rights that must exist before the machine |

```bash
az identity create --resource-group rg-iam-lab --name id-shop
PRINCIPAL=$(az identity show --resource-group rg-iam-lab --name id-shop --query principalId --output tsv)

az role assignment create \
  --assignee-object-id "$PRINCIPAL" \
  --assignee-principal-type ServicePrincipal \
  --role "Storage Blob Data Reader" \
  --scope "$SCOPE"
```

`--assignee-principal-type` avoids an error that appears when a new identity isn't known everywhere yet.

On a VM with an identity, sign in without any password: `az login --identity`.

> 💡 This is the same idea as an [IAM role for EC2](../08-AWS/README.md) in AWS.

### 🔹 Pipelines outside Azure

GitHub Actions, or Jenkins with an OpenID Connect plugin, can use **workload identity federation**: Entra ID trusts tokens of that system, and no secret is stored. Use a client secret only if this isn't possible, with a short lifetime.

## 🏗️ 6. The Same with Terraform

```hcl
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 5.0"
    }
  }
}

provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "iam" {
  name     = "rg-iam-lab-tf"
  location = "centralindia"
}

resource "azurerm_user_assigned_identity" "shop" {
  name                = "id-shop"
  resource_group_name = azurerm_resource_group.iam.name
  location            = azurerm_resource_group.iam.location
}

resource "azurerm_role_assignment" "shop_blob" {
  scope                = azurerm_resource_group.iam.id
  role_definition_name = "Storage Blob Data Reader"
  principal_id         = azurerm_user_assigned_identity.shop.principal_id
  principal_type       = "ServicePrincipal"
}
```

With access in code, every change is reviewed, and you can see later who changed it.

## 🧹 7. Clean Up

```bash
az role assignment delete --assignee "$ME" --role "Reader" --scope "$SCOPE"
az group delete --name rg-iam-lab
```

## 🚑 8. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `AuthorizationFailed` | No role, or wrong scope | The message names the action and the scope. Compare them with the role |
| Still refused just after the assignment | It takes some minutes to spread | Wait up to 10 minutes, and sign in again |
| `PrincipalNotFound` | A new identity isn't known everywhere yet | Use the object ID with `--assignee-principal-type` |
| Blob access refused, although you are Contributor | Data role is missing | *Storage Blob Data ...* |
| `RoleAssignmentExists` | Already assigned | Nothing to do |

## 🧪 9. Practice

1. A developer must restart VMs in `rg-shop-dev`, but must not create role assignments. Which role and scope?
2. An application on a VM writes to one container. Describe the three parts of the role assignment.
3. A colleague has *Reader* on the resource group but can still delete a VM in it. How is that possible?

<details>
<summary>Solutions</summary>

1. *Virtual Machine Contributor* on the resource group `rg-shop-dev`. *Contributor* would also work, but it allows much more.
2. Who: the VM's managed identity. What: *Storage Blob Data Contributor*. Where: this one container, not the whole account.
3. Roles add up. They have another role, often inherited from the subscription or through a group. Check with `--include-inherited`.

</details>

## 🎯 10. Interview Questions

**Q1. What is the difference between Entra ID roles and Azure roles?**

Entra ID roles manage the directory: users, groups and applications. Azure roles manage resources. They are assigned separately.

**Q2. Service principal or managed identity?**

A managed identity whenever the application runs in Azure, because there is no secret to store or replace. A service principal for things outside Azure, if possible with federation instead of a secret.

**Q3. What does least privilege mean in Azure?**

The smallest role at the smallest scope, given to a group, and reviewed regularly. For administrators, Privileged Identity Management can give the role only for a limited time.

## 📚 11. Official References

- [Azure RBAC overview](https://learn.microsoft.com/azure/role-based-access-control/overview) and [built-in roles](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles)
- [Managed identities](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)

➡️ **Next:** [Virtual networks and network security groups](04-Virtual-Networks-and-NSGs.md)
