# 🌐 Virtual Networks, Subnets and Network Security Groups

A **virtual network (VNet)** is your private network in Azure. This lesson builds one with a public and a private part, and controls which traffic is allowed.

## 🧱 1. The Parts

![Network diagram: a VNet with a web subnet and a database subnet, each with a security group; the internet reaches only the web subnet, and a NAT gateway gives the database subnet outgoing access](images/04-vnet-architecture.png)

*A simple, safe network*

| Part | What it does | AWS |
|---|---|---|
| **VNet** | Private address range in one region | VPC |
| **Subnet** | Part of it. Covers **all zones** of the region | Subnet (one zone only) |
| **Network security group (NSG)** | Allows or denies traffic | Security group and network ACL |
| **Route table** | Where traffic goes | Route table |
| **NAT gateway** | Outgoing internet access without being reachable | NAT gateway |
| **Peering** | Connects two VNets | VPC peering |
| **Private endpoint** | A private address for a service such as Storage | Interface endpoint |

There is no "internet gateway" to create. A machine is reachable from outside only if it has a public IP or stands behind a load balancer, **and** an NSG allows the traffic.

## 🔢 2. Plan the Addresses

```text
VNet      10.10.0.0/16     65,536 addresses
├─ web    10.10.1.0/24        256 addresses, 251 usable
└─ data   10.10.2.0/24        256 addresses, 251 usable
```

- Azure keeps **five** addresses in every subnet: the first four and the last one.
- Ranges of networks that you want to connect later must not overlap. This is hard to repair, so plan them together, including your office network.
- Leave space. AKS in particular can need many addresses.

More about CIDR is in the [AWS networking notes](../08-AWS/README.md).

## 🚪 3. Outgoing Internet Access Is No Longer Automatic

> ⚠️ **Older tutorials are wrong here.** VMs used to get internet access without any setup ("default outbound access"). In new virtual networks created in the portal, or with API versions released after **31 March 2026**, subnets are **private**. A VM without an explicit way out can't even run `apt update`. ([Details](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access))

| Way out | Use it for |
|---|---|
| **NAT gateway** | The normal choice for private subnets |
| Public IP on the VM | One machine, practice |
| Load balancer with an outbound rule | If you already have one |
| Firewall | Central control in large companies |

Existing networks keep working as before. Still, add an explicit way out, because the automatic address can change at any time.

## 🛡️ 4. Network Security Groups

An NSG is a list of rules. It can be attached to a subnet, to the network card of a VM, or to both.

| Rule part | Example |
|---|---|
| Priority | `100`. 100 to 4096; the **lowest number is checked first**, and the first match decides |
| Direction | Inbound or outbound |
| Source and destination | `10.10.1.0/24`, `Internet`, `VirtualNetwork` |
| Port and protocol | `443`, TCP |
| Action | Allow or Deny |

Every NSG has default rules. The important ones are:

| Default rule | Effect |
|---|---|
| `AllowVNetInBound` (65000) | Everything inside the VNet may talk to each other |
| `AllowAzureLoadBalancerInBound` (65001) | Health checks work |
| `DenyAllInBound` (65500) | Everything else from outside is blocked |
| `AllowInternetOutBound` (65001) | Outgoing traffic is allowed |

- NSGs are **stateful**: the answer to an allowed request is always allowed.
- If both the subnet and the network card have an NSG, **both** must allow the traffic.
- The first default rule means that your web server can reach every port of your database. To separate them you need your own rules, as in the lab.

![Animated flow: a request to port 443 is compared with rules in priority order until the first match decides](images/04-nsg-rules-flow.gif)

*How an NSG decides about a request from the internet to port 22*

1. A request for port 22 arrives from the internet.
2. Rule 100 allows port 443 only. It doesn't match.
3. The default rule 65000 is for traffic inside the VNet. It doesn't match.
4. Rule 65500 matches everything and denies it.

## 🧪 5. Lab: Two Subnets with Rules

> 💰 VNets, subnets and NSGs are free. A **NAT gateway costs money per hour**, even without traffic, and so does its public IP. Delete the lab at the end.

```bash
RG=rg-net-lab
LOC=centralindia
az group create --name $RG --location $LOC

az network vnet create --resource-group $RG --name vnet-shop \
  --address-prefixes 10.10.0.0/16

az network nsg create --resource-group $RG --name nsg-web
az network nsg create --resource-group $RG --name nsg-data
```

Rules: the internet may reach the web subnet on 443, and only the web subnet may reach the database on 5432:

```bash
az network nsg rule create --resource-group $RG --nsg-name nsg-web \
  --name allow-https --priority 100 --direction Inbound --access Allow \
  --protocol Tcp --source-address-prefixes Internet --destination-port-ranges 443

az network nsg rule create --resource-group $RG --nsg-name nsg-data \
  --name allow-postgres-from-web --priority 100 --direction Inbound --access Allow \
  --protocol Tcp --source-address-prefixes 10.10.1.0/24 --destination-port-ranges 5432

az network nsg rule create --resource-group $RG --nsg-name nsg-data \
  --name deny-other-vnet --priority 200 --direction Inbound --access Deny \
  --protocol '*' --source-address-prefixes VirtualNetwork --destination-port-ranges '*'
```

Subnets, and a NAT gateway for the private one:

```bash
az network public-ip create --resource-group $RG --name pip-nat \
  --sku Standard --allocation-method Static

az network nat gateway create --resource-group $RG --name nat-shop \
  --public-ip-addresses pip-nat

az network vnet subnet create --resource-group $RG --vnet-name vnet-shop \
  --name snet-web --address-prefixes 10.10.1.0/24 \
  --network-security-group nsg-web --default-outbound-access false

az network vnet subnet create --resource-group $RG --vnet-name vnet-shop \
  --name snet-data --address-prefixes 10.10.2.0/24 \
  --network-security-group nsg-data --nat-gateway nat-shop \
  --default-outbound-access false
```

**Verify:**

```bash
az network vnet subnet list --resource-group $RG --vnet-name vnet-shop --output table
az network nsg rule list --resource-group $RG --nsg-name nsg-data \
  --include-default --output table
```

> ⚠️ **Never allow port 22 or 3389 from `Internet`.** Attackers scan for them all the time. Use Azure Bastion, a VPN, or only your own address.

## 🔗 6. Connecting Networks and Services

- **Peering** connects two VNets through Microsoft's network. It is **not transitive**: if A is connected to B, and B to C, A can't reach C. Large companies use a *hub and spoke* design: shared services in the middle, one VNet for each application around it.
- **VPN gateway** or **ExpressRoute** connects your office or data centre.
- **Private endpoint** gives a service such as Storage or a database a private address in your VNet. You can then turn off its public access.

> 💡 A private endpoint needs the right DNS, a *private DNS zone* such as `privatelink.blob.core.windows.net`. If the name still resolves to a public address, this zone is missing or not linked to the VNet. It is the most common mistake here.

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
}

resource "azurerm_resource_group" "net" {
  name     = "rg-net-lab-tf"
  location = "centralindia"
}

resource "azurerm_virtual_network" "shop" {
  name                = "vnet-shop"
  address_space       = ["10.10.0.0/16"]
  location            = azurerm_resource_group.net.location
  resource_group_name = azurerm_resource_group.net.name
}

resource "azurerm_subnet" "web" {
  name                            = "snet-web"
  resource_group_name             = azurerm_resource_group.net.name
  virtual_network_name            = azurerm_virtual_network.shop.name
  address_prefixes                = ["10.10.1.0/24"]
  default_outbound_access_enabled = false
}

resource "azurerm_network_security_group" "web" {
  name                = "nsg-web"
  location            = azurerm_resource_group.net.location
  resource_group_name = azurerm_resource_group.net.name

  security_rule {
    name                       = "allow-https"
    priority                   = 100
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "443"
    source_address_prefix      = "Internet"
    destination_address_prefix = "*"
  }
}

resource "azurerm_subnet_network_security_group_association" "web" {
  subnet_id                 = azurerm_subnet.web.id
  network_security_group_id = azurerm_network_security_group.web.id
}
```

Don't forget the last block. An NSG that isn't attached to anything protects nothing.

## 🧹 8. Clean Up

```bash
az group delete --name rg-net-lab
```

## 🚑 9. Troubleshooting

| Symptom | Check |
|---|---|
| A VM isn't reachable | Public IP? NSG on the subnet **and** the network card? Does the service listen? |
| `apt update` hangs | No way out: NAT gateway or public IP missing |
| Two peered VNets can't talk | Is the peering *Connected* on both sides? NSG? |
| A service name resolves to a public address | The private DNS zone isn't linked |

Azure tells you which rule decides:

```bash
az network watcher test-ip-flow --resource-group <group> --vm <vm> \
  --direction Inbound --protocol TCP \
  --local 10.10.1.4:22 --remote 203.0.113.10:50000
```

## 🧪 10. Practice

1. How many machines fit in a `/28` subnet in Azure?
2. Rule 200 denies port 443 from the internet, and rule 300 allows it. What happens?
3. Your database VM can't download updates, and it must not be reachable from outside. What is missing?

<details>
<summary>Solutions</summary>

1. 16 minus 5 = 11.
2. Denied. 200 is checked first, and the first match decides.
3. A NAT gateway on its subnet. It allows outgoing connections only.

</details>

## 🎯 11. Interview Questions

**Q1. What is the difference between an NSG and Azure Firewall?**

An NSG filters by address, port and protocol, and is free. Azure Firewall is a central, paid service that can also filter by domain name and detect threats. Many companies use both.

**Q2. How do Azure subnets differ from AWS subnets?**

An Azure subnet covers all zones of the region. In AWS, it belongs to one zone. In Azure you choose the zone for each resource.

**Q3. How do you make a database reachable only from your application?**

Private endpoint or network integration, public access off, an NSG that allows only the application's subnet, and in addition sign-in with a managed identity.

## 📚 12. Official References

- [Virtual networks](https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview) and [NSGs](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
- [Default outbound access](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)
- [Private endpoints](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)

➡️ **Next:** [Virtual machines and scale sets](05-Virtual-Machines-and-Scale-Sets.md)
