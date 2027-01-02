# 🖥️ Virtual Machines and Scale Sets

A **virtual machine (VM)** gives you full control of an operating system, and also the work that comes with it: updates, security and backups. You will create one safely, then see how scale sets run many.

## 🤔 1. Do You Need a VM?

| You want to | Better choice |
|---|---|
| Run a web application without managing servers | App Service, Container Apps |
| Run many containers | AKS (lesson 09) |
| Run short tasks on events | Functions |
| Use special software, old systems, full control | **VM** |

## 🧱 2. What Belongs to a VM

![Diagram: a VM with its network card in a subnet, an OS disk and a data disk, a managed identity and a network security group](images/05-vm-parts.png)

*A VM is several resources*

Each part is its own resource with its own price. If you delete only the VM, its disks and public IP can remain and cost money.

### 🔹 Sizes

A name such as `Standard_D4as_v5` can be read:

| Part | Meaning |
|---|---|
| `D` | Family: **B** = low cost with bursts, **D** = general, **E** = much memory, **F** = compute, **N** = GPU |
| `4` | vCPUs |
| `a` | AMD processor; `p` means ARM |
| `s` | Supports premium disks |
| `v5` | Generation |

B sizes collect credits while they are idle and use them under load. They are fine for practice and small servers, but not for constant load.

### 🔹 Disks

| Type | Use |
|---|---|
| Standard HDD | Rarely used data |
| Standard SSD | Tests, small web servers |
| Premium SSD | Production |
| Ultra / Premium SSD v2 | Databases with very high demands |

> ⚠️ Some sizes also have a **temporary disk**. Its content is lost when the VM moves or is deallocated. Never store important data there.

## 🧪 3. Lab: a Web Server

> 💰 A VM, its disk and its public IP cost money while they exist. Delete the lab when you finish. Free offers are limited to certain sizes; check the [free account page](https://azure.microsoft.com/free/).

```bash
RG=rg-vm-lab
LOC=centralindia
az group create --name $RG --location $LOC

# Is the size available here? An empty result or a restriction means: choose another
az vm list-skus --location $LOC --size Standard_B2ats --output table
```

Save as `cloud-init.yaml`. It runs at the first start, so that nobody has to install anything by hand:

```yaml
#cloud-config
package_update: true
packages:
  - nginx
write_files:
  - path: /var/www/html/index.html
    content: |
      <h1>Hello from Azure</h1>
runcmd:
  - systemctl enable --now nginx
```

```bash
MY_IP=$(curl -s https://api.ipify.org)

az vm create \
  --resource-group $RG --name vm-web \
  --image Ubuntu2404 --size Standard_B2ats_v2 \
  --admin-username azureuser --generate-ssh-keys \
  --public-ip-sku Standard \
  --nsg-rule NONE \
  --assign-identity \
  --custom-data cloud-init.yaml

az network nsg rule create --resource-group $RG --nsg-name vm-webNSG \
  --name allow-ssh-me --priority 100 --access Allow --direction Inbound \
  --protocol Tcp --source-address-prefixes "$MY_IP/32" --destination-port-ranges 22

az network nsg rule create --resource-group $RG --nsg-name vm-webNSG \
  --name allow-http --priority 110 --access Allow --direction Inbound \
  --protocol Tcp --source-address-prefixes Internet --destination-port-ranges 80
```

- `--generate-ssh-keys` uses your key in `~/.ssh`, or creates one. Passwords are not used.
- `--nsg-rule NONE` prevents the default rule that opens SSH to the **whole internet**.
- `--assign-identity` gives the VM a managed identity ([lesson 03](03-Entra-ID%2C%20RBAC%2C%20Managed-Identities.md)).

**Verify** (cloud-init may need two minutes):

```bash
IP=$(az vm show --show-details --resource-group $RG --name vm-web --query publicIps --output tsv)
curl "http://$IP"
ssh azureuser@"$IP" 'cloud-init status --wait; systemctl is-active nginx'
```

If SSH isn't allowed, you can still run a command through Azure:

```bash
az vm run-command invoke --resource-group $RG --name vm-web \
  --command-id RunShellScript --scripts "systemctl status nginx --no-pager"
```

## 💸 4. Stopped Is Not Always Free

![Animated flow: shutting down inside the operating system leaves the VM stopped but billed; deallocating it from Azure ends compute billing, while disks are still billed](images/05-vm-states-flow.gif)

*Two ways to stop, two different bills*

1. The VM runs: you pay for compute and disks.
2. `sudo shutdown` inside the VM: *Stopped*. Compute is **still billed**, because the hardware stays reserved.
3. `az vm deallocate`: *Stopped (deallocated)*. Compute is no longer billed.
4. Disks, and a static public IP, are billed until you delete them.

```bash
az vm deallocate --resource-group $RG --name vm-web
az vm list --resource-group $RG --show-details --query "[].{name:name, state:powerState}" --output table
az vm start --resource-group $RG --name vm-web
```

Set an automatic shutdown for practice machines (the time is UTC):

```bash
az vm auto-shutdown --resource-group $RG --name vm-web --time 1800
```

### 🔹 Cheaper in the long run

| Option | Saves | Condition |
|---|---|---|
| Right size | Often the most | Check CPU and memory use first |
| Reservation or savings plan | Much | You commit for 1 or 3 years |
| **Spot** | Very much | Azure can take the VM back at any time with a 30-second warning |

## 🛟 5. Availability

| Protection against | Use |
|---|---|
| Failure of one server or rack | Availability set (older designs) |
| Failure of a data centre | VMs in **different zones** |
| Failure of a region | A second region |
| Deleted or damaged data | **Azure Backup**. None of the others helps here |

One VM is always a single point of failure, no matter how large.

## 📈 6. Virtual Machine Scale Sets

A **scale set** manages a group of VMs, and adds or removes machines depending on the load. It is the equivalent of an Auto Scaling group.

Microsoft recommends the **Flexible** mode for new scale sets.

```bash
az vmss create \
  --resource-group $RG --name vmss-web \
  --orchestration-mode Flexible \
  --image Ubuntu2404 --vm-sku Standard_B2ats_v2 \
  --instance-count 2 --zones 1 2 \
  --admin-username azureuser --generate-ssh-keys \
  --custom-data cloud-init.yaml

az monitor autoscale create --resource-group $RG \
  --resource vmss-web --resource-type Microsoft.Compute/virtualMachineScaleSets \
  --name autoscale-web --min-count 2 --max-count 4 --count 2

az monitor autoscale rule create --resource-group $RG --autoscale-name autoscale-web \
  --condition "Percentage CPU > 70 avg 5m" --scale out 1

az monitor autoscale rule create --resource-group $RG --autoscale-name autoscale-web \
  --condition "Percentage CPU < 30 avg 5m" --scale in 1
```

- Always create **both** rules. Without the second one, the group only grows.
- Keep a distance between the limits (70 and 30), or machines are added and removed all the time.
- Machines come and go, so they must not store data. Put files in Storage and sessions in a database or cache.

> 💡 The region must have zones. If not, leave out `--zones`.

> ⚠️ In a private subnet the machines need an explicit way out, such as a NAT gateway, or cloud-init can't install nginx. See [lesson 04](04-Virtual-Networks-and-NSGs.md). If the page is missing on new machines, check this first.

## 🏗️ 7. The VM with Terraform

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

variable "subnet_id" {
  type        = string
  description = "ID of the subnet, for example snet-web from lesson 04"
}

resource "azurerm_resource_group" "vm" {
  name     = "rg-vm-lab-tf"
  location = "centralindia"
}

resource "azurerm_network_interface" "web" {
  name                = "nic-web"
  location            = azurerm_resource_group.vm.location
  resource_group_name = azurerm_resource_group.vm.name

  ip_configuration {
    name                          = "internal"
    subnet_id                     = var.subnet_id
    private_ip_address_allocation = "Dynamic"
  }
}

resource "azurerm_linux_virtual_machine" "web" {
  name                  = "vm-web"
  location              = azurerm_resource_group.vm.location
  resource_group_name   = azurerm_resource_group.vm.name
  size                  = "Standard_B2ats_v2"
  admin_username        = "azureuser"
  network_interface_ids = [azurerm_network_interface.web.id]
  custom_data           = filebase64("${path.module}/cloud-init.yaml")

  admin_ssh_key {
    username   = "azureuser"
    public_key = file("~/.ssh/id_rsa.pub")
  }

  identity {
    type = "SystemAssigned"
  }

  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "StandardSSD_LRS"
  }

  source_image_reference {
    publisher = "Canonical"
    offer     = "ubuntu-24_04-lts"
    sku       = "server"
    version   = "latest"
  }
}
```

This VM has only a private address, so it needs a NAT gateway to install nginx ([lesson 04](04-Virtual-Networks-and-NSGs.md)).

> ⚠️ Changing `custom_data` **replaces the VM**. Look for `must be replaced` in the plan.

## 🧹 8. Clean Up

```bash
az group delete --name rg-vm-lab
```

## 🚑 9. Troubleshooting

| Problem | Check |
|---|---|
| `SkuNotAvailable` | Another size, zone or region |
| `QuotaExceeded` | `az vm list-usage --location centralindia --output table`, then request more |
| SSH times out | NSG, your own IP may have changed, public IP |
| SSH: `Permission denied (publickey)` | User name, and the right key with `ssh -i` |
| The web page doesn't answer | `cloud-init status --long`, then `/var/log/cloud-init-output.log` |
| The VM doesn't start | **Boot diagnostics** and the serial console in the portal |

## 🧪 10. Practice

1. Why is `--nsg-rule NONE` in the command?
2. The VM is shown as *Stopped*, without *(deallocated)*. What does that mean for the bill?
3. Your scale set has a rule for more than 60% and one for less than 55%. What may happen?

<details>
<summary>Solutions</summary>

1. By default, the command creates a rule that allows SSH from everywhere.
2. Compute is still billed. Use `az vm deallocate`.
3. Flapping: after a machine is added, the average falls below 55%, a machine is removed, the load rises again, and so on. Increase the distance.

</details>

## 🎯 11. Interview Questions

**Q1. What is the difference between an availability set and availability zones?**

A set spreads VMs over racks in one data centre. Zones are separate data centres. Zones protect against more.

**Q2. How do you reduce the cost of VMs?**

Measure and choose the right size, deallocate when unused, commit for a constant base load, and use Spot for work that can be interrupted.

**Q3. How do you patch 100 VMs?**

Azure Update Manager for existing machines. Better: build a new image, and let a scale set replace the machines step by step.

## 📚 12. Official References

- [Virtual machines](https://learn.microsoft.com/azure/virtual-machines/) and [sizes](https://learn.microsoft.com/azure/virtual-machines/sizes/overview)
- [VM states and billing](https://learn.microsoft.com/azure/virtual-machines/states-billing)
- [Scale sets](https://learn.microsoft.com/azure/virtual-machine-scale-sets/overview)

➡️ **Next:** [Storage accounts](06-Storage-Accounts.md)
