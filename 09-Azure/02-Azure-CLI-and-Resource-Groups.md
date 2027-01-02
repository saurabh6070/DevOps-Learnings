# 🛠️ Azure CLI and Resource Groups

You will install the Azure CLI, sign in, and create, tag, protect and delete a resource group. Then you will do the same with Terraform.

> 💰 Resource groups, tags and locks are free of charge. Resources placed *inside* a group usually are not.

## 📥 1. Install the Azure CLI

```bash
# macOS
brew update && brew install azure-cli

# Ubuntu/Debian: Microsoft's install script
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

> 🔐 The second command runs a downloaded script as root. It comes from Microsoft, but it is a good habit to read a script before running it. The [official page](https://learn.microsoft.com/cli/azure/install-azure-cli) also lists step-by-step installation, and Windows.

No installation possible? Open **Cloud Shell** (`>_`) in the [Azure portal](https://portal.azure.com). The CLI is ready there and you are already signed in.

```bash
az version
```

## 🔑 2. Sign In and Choose a Subscription

```bash
az login
```

A browser opens. If you have several subscriptions, the CLI asks you to choose one. On a server without a browser, use `az login --use-device-code`.

```bash
az account show --output table          # The subscription in use
az account list --output table          # All subscriptions you can use
az account set --subscription "<name-or-id>"
```

> ⚠️ **Always check `az account show` before you create or delete anything.** Commands go to the selected subscription, and using the wrong one is a classic mistake.

## 🧠 3. How `az` Commands Are Built

```text
az   group      create   --name rg-notes-lab --location centralindia
│    │          │        │
│    │          │        └─ options
│    │          └─ action: create, show, list, update, delete
│    └─ what you work with: group, vm, network vnet, storage account
└─ the CLI
```

You rarely need to remember options:

```bash
az group --help
az group create --help
az find "az group"                      # Examples
```

| Option | Use |
|---|---|
| `--output table` | Easy to read |
| `--output json` | Full details; the default |
| `--output tsv` | Plain values for scripts |
| `--query "<expression>"` | Show only some fields |

## 🗂️ 4. Create a Resource Group

```bash
az account list-locations --query "[].name" --output tsv | sort     # Region names

az group create \
  --name rg-notes-lab \
  --location centralindia \
  --tags environment=lab owner=student
```

Use a region near you. Verify:

```bash
az group show --name rg-notes-lab --output table
az group show --name rg-notes-lab --query "properties.provisioningState" --output tsv
```

The last command should print `Succeeded`.

### 🔹 The same in the portal

1. Search for **Resource groups** and choose **Create**.
2. Select the subscription, and enter the name and region.
3. Add the tags, then **Review + create**.

### 🔹 Names and tags

Choose a naming pattern and keep to it, for example `rg-<application>-<environment>`. A group can't be renamed later.

**Tags** are labels such as `environment=lab`. They help you find resources and split costs:

```bash
az group list --tag environment=lab --output table
```

Change one tag without losing the others:

```bash
az group update --name rg-notes-lab --set tags.owner=team-a
```

> ⚠️ `az group update --tags ...` **replaces** all tags. Use `--set tags.<name>=<value>` to change one.

## 🔒 5. Protect It with a Lock

A **lock** blocks accidental changes, even by owners.

![Animated flow: a delete request reaches Resource Manager, which finds a lock and refuses, so the group stays](images/02-lock-flow.gif)

*A delete request meets a lock*

1. You ask Azure to delete the group.
2. Resource Manager looks for locks.
3. It finds a CanNotDelete lock and refuses, even for an owner.
4. The group and everything in it stay.

| Lock | You can read | You can change | You can delete |
|---|---|---|---|
| `CanNotDelete` | Yes | Yes | No |
| `ReadOnly` | Yes | No | No |

```bash
az lock create \
  --name do-not-delete \
  --resource-group rg-notes-lab \
  --lock-type CanNotDelete

az lock list --resource-group rg-notes-lab --output table
```

Now try to delete the group:

```bash
az group delete --name rg-notes-lab --yes
```

Azure refuses, with an error that mentions the lock (`ScopeLocked`).

> 💡 A lock protects the resource, not the data in it. With `CanNotDelete` on a storage account, the account is safe, but its files can still be deleted. Locks don't replace backups.

`ReadOnly` has side effects. For example, VMs in a locked group can't be started, and the keys of a storage account can't be listed.

## 🏗️ 6. The Same with Terraform

Typing commands is fine for learning. In a team, infrastructure belongs in code, so it can be reviewed and repeated.

Save as `main.tf`:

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

resource "azurerm_resource_group" "lab" {
  name     = "rg-notes-lab-tf"
  location = "centralindia"

  tags = {
    environment = "lab"
    owner       = "student"
  }
}

output "resource_group_id" {
  value = azurerm_resource_group.lab.id
}
```

- `features {}` is required, even when it is empty.
- On your own machine the provider uses your `az login`. In pipelines, use a managed identity or OpenID Connect, not a password in the code.
- Since version 5 the provider no longer registers resource providers by itself. If a later lab reports that a subscription is not registered for a namespace, run `az provider register --namespace Microsoft.Compute`, using the name from the message.

```bash
terraform init          # Download the provider
terraform plan          # Show what would change; read it every time
terraform apply         # Create it, after you type yes
```

Verify:

```bash
az group show --name rg-notes-lab-tf --output table
```

> ⚠️ Don't change Terraform resources by hand in the portal. The next `plan` will want to undo your change.

## 🧹 7. Clean Up

> ⚠️ Deleting a resource group deletes **everything** in it and can't be undone. List the contents first.

```bash
terraform destroy       # In the directory with main.tf

az resource list --resource-group rg-notes-lab --output table
az lock delete --name do-not-delete --resource-group rg-notes-lab
az group delete --name rg-notes-lab
```

The CLI asks you to confirm. Check that it is gone; this should print `false`:

```bash
az group exists --name rg-notes-lab
```

Make this your habit for every lab: **one lab, one resource group, deleted at the end.**

## 🚑 8. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `Please run 'az login'` | Not signed in, or the sign-in expired | `az login` |
| `AuthorizationFailed` | Your role doesn't allow this here | Check the subscription, then ask for the right role |
| `ResourceGroupNotFound` | Wrong name or wrong subscription | `az account show`, then `az group list --output table` |
| `LocationNotAvailableForResourceType` | The service isn't offered in that region | Choose another region |
| `ScopeLocked` | A lock blocks the action | Check *why* it is locked before removing it |
| `MissingSubscriptionRegistration` | The resource provider isn't registered | `az provider register --namespace <name>` |

## 🧪 9. Practice

1. Create `rg-practice-lab` in a region of your choice, with the tags `environment=lab` and `course=azure`.
2. Print only its location, as plain text.
3. Write a script that prints the active subscription name and asks for confirmation before deleting a group.
4. Delete the group and prove that it is gone.

<details>
<summary>Solutions</summary>

```bash
# 1
az group create --name rg-practice-lab --location westeurope \
  --tags environment=lab course=azure

# 2
az group show --name rg-practice-lab --query location --output tsv
```

```bash
#!/usr/bin/env bash
# 3. Usage: ./delete-group.sh <group-name>
set -euo pipefail

group="${1:?Usage: $0 <group-name>}"
echo "Subscription: $(az account show --query name --output tsv)"
echo "These resources will be deleted with group '$group':"
az resource list --resource-group "$group" --output table

read -r -p "Type the group name to confirm: " answer
if [[ "$answer" == "$group" ]]; then
  az group delete --name "$group" --yes
else
  echo "Cancelled."
fi
```

```bash
# 4
./delete-group.sh rg-practice-lab
az group exists --name rg-practice-lab      # false
```

</details>

## 🎯 10. Interview Questions

**Q1. How do you prevent the accidental deletion of a production database?**

Use several layers: a `CanNotDelete` lock, few people with delete rights, infrastructure as code with reviews, and tested backups. The lock alone doesn't protect the data inside.

**Q2. An engineer has the Owner role but can't delete a resource group. Why?**

Most likely a lock on the group, on something in it, or inherited from the subscription. Locks apply to everyone, including owners. An owner may remove the lock first.

**Q3. Would you use the portal, the CLI or Terraform in production?**

Terraform or Bicep for creating and changing resources, because changes are reviewed and repeatable. The CLI for scripts and investigation, and the portal mainly for viewing.

## 📚 11. Official References

- [Install the Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) and [sign in](https://learn.microsoft.com/cli/azure/authenticate-azure-cli-interactively)
- [Manage resource groups with the CLI](https://learn.microsoft.com/azure/azure-resource-manager/management/manage-resource-groups-cli)
- [Lock resources](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources)
- [Terraform azurerm provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)

➡️ **Next:** [Entra ID, RBAC and managed identities](03-Entra-ID%2C%20RBAC%2C%20Managed-Identities.md)
