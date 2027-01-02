# 🗄️ Storage Accounts

A **storage account** holds files, shared folders, messages and simple tables. You will store files in it without using any password, and learn how to keep them safe and cheap.

## 🧱 1. What Is in a Storage Account?

![Diagram: a storage account contains Blob containers, File shares, Queues and Tables; containers hold blobs](images/06-storage-account.png)

*One account, four services*

| Service | For | AWS |
|---|---|---|
| **Blob Storage** | Files of any kind: images, backups, logs | S3 |
| **Azure Files** | Shared folders (SMB, NFS) | EFS, FSx |
| **Queue Storage** | Simple messages between programs | SQS |
| **Table Storage** | Simple key-value data | DynamoDB (much simpler) |

```text
https://<account>.blob.core.windows.net/<container>/<blob>
         │                              │           └─ file, for example 2027/01/report.pdf
         │                              └─ like a top folder
         └─ unique in the whole world: 3 to 24 lowercase letters and digits
```

## 🌍 2. Redundancy: How Many Copies?

| Type | Copies | Survives |
|---|---|---|
| **LRS** | Three in one data centre | A broken disk or server |
| **ZRS** | In three or more zones | A data centre failure |
| **GRS** | LRS, plus a second region | A region failure |
| **GZRS** | ZRS, plus a second region | Both |

- The copy to the second region is **asynchronous**. After a disaster, the newest changes can be missing.
- With `RA-` in front (RA-GRS, RA-GZRS) you can also *read* from the second region.

> ⚠️ **Redundancy is not a backup.** If you delete or overwrite a file, this happens in all copies at once. Section 5 protects against that.

## 🌡️ 3. Access Tiers: Storage or Access?

| Tier | Storage price | Access price | Minimum time | For |
|---|---|---|---|---|
| **Hot** | High | Low | None | Daily use |
| **Cool** | Lower | Higher | 30 days | About once a month |
| **Cold** | Even lower | Even higher | 90 days | A few times a year |
| **Archive** | Lowest | Highest | 180 days | Legal archives |

Files in **Archive** can't be read directly. Bringing them back can take many hours. If you delete a file before the minimum time, you pay for the rest anyway.

## 🧪 4. Lab: Store Files Without a Key

> 💰 A few small files cost almost nothing. Delete the lab anyway.

```bash
RG=rg-storage-lab
ACCOUNT=stnotes$RANDOM$RANDOM          # Must be unique worldwide
az group create --name $RG --location centralindia

az storage account create \
  --resource-group $RG --name $ACCOUNT \
  --sku Standard_LRS --kind StorageV2 \
  --min-tls-version TLS1_2 \
  --allow-blob-public-access false \
  --allow-shared-key-access false
```

The last two options are important for security:

- `--allow-blob-public-access false`: nobody can make a container public by mistake.
- `--allow-shared-key-access false`: the account keys don't work. Everyone must sign in with Entra ID.

Give yourself a **data role**. Being *Owner* is not enough:

```bash
ME=$(az ad signed-in-user show --query id --output tsv)
ID=$(az storage account show --resource-group $RG --name $ACCOUNT --query id --output tsv)

az role assignment create --assignee-object-id "$ME" --assignee-principal-type User \
  --role "Storage Blob Data Contributor" --scope "$ID"
```

Wait a few minutes until the role is active, then:

```bash
az storage container create --account-name $ACCOUNT --name reports --auth-mode login

echo "Report of January" > report.txt
az storage blob upload --account-name $ACCOUNT --container-name reports \
  --name 2027/01/report.txt --file report.txt --auth-mode login

az storage blob list --account-name $ACCOUNT --container-name reports \
  --auth-mode login --output table
```

`--auth-mode login` uses your `az login`. Without it, the CLI tries to use an account key.

For many or large files use [AzCopy](https://learn.microsoft.com/azure/storage/common/storage-use-azcopy-v10).

### 🔹 Ways to get access

| Way | Use it? |
|---|---|
| **Entra ID** with a data role | Yes, always if possible |
| **User delegation SAS**: a link with limited rights and time | For people or systems without an account |
| **Account key** | Avoid. It opens everything and has no end date |

Create a link that only reads one file and expires after an hour:

```bash
# Linux. On macOS: EXPIRY=$(date -u -v+1H '+%Y-%m-%dT%H:%MZ')
EXPIRY=$(date -u -d '+1 hour' '+%Y-%m-%dT%H:%MZ')

az storage blob generate-sas --account-name $ACCOUNT --container-name reports \
  --name 2027/01/report.txt --permissions r --expiry "$EXPIRY" \
  --https-only --as-user --auth-mode login --full-uri --output tsv
```

> 🔐 Treat such a link like a password: anyone who has it can use it until it expires.

## ♻️ 5. Protect Against Mistakes

```bash
az storage account blob-service-properties update \
  --resource-group $RG --account-name $ACCOUNT \
  --enable-versioning true \
  --enable-delete-retention true --delete-retention-days 14 \
  --enable-container-delete-retention true --container-delete-retention-days 14
```

![Animated flow: a file is overwritten and the old version is kept, then the file is deleted, and it is restored from the kept version](images/06-versioning-flow.gif)

*Versioning in action*

1. You upload `report.txt`. It is version 1.
2. Someone overwrites it. Version 1 is kept, and version 2 is now current.
3. Someone deletes the file. The old versions still exist.
4. You restore it by copying an old version back.

| Protection | Helps against |
|---|---|
| Versioning | Overwriting |
| Soft delete | Deleting files or containers |
| Immutable storage | Anyone changing the files, even administrators |
| A [lock](02-Azure-CLI-and-Resource-Groups.md) | Deleting the whole account |

Old versions also cost money, so clean them up with a lifecycle rule.

## 🔁 6. Lifecycle Rules

Save as `lifecycle.json`:

```json
{
  "rules": [
    {
      "enabled": true,
      "name": "reports",
      "type": "Lifecycle",
      "definition": {
        "filters": { "blobTypes": ["blockBlob"], "prefixMatch": ["reports/"] },
        "actions": {
          "baseBlob": {
            "tierToCool": { "daysAfterModificationGreaterThan": 30 },
            "delete": { "daysAfterModificationGreaterThan": 365 }
          },
          "version": {
            "delete": { "daysAfterCreationGreaterThan": 30 }
          }
        }
      }
    }
  ]
}
```

```bash
az storage account management-policy create \
  --resource-group $RG --account-name $ACCOUNT --policy @lifecycle.json
```

> ⚠️ This rule **deletes** files after a year. Check the prefix and the days before you use it on real data. Rules run about once a day, not immediately.

## 🏗️ 7. The Same with Terraform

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
  storage_use_azuread = true
}

variable "account_name" {
  type        = string
  description = "Unique worldwide, 3 to 24 lowercase letters and digits"
}

resource "azurerm_resource_group" "storage" {
  name     = "rg-storage-lab-tf"
  location = "centralindia"
}

resource "azurerm_storage_account" "notes" {
  name                            = var.account_name
  resource_group_name             = azurerm_resource_group.storage.name
  location                        = azurerm_resource_group.storage.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  shared_access_key_enabled       = false

  blob_properties {
    versioning_enabled = true

    delete_retention_policy {
      days = 14
    }
  }
}

resource "azurerm_storage_container" "reports" {
  name               = "reports"
  storage_account_id = azurerm_storage_account.notes.id
}
```

`storage_use_azuread = true` is needed because the account keys are turned off.

> 💡 A storage account is also the usual place for the **Terraform state** in Azure (backend `azurerm`). Turn on versioning there, and limit who can read it, because the state can contain secrets.

## 🧹 8. Clean Up

```bash
az group delete --name rg-storage-lab
rm report.txt lifecycle.json
```

## 🚑 9. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `AuthorizationPermissionMismatch` | No data role, or it isn't active yet | *Storage Blob Data ...*, then wait a few minutes |
| `KeyBasedAuthenticationNotPermitted` | Keys are turned off | `--auth-mode login` |
| `AuthorizationFailure` | The firewall of the account blocks you | Check **Networking** |
| `StorageAccountAlreadyTaken` | The name is used worldwide | Another name |
| `BlobArchived` | The file is in Archive | Change the tier, then wait for hours |

## 🧪 10. Practice

1. An accident deletes all files in a container. The account uses GRS. Are they still in the second region?
2. Logs are read often for 2 weeks, then rarely, and must be kept for 1 year. Which rules?
3. A partner without an Azure account must upload files for one day. How do you allow it?

<details>
<summary>Solutions</summary>

1. No, the deletion is copied too. Soft delete or versioning helps.
2. Start in Hot, Cool after 14 to 30 days, and delete after 365 days.
3. A user delegation SAS for one container, only with create and write rights, valid for one day.

</details>

## 🎯 11. Interview Questions

**Q1. LRS, ZRS, GRS: how do you choose?**

By the failure you must survive, and by rules about the place of data. LRS for data that can be recreated, ZRS for important data in one region, GZRS for the most critical.

**Q2. Why should you turn off account keys?**

They give full access, have no end date, and don't show *who* used them. With Entra ID, access is limited, personal and logged.

**Q3. How do you protect backups against ransomware?**

Immutable storage with a retention time, a separate subscription with other administrators, soft delete, and regular restore tests.

## 📚 12. Official References

- [Storage redundancy](https://learn.microsoft.com/azure/storage/common/storage-redundancy)
- [Access tiers](https://learn.microsoft.com/azure/storage/blobs/access-tiers-overview)
- [Data protection](https://learn.microsoft.com/azure/storage/blobs/data-protection-overview)

➡️ **Next:** [Load balancing and DNS](07-Load-Balancing-and-DNS.md)
