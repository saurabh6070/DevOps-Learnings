# ⚖️ Load Balancing and DNS

One server fails sooner or later. A load balancer spreads requests over several servers and leaves out the broken ones. Azure has four services for this, and choosing the right one is a popular interview question.

## 🧭 1. Four Services

| Service | Works with | Area | AWS |
|---|---|---|---|
| **Load Balancer** | TCP and UDP (layer 4) | One region | Network Load Balancer |
| **Application Gateway** | HTTP and HTTPS (layer 7) | One region | Application Load Balancer |
| **Front Door** | HTTP and HTTPS, with cache | Worldwide | CloudFront with Global Accelerator |
| **Traffic Manager** | Only DNS answers | Worldwide | Route 53 routing policies |

![Decision diagram: for HTTP traffic choose Front Door for worldwide users or Application Gateway for one region; for other traffic choose Traffic Manager worldwide or Load Balancer for one region](images/07-choose-load-balancer.png)

*Which one do I need?*

Ask two questions: is it HTTP, and is it worldwide or in one region?

They are often combined: Front Door for users worldwide, and in each region an Application Gateway in front of the servers.

> ⚠️ **Retired services.** *Basic Load Balancer* ended on 30 September 2025 and *Application Gateway v1* on 28 April 2026. Use the **Standard** load balancer and the **v2** gateway, even if an older tutorial shows something else.

## 🧱 2. How a Load Balancer Works

![Animated flow: a user reaches the frontend IP, the rule picks a healthy server from the backend pool, and a server that fails its health probe gets no more traffic](images/07-load-balancer-flow.gif)

*A request and a broken server*

1. A user calls the frontend address.
2. The rule chooses a healthy server, here VM 1.
3. The health probe asks every server regularly.
4. VM 2 doesn't answer, so it gets no new requests.

| Part | Meaning |
|---|---|
| Frontend IP | The address that users see |
| Backend pool | The servers |
| Health probe | Checks each server |
| Rule | Port outside → port inside |

> 💡 Use an HTTP probe with a page such as `/health`, not only a TCP check. An application can accept connections and still return only errors.

## 🧪 3. Lab: Two Web Servers

> 💰 Two VMs, a load balancer and public IPs cost money per hour. Delete the lab when you finish.

You need `cloud-init.yaml` from [lesson 05](05-Virtual-Machines-and-Scale-Sets.md). To see which server answers, replace its `runcmd` part with:

```yaml
runcmd:
  - sh -c 'echo "<h1>$(hostname)</h1>" > /var/www/html/index.html'
  - systemctl enable --now nginx
```

```bash
RG=rg-lb-lab
az group create --name $RG --location centralindia

az network vnet create --resource-group $RG --name vnet-lb \
  --address-prefixes 10.20.0.0/16 --subnet-name snet-web --subnet-prefixes 10.20.1.0/24

az network nsg create --resource-group $RG --name nsg-web
az network nsg rule create --resource-group $RG --nsg-name nsg-web \
  --name allow-http --priority 100 --direction Inbound --access Allow \
  --protocol Tcp --source-address-prefixes Internet --destination-port-ranges 80

# A way out for the servers, so that they can install nginx
az network public-ip create --resource-group $RG --name pip-nat --sku Standard
az network nat gateway create --resource-group $RG --name nat-web --public-ip-addresses pip-nat
az network vnet subnet update --resource-group $RG --vnet-name vnet-lb --name snet-web \
  --network-security-group nsg-web --nat-gateway nat-web
```

The load balancer:

```bash
az network public-ip create --resource-group $RG --name pip-lb --sku Standard

az network lb create --resource-group $RG --name lb-web --sku Standard \
  --public-ip-address pip-lb --frontend-ip-name front --backend-pool-name pool-web

az network lb probe create --resource-group $RG --lb-name lb-web --name probe-http \
  --protocol Http --port 80 --path /

az network lb rule create --resource-group $RG --lb-name lb-web --name rule-http \
  --protocol Tcp --frontend-port 80 --backend-port 80 \
  --frontend-ip-name front --backend-pool-name pool-web --probe-name probe-http \
  --disable-outbound-snat true
```

Two servers without public addresses:

```bash
for i in 1 2; do
  az vm create --resource-group $RG --name vm-web-$i \
    --image Ubuntu2404 --size Standard_B2ats_v2 \
    --vnet-name vnet-lb --subnet snet-web --public-ip-address "" --nsg "" \
    --admin-username azureuser --generate-ssh-keys \
    --custom-data cloud-init.yaml

  NIC=$(az vm show --resource-group $RG --name vm-web-$i \
    --query "networkProfile.networkInterfaces[0].id" --output tsv)
  IPCONFIG=$(az network nic show --ids "$NIC" --query "ipConfigurations[0].name" --output tsv)

  az network nic ip-config address-pool add --resource-group $RG \
    --nic-name "$(basename "$NIC")" --ip-config-name "$IPCONFIG" \
    --lb-name lb-web --address-pool pool-web
done
```

**Verify:**

```bash
IP=$(az network public-ip show --resource-group $RG --name pip-lb --query ipAddress --output tsv)
for n in $(seq 10); do curl -s "http://$IP"; done
```

Both names should appear. Now break one server, wait about half a minute, and call again:

```bash
az vm run-command invoke --resource-group $RG --name vm-web-1 \
  --command-id RunShellScript --scripts "systemctl stop nginx"
```

Only `vm-web-2` answers, and no request is lost.

## 🌐 4. Application Gateway

It understands HTTP, so it can do more:

- Send `/api` to one group of servers and `/images` to another
- Handle HTTPS certificates in one place
- Block typical attacks with the **Web Application Firewall (WAF)**

It needs its **own subnet** and is clearly more expensive than a load balancer. Look at the price before you try it.

> 💡 `502 Bad Gateway` from an Application Gateway nearly always means that no server is healthy. Look at **Backend health** first. Often the probe calls a page that answers with a redirect or needs a login.

## 🔤 5. Azure DNS

| | Public zone | Private zone |
|---|---|---|
| Visible | In the whole internet | Only in linked VNets |
| Example | `shop.example.com` | `db.internal.example` |

```bash
az network dns zone create --resource-group $RG --name shop.example.com
az network dns record-set a add-record --resource-group $RG \
  --zone-name shop.example.com --record-set-name www --ipv4-address "$IP"

# These name servers must be entered at your domain registrar
az network dns zone show --resource-group $RG --name shop.example.com --query nameServers
```

Ask one of these servers directly to test the record before you switch:

```bash
NS=$(az network dns zone show --resource-group $RG --name shop.example.com --query "nameServers[0]" --output tsv)
dig +short www.shop.example.com @"$NS"
```

- An **alias record** points to an Azure resource and follows it if its address changes. It also works for the domain itself (`example.com`), where a CNAME isn't allowed.
- Before you move a service, lower the **TTL** a day earlier, so that old answers disappear quickly.

> 🔐 Delete DNS records **before** you delete the resource they point to. Otherwise someone else may get the free name and serve pages under your domain (*subdomain takeover*).

## 🏗️ 6. The Load Balancer with Terraform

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

resource "azurerm_resource_group" "lb" {
  name     = "rg-lb-lab-tf"
  location = "centralindia"
}

resource "azurerm_public_ip" "lb" {
  name                = "pip-lb"
  location            = azurerm_resource_group.lb.location
  resource_group_name = azurerm_resource_group.lb.name
  allocation_method   = "Static"
  sku                 = "Standard"
}

resource "azurerm_lb" "web" {
  name                = "lb-web"
  location            = azurerm_resource_group.lb.location
  resource_group_name = azurerm_resource_group.lb.name
  sku                 = "Standard"

  frontend_ip_configuration {
    name                 = "front"
    public_ip_address_id = azurerm_public_ip.lb.id
  }
}

resource "azurerm_lb_backend_address_pool" "web" {
  name            = "pool-web"
  loadbalancer_id = azurerm_lb.web.id
}

resource "azurerm_lb_probe" "http" {
  name            = "probe-http"
  loadbalancer_id = azurerm_lb.web.id
  protocol        = "Http"
  port            = 80
  request_path    = "/"
}

resource "azurerm_lb_rule" "http" {
  name                           = "rule-http"
  loadbalancer_id                = azurerm_lb.web.id
  protocol                       = "Tcp"
  frontend_port                  = 80
  backend_port                   = 80
  frontend_ip_configuration_name = "front"
  backend_address_pool_ids       = [azurerm_lb_backend_address_pool.web.id]
  probe_id                       = azurerm_lb_probe.http.id
}
```

## 🧹 7. Clean Up

```bash
az group delete --name rg-lb-lab
```

## 🚑 8. Troubleshooting

| Symptom | Check |
|---|---|
| No answer at all | NSG: the Standard load balancer is closed until a rule allows the traffic |
| No healthy servers | Does the service listen? Does the probe path return 200? Is the source `AzureLoadBalancer` allowed? |
| Only one server answers | Normal for one user with open connections. Test with new connections |
| Servers can't reach the internet | NAT gateway |
| The name doesn't resolve | Name servers at the registrar; `dig NS shop.example.com` |

## 🧪 9. Practice

1. A game server uses UDP in one region. Which service?
2. A web shop has customers in Asia and Europe and servers in both. Which services?
3. All servers are marked unhealthy after a login page was added to `/`. Why?

<details>
<summary>Solutions</summary>

1. Load Balancer.
2. Front Door, with an Application Gateway or load balancer in each region.
3. The probe now gets a redirect (302) instead of 200. Give it a page `/health` without login.

</details>

## 🎯 10. Interview Questions

**Q1. Load Balancer or Application Gateway?**

Load Balancer for any TCP or UDP traffic: fast and cheap. Application Gateway if you need HTTP features such as paths, certificates or a WAF.

**Q2. What is the difference between Front Door and Traffic Manager?**

Front Door receives the traffic itself and can cache it. Traffic Manager only answers DNS questions; users then connect directly. So its failover depends on the DNS cache.

**Q3. What makes a good health check?**

It is fast, needs no login, and checks whether *this* server can work. It shouldn't check every shared dependency, or a short database problem takes all servers out at once.

## 📚 11. Official References

- [Choose a load balancing service](https://learn.microsoft.com/azure/architecture/guide/technology-choices/load-balancing-overview)
- [Azure Load Balancer](https://learn.microsoft.com/azure/load-balancer/load-balancer-overview)
- [Azure DNS](https://learn.microsoft.com/azure/dns/dns-overview)

➡️ **Next:** [Databases](08-Databases.md)
