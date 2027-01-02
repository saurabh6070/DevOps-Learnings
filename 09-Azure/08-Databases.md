# 🛢️ Databases in Azure

Running a database well is hard work: updates, backups, failover. With a managed database, Azure does these jobs. This lesson helps you choose one, run it, and, most importantly, restore it.

## 🧭 1. Which Database?

| Service | For | AWS |
|---|---|---|
| **Azure SQL Database** | New applications with SQL Server technology | RDS / Aurora |
| **SQL Managed Instance** | Moving an existing SQL Server with few changes | RDS for SQL Server |
| **Azure Database for PostgreSQL / MySQL** | Open-source databases | RDS |
| **Cosmos DB** | NoSQL, worldwide, very fast | DynamoDB |
| **Managed Redis** | Cache in memory | ElastiCache |
| Database on a VM | Only if you need something the services don't offer | Database on EC2 |

| | Managed service | On a VM |
|---|---|---|
| Updates, backups | Azure | You |
| Failover | One setting | You build it |
| Access to the operating system | No | Yes |
| You still do | Schema, queries, indexes, access, **restore tests** | Everything |

## 🧱 2. High Availability, Replicas and Backups

These three are often confused, but each solves a different problem:

![Diagram: an application writes to the primary database, which keeps a synchronous standby in another zone, an asynchronous read replica, and automatic backups](images/08-database-protection.png)

*Three kinds of protection*

| | Solves | Doesn't help with |
|---|---|---|
| **High availability** (standby in another zone) | The server or zone fails | Deleted data: the mistake is copied immediately |
| **Read replica** (asynchronous) | Too many read queries; can also help after a region failure | Deleted data |
| **Backup** with point-in-time restore | Deleted or wrong data | Short outages: a restore takes time |

Two numbers describe your goal:

- **RPO:** how much data may be lost, for example 5 minutes?
- **RTO:** how long may it take until it works again, for example 1 hour?

## 🧪 3. Lab: PostgreSQL

> 💰 The server costs money per hour, and its storage also while it is stopped. Delete the lab when you finish.

> ⚠️ This lab uses a public address with a firewall rule for your IP only. In production use private access through a VNet.

```bash
RG=rg-db-lab
SERVER=psql-notes-$RANDOM$RANDOM        # Unique worldwide
MY_IP=$(curl -s https://api.ipify.org)
az group create --name $RG --location centralindia

read -rs DB_PASSWORD                    # Type a strong password, then Enter

az postgres flexible-server create \
  --resource-group $RG --name $SERVER --location centralindia \
  --tier Burstable --sku-name Standard_B1ms --storage-size 32 \
  --version 17 \
  --admin-user pgadmin --admin-password "$DB_PASSWORD" \
  --backup-retention 7 \
  --public-access "$MY_IP"
```

- **Burstable** is for tests. Production uses *General Purpose* or *Memory Optimized*.
- `--public-access 0.0.0.0` in some examples allows **every** Azure customer's services to reach your server. Don't use it.

Connect. The connection must be encrypted:

```bash
export PGPASSWORD="$DB_PASSWORD"
psql "host=$SERVER.postgres.database.azure.com user=pgadmin dbname=postgres sslmode=require"
```

```sql
CREATE TABLE orders (id serial PRIMARY KEY, item text, created timestamptz DEFAULT now());
INSERT INTO orders (item) VALUES ('book'), ('pen');
SELECT * FROM orders;
```

> 🔐 Better than a password is sign-in with **Entra ID**. People use their own account and applications a managed identity. Then there is no database password that could leak.

## ⏪ 4. Restore After a Mistake

![Animated flow: data is deleted by mistake, you note the time, restore to a new server from just before it, check the data, and copy it back or switch the application](images/08-restore-flow.gif)

*Point-in-time restore*

1. Someone deletes data at 10:15.
2. You choose a time just before, 10:14.
3. Azure creates a **new** server with the state of 10:14.
4. You check the data there.
5. You copy the missing rows back, or point the application to the new server.

Wait a few minutes after creating the table, so that a backup exists. Then note the time and make the mistake:

```bash
RESTORE_TIME=$(date -u '+%Y-%m-%dT%H:%M:%SZ'); echo "$RESTORE_TIME"
sleep 60
psql "host=$SERVER.postgres.database.azure.com user=pgadmin dbname=postgres sslmode=require" \
  -c "DELETE FROM orders;"

az postgres flexible-server restore \
  --resource-group $RG --name $SERVER-restored \
  --source-server $SERVER --restore-time "$RESTORE_TIME"
```

Firewall rules may be missing on the new server, so add your address before you check. The parameters of this command changed between CLI versions; look at `--help` if it is refused:

```bash
az postgres flexible-server firewall-rule create --help
```

**Verify:** connect to `$SERVER-restored` and run `SELECT * FROM orders;`. Both rows are there.

> 💡 Write down how long the restore took. This is your real RTO, and for a large database it is much longer.

> ⚠️ Backups belong to the server. **If you delete the server, you can lose them too.** Protect production with a [lock](02-Azure-CLI-and-Resource-Groups.md) and, for long-term storage, with Azure Backup or your own exports.

## 💸 5. Cost

```bash
az postgres flexible-server stop --resource-group $RG --name $SERVER
```

- While it is stopped, you pay only for storage and backups.
- Azure **starts it again automatically after 7 days**. So stopping isn't a way to keep a server for months.
- High availability roughly doubles the price, because a second server is running.
- Azure SQL Database has a free monthly allowance, which is good for practice. See the [free offer](https://learn.microsoft.com/azure/azure-sql/database/free-offer).

## 🌌 6. Cosmos DB in Short

A NoSQL database that can be spread over many regions. Two decisions matter most:

1. **Partition key.** It decides how data is spread. Choose a value with many different entries that is in most queries, such as `customerId`. A bad key, such as `country`, sends all the load to one place. It is hard to change later.
2. **Consistency.** From *Strong* (always the newest data, slower) to *Eventual* (fast, possibly old data). The default, *Session*, means that you always see your own changes.

You pay for **request units (RU)**. A search by ID and partition key costs about 1 RU, and a search through all data can cost thousands.

## 🏗️ 7. PostgreSQL with Terraform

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

variable "server_name" {
  type        = string
  description = "Unique worldwide"
}

variable "admin_password" {
  type      = string
  sensitive = true
}

resource "azurerm_resource_group" "db" {
  name     = "rg-db-lab-tf"
  location = "centralindia"
}

resource "azurerm_postgresql_flexible_server" "shop" {
  name                          = var.server_name
  resource_group_name           = azurerm_resource_group.db.name
  location                      = azurerm_resource_group.db.location
  version                       = "17"
  sku_name                      = "B_Standard_B1ms"
  storage_mb                    = 32768
  backup_retention_days         = 7
  public_network_access_enabled = false
  administrator_login           = "pgadmin"
  administrator_password        = var.admin_password

  lifecycle {
    ignore_changes  = [zone]
    prevent_destroy = true
  }
}
```

- `prevent_destroy` stops Terraform from deleting the database by mistake. Remove it before `terraform destroy` in the lab.
- `sensitive` only hides the password on the screen. It is still in the **state file**, so protect that file.

## 🧹 8. Clean Up

```bash
unset PGPASSWORD DB_PASSWORD
az group delete --name rg-db-lab
```

## 🚑 9. Troubleshooting

| Symptom | Check |
|---|---|
| Connection times out | Firewall rule; has your own IP changed? |
| `no pg_hba.conf entry ... no encryption` | Add `sslmode=require` |
| `too many connections` | Use a connection pool (PgBouncer is built in for larger tiers) |
| Suddenly slow on Burstable | CPU credits are used up. Choose another tier |
| The name doesn't resolve with private access | Private DNS zone isn't linked to the VNet |

## 🧪 10. Practice

1. High availability is on, and someone runs `DELETE` without `WHERE`. Does the standby help?
2. The business says: "at most 15 minutes of data loss, and back within 2 hours". What are RPO and RTO? How do you prove that you reach them?
3. Why does a restore create a new server instead of changing the old one?

<details>
<summary>Solutions</summary>

1. No. The deletion is on the standby at once. You need a point-in-time restore.
2. RPO 15 minutes, RTO 2 hours. By a real restore test with the full amount of data, repeated regularly.
3. So that you can check first, compare both states, and lose nothing that was written after the mistake.

</details>

## 🎯 11. Interview Questions

**Q1. When do you run a database on a VM?**

Only if you need operating system access, special extensions or a version that the service doesn't offer. Otherwise the managed service saves work and risk.

**Q2. What is the difference between high availability and backup?**

High availability keeps the service running when hardware fails. A backup brings back earlier data. You need both.

**Q3. How does your application sign in to the database safely?**

With a managed identity and Entra ID sign-in, over a private connection, with only the rights it needs. Not as administrator.

## 📚 12. Official References

- [Azure Database for PostgreSQL](https://learn.microsoft.com/azure/postgresql/flexible-server/overview)
- [Backup and restore](https://learn.microsoft.com/azure/postgresql/flexible-server/concepts-backup-restore)
- [Azure SQL](https://learn.microsoft.com/azure/azure-sql/) and [Cosmos DB](https://learn.microsoft.com/azure/cosmos-db/introduction)

➡️ **Next:** [Container registry and Kubernetes](09-ACR-and-AKS.md)
