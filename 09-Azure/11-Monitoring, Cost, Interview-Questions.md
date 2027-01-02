# 📈 Monitoring, Cost and Interview Questions

Running something in the cloud means two questions every day: does it work, and what does it cost? The second half of this lesson prepares you for interviews.

## 👀 1. Azure Monitor

![Architecture diagram: resources send metrics and logs to Azure Monitor; metrics go to alerts, logs go to a Log Analytics workspace, and alerts use action groups to inform people](images/11-azure-monitor.png)

*From a resource to a message*

| Part | What it is | AWS |
|---|---|---|
| **Metrics** | Numbers over time, such as CPU | CloudWatch metrics |
| **Logs** in a *Log Analytics workspace* | Events that you can search | CloudWatch Logs |
| **Activity log** | Who changed which resource | CloudTrail |
| **Application Insights** | Requests, errors and times inside your application | X-Ray |
| **Alerts** and **action groups** | A rule, and who is informed | Alarms and SNS |

- Basic metrics are collected automatically and for free.
- Detailed logs are **not** collected until you turn on a *diagnostic setting* for the resource. Many people notice this only when they need the logs.
- The activity log is kept for 90 days. Send it to a workspace if you need it longer.

## 🔍 2. Search Logs with KQL

The **Kusto Query Language** is read from top to bottom. Each `|` passes the result on:

```text
AzureActivity
| where TimeGenerated > ago(1d)
| where OperationNameValue endswith "delete"
| project TimeGenerated, Caller, ResourceGroup, OperationNameValue, ActivityStatusValue
| order by TimeGenerated desc
```

This answers "who deleted something since yesterday?".

| Word | Does |
|---|---|
| `where` | Filters |
| `project` | Chooses columns |
| `summarize count() by X` | Groups and counts |
| `bin(TimeGenerated, 5m)` | Divides time into steps of 5 minutes |

For a quick answer without a workspace:

```bash
az monitor activity-log list --offset 1d \
  --query "[?contains(operationName.value, 'delete')].{time:eventTimestamp, who:caller, what:operationName.value}" \
  --output table
```

## 🔔 3. Lab: an Alert for High CPU

> 💰 Metric alerts cost a small amount per month. You need a VM, for example from [lesson 05](05-Virtual-Machines-and-Scale-Sets.md).

![Animated flow: CPU rises, Azure Monitor checks the rule every minute, the alert fires, the action group sends an email, and the alert resolves when CPU falls](images/11-alert-flow.gif)

*The life of an alert*

1. The VM sends its CPU value every minute.
2. Azure Monitor checks the rule.
3. The average is above 80% for 5 minutes, so the alert fires.
4. The action group informs the people on duty.

```bash
RG=rg-vm-lab
VM_ID=$(az vm show --resource-group $RG --name vm-web --query id --output tsv)

az monitor action-group create --resource-group $RG --name ag-oncall \
  --short-name oncall --action email admin you@example.com

AG_ID=$(az monitor action-group show --resource-group $RG --name ag-oncall --query id --output tsv)

az monitor metrics alert create --resource-group $RG --name cpu-high \
  --scopes "$VM_ID" --condition "avg Percentage CPU > 80" \
  --window-size 5m --evaluation-frequency 1m \
  --severity 2 --action "$AG_ID"
```

**Verify** by creating load on the VM for 8 minutes:

```bash
ssh azureuser@<ip> 'for i in $(seq $(nproc)); do timeout 480 sh -c "while :; do :; done" & done; wait'
```

### 🔹 Good alerts

- Alert on what **users** feel, such as errors and slow answers, more than on causes such as CPU.
- Every alert must need an action. If nobody does anything, remove it. Too many alerts are soon ignored.
- Write in the description what to do first.

## 💰 4. Keep Costs Under Control

1. **Budget with alerts.** In the portal: **Cost Management → Budgets → Add**. Set alerts at 50%, 80% and 100% of the *actual* cost, and one at 100% of the *forecast* cost.
2. **Tags** such as `environment` and `owner`, required by Azure Policy.
3. **Cost analysis** every week, grouped by service and resource group.
4. **Azure Advisor** for suggestions.

> ⚠️ A budget only informs. It doesn't stop anything, and cost data can be hours old.

### 🔹 Typical waste

```bash
# Disks that belong to no VM (this command works on one group at a time)
for group in $(az group list --query "[].name" --output tsv); do
  az disk list --resource-group "$group" \
    --query "[?diskState=='Unattached'].{name:name, group:resourceGroup, gb:diskSizeGB}" --output table
done

# Public IPs that are not used by a network card, load balancer or gateway
az network public-ip list --query "[?ipConfiguration==null && natGateway==null].{name:name, group:resourceGroup}" --output table

# VMs that are stopped but still billed
az vm list --show-details --query "[?powerState=='VM stopped'].{name:name, group:resourceGroup}" --output table
```

> ⚠️ Look at each result before you delete it. An unattached disk can be the only copy of important data. Make a snapshot first if you aren't sure.

| Waste | Solution |
|---|---|
| Machines too large | Resize after measuring |
| Test systems at night and on weekends | Automatic shutdown |
| Everything at the full price | Reservations or savings plans for the constant part |
| Too many logs | Shorter retention, collect less |
| Traffic between regions | Keep things that talk to each other together |

## 📜 5. Azure Policy

RBAC decides **who** may do something. Policy decides **what** is allowed, for everyone:

- Only the regions `centralindia` and `southindia`
- Every resource needs the tag `owner`
- No public access to storage

Start with the effect `Audit`, which only reports. Change to `Deny` when you know what it would block.

## 🟢 6. Interview: Basics

**Q1. Explain the hierarchy of Azure.**

Tenant, management groups, subscriptions, resource groups, resources. Access and policies are inherited downwards.

**Q2. What is the difference between RBAC and Azure Policy?**

RBAC: who may do what. Policy: which settings are allowed, no matter who asks.

**Q3. Region, zone, region pair?**

An area; separate data centres in it; two regions linked for some recovery features. Zones protect against a data centre failure, a second region against a regional failure.

**Q4. How do applications sign in without a password?**

With managed identities in Azure, and with workload identity federation from outside.

## 🟡 7. Interview: Practice

**Q5. A VM has no internet access, although the NSG allows everything outgoing. Why?**

New subnets are private. It needs an explicit way out, normally a NAT gateway.

**Q6. You are Owner of a storage account but can't read a file. Why?**

Reading is a data action. It needs a role such as Storage Blob Data Reader.

**Q7. How do you publish a web application for users worldwide?**

Front Door with WAF, the application in two regions, a database with a replica in the second region, and a tested failover.

**Q8. How do you split production and test?**

Separate subscriptions under management groups, with different access, policies and budgets. Networks separate too.

**Q9. Terraform or Bicep?**

Bicep is made only for Azure, supports new features quickly and needs no state file. Terraform works with many providers and has a large community, but its state must be stored safely. The best choice is usually what the team already uses.

## 🔴 8. Interview: Scenarios

**Q10. The bill doubled this month. What do you do?**

Cost analysis by service, then by resource, compared with last month. Look in the activity log for who created it and why. Fix it, and then set budgets and policies, so that you notice earlier next time.

**Q11. Someone deleted a production resource group. What now?**

Find out from the activity log what is gone. Create the infrastructure again from code, and restore data from backups and soft delete, if they were stored elsewhere. Then add locks, fewer rights, and recovery tests.

**Q12. The application is slow since this morning.**

What changed: deployment, load, a configuration? Use Application Insights to see where the time is lost: in the application, the database or another service. Compare with yesterday. If a deployment is the cause, roll back first and analyse later.

**Q13. Move 50 servers from your data centre to Azure. Your plan?**

List and measure them, with Azure Migrate. Decide for each: remove, move as it is, move to a managed service, or rebuild. First build the network, access and policies. Then start with an unimportant system and move in groups, always with a way back.

**Q14. Design a secure three-tier application.**

Front Door or Application Gateway with WAF; application in a private subnet in several zones; database with a private endpoint; managed identities; secrets in Key Vault; NSGs between the layers; logs in a central workspace; all of it in Terraform.

## ⚡ 9. Quick Reference

| Task | Command |
|---|---|
| Which subscription? | `az account show --output table` |
| Everything in a group | `az resource list --resource-group <group> --output table` |
| Who has access? | `az role assignment list --scope <id> --include-inherited --output table` |
| Stop paying for a VM | `az vm deallocate --resource-group <group> --name <vm>` |
| Run a command in a VM | `az vm run-command invoke ...` |
| Cluster access | `az aks get-credentials --resource-group <group> --name <cluster>` |
| Who changed it? | `az monitor activity-log list --resource-group <group> --offset 1d` |
| Limits | `az vm list-usage --location <region> --output table` |

## 🧪 10. Final Exercise

Build with Terraform, in one resource group:

1. A VNet with a web and a data subnet, NSGs and a NAT gateway
2. A scale set with two machines behind a load balancer
3. A storage account that the machines read with a managed identity
4. An alert and a budget

Then destroy everything, and check with `az resource list` and Cost Management that nothing is left. Explain the design to someone in five minutes.

## 📚 11. Official References

- [Azure Monitor](https://learn.microsoft.com/azure/azure-monitor/fundamentals/overview) and [KQL](https://learn.microsoft.com/kusto/query/)
- [Cost Management](https://learn.microsoft.com/azure/cost-management-billing/)
- [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/)
- [Azure Policy](https://learn.microsoft.com/azure/governance/policy/overview)

➡️ **Back to:** [Azure lesson overview](README.md)
