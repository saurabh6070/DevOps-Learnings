# ☸️ Container Registry (ACR) and Kubernetes (AKS)

**Azure Container Registry (ACR)** stores your images, and **Azure Kubernetes Service (AKS)** runs them. This lesson connects both without a password and publishes an application.

> 📌 You need the basics of [Docker](../03-Docker/README.md) and [Kubernetes](../04-K8s/README.md).

## 🧠 1. Who Manages What?

![Architecture diagram: ACR stores images, AKS has a control plane managed by Azure and node pools in your subscription, and a load balancer leads users to the Pods](images/09-aks-architecture.png)

*AKS with a registry*

| | Azure | You |
|---|---|---|
| API server, etcd, scheduler | Runs and repairs them | Nothing |
| Nodes (VMs) | Provides images and tools for updates | Size, number, when to update |
| Applications, permissions, network rules | | Everything |

> 💡 **AKS Automatic** is a version in which Azure also manages nodes, scaling and many security settings. Microsoft recommends it for most production clusters. This lesson uses the **Standard** version, because you can see every part.

Is Kubernetes too much for your application? Look at **Container Apps** (containers without a cluster) or **App Service** first.

## 💰 2. Cost First

- The VMs of the cluster are the largest part. They are billed like any VM.
- Cluster management is free in the **Free** tier, which is meant for tests. **Standard** costs a fee and gives a guaranteed availability.
- Load balancer, public IP, disks, logs and ACR cost extra.

```bash
az aks stop --resource-group rg-aks-lab --name aks-lab      # Nodes off, settings stay
```

## 📦 3. Create a Registry

```bash
RG=rg-aks-lab
ACR=acrnotes$RANDOM$RANDOM              # Unique worldwide, only letters and digits
az group create --name $RG --location centralindia

az acr create --resource-group $RG --name $ACR --sku Basic --admin-enabled false
```

`--admin-enabled false` turns off the shared administrator password. Everyone signs in with their own identity.

Build an image **in Azure**. You don't need Docker for this, and the processor type is always right:

```bash
mkdir shop && cd shop
echo '<h1>Shop on AKS</h1>' > index.html
printf 'FROM nginx:1.30-alpine\nCOPY index.html /usr/share/nginx/html/index.html\n' > Dockerfile

az acr build --registry $ACR --image shop:1.0.0 .
az acr repository show-tags --name $ACR --repository shop --output table
```

> 💡 `az acr build` uses *ACR Tasks*, which isn't available in some free and trial subscriptions (`TasksOperationsNotAllowed`). In that case: `az acr login --name $ACR`, then `docker build --platform linux/amd64` and `docker push`.

## ☸️ 4. Create a Cluster

```bash
az provider register --namespace Microsoft.ContainerService     # Once per subscription

az aks create \
  --resource-group $RG --name aks-lab \
  --tier free \
  --node-count 2 --node-vm-size Standard_B2s_v2 \
  --network-plugin azure --network-plugin-mode overlay \
  --enable-managed-identity \
  --enable-oidc-issuer --enable-workload-identity \
  --attach-acr $ACR \
  --generate-ssh-keys
```

This takes several minutes.

| Option | Why |
|---|---|
| `--network-plugin-mode overlay` | Pods get addresses from their own range, so the VNet isn't used up |
| `--attach-acr` | Gives the nodes the role **AcrPull**. No pull secret is needed |
| `--enable-workload-identity` | Pods can use a managed identity |

```bash
az aks get-credentials --resource-group $RG --name aks-lab
kubectl config current-context          # aks-lab
kubectl get nodes
az aks check-acr --resource-group $RG --name aks-lab --acr $ACR.azurecr.io
```

> ⚠️ `get-credentials` changes your `~/.kube/config`. From now on `kubectl` talks to AKS. Check the context before every important command.

AKS creates a second resource group, `MC_...`, with the VMs and the load balancer. Don't change anything there by hand.

## 🚀 5. Deploy the Application

![Animated flow: kubectl sends the manifest to the API server, a node gets a token from its managed identity, pulls the image from ACR, and a load balancer makes the Pods reachable](images/09-aks-deploy-flow.gif)

*From manifest to web page*

1. You send the manifest to the API server.
2. The scheduler chooses a node.
3. The node pulls the image from ACR, using its managed identity.
4. AKS creates a public address on the load balancer.
5. Users reach the Pods through this address.

Save as `shop.yaml`, and replace `<your-acr>`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
spec:
  replicas: 2
  selector:
    matchLabels:
      app: shop
  template:
    metadata:
      labels:
        app: shop
    spec:
      containers:
        - name: shop
          image: <your-acr>.azurecr.io/shop:1.0.0
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              memory: 128Mi
---
apiVersion: v1
kind: Service
metadata:
  name: shop
spec:
  type: LoadBalancer
  selector:
    app: shop
  ports:
    - port: 80
      targetPort: 80
```

```bash
kubectl apply -f shop.yaml
kubectl rollout status deployment/shop
kubectl get service shop --watch        # Wait for EXTERNAL-IP, then Ctrl+C
curl "http://$(kubectl get service shop -o jsonpath='{.status.loadBalancer.ingress[0].ip}')"
```

> 💡 One `LoadBalancer` Service for each application gets expensive. Use one Gateway or Ingress for all of them. The well-known community project *ingress-nginx* has ended, so choose a maintained option for new clusters, such as the gateway features that AKS offers.

## 🧩 6. Node Pools and Scaling

A **node pool** is a group of equal VMs. Keep system parts and your applications apart:

```bash
az aks nodepool add --resource-group $RG --cluster-name aks-lab \
  --name apps --mode User --node-vm-size Standard_B2s_v2 \
  --enable-cluster-autoscaler --min-count 1 --max-count 3
```

| Level | Tool | Reacts to |
|---|---|---|
| Pods | [HPA](../04-K8s/27-HPA.md) | CPU, memory, other metrics |
| Pods by events | KEDA (`--enable-keda`) | Queue length and similar |
| Nodes | Cluster autoscaler | Pods that find no room |

The autoscaler looks at **requests**, not at real use. Without requests it can't work correctly.

## 🔑 7. Secrets and Identity for Pods

With **Workload Identity**, a Pod gets its own managed identity:

1. Create a managed identity and give it a role, for example *Key Vault Secrets User*.
2. Connect it to a Kubernetes ServiceAccount with a *federated credential*.
3. The Pod uses this ServiceAccount and gets tokens without a password.

Don't give the role to the *nodes*. Then every Pod on them would have it.

## ⬆️ 8. Upgrades

```bash
az aks get-upgrades --resource-group $RG --name aks-lab --output table
```

- AKS supports only the newest Kubernetes versions. Plan an upgrade a few times a year. You can't skip a minor version in a normal upgrade.
- Node images also need updates, for security, even if the Kubernetes version stays. Automatic channels and maintenance windows do this at a time you choose.
- Use at least 2 replicas and a **PodDisruptionBudget**, or your application is down while nodes are replaced.

## 🏗️ 9. The Same with Terraform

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

variable "acr_name" {
  type        = string
  description = "Unique worldwide, only letters and digits"
}

resource "azurerm_resource_group" "aks" {
  name     = "rg-aks-lab-tf"
  location = "centralindia"
}

resource "azurerm_container_registry" "acr" {
  name                = var.acr_name
  resource_group_name = azurerm_resource_group.aks.name
  location            = azurerm_resource_group.aks.location
  sku                 = "Basic"
  admin_enabled       = false
}

resource "azurerm_kubernetes_cluster" "aks" {
  name                      = "aks-lab"
  location                  = azurerm_resource_group.aks.location
  resource_group_name       = azurerm_resource_group.aks.name
  dns_prefix                = "aks-lab"
  sku_tier                  = "Free"
  oidc_issuer_enabled       = true
  workload_identity_enabled = true

  default_node_pool {
    name       = "system"
    node_count = 2
    vm_size    = "Standard_B2s_v2"
  }

  identity {
    type = "SystemAssigned"
  }

  node_provisioning_profile {
    mode = "Manual" # You manage the node pools yourself
  }

  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
  }
}

resource "azurerm_role_assignment" "acr_pull" {
  scope                = azurerm_container_registry.acr.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_kubernetes_cluster.aks.kubelet_identity[0].object_id
  principal_type       = "ServicePrincipal"
}
```

The last block does the same as `--attach-acr`. Note `kubelet_identity`: the *nodes* pull the images, not the cluster's identity.

## 🧹 10. Clean Up

```bash
kubectl config delete-context aks-lab
az group delete --name rg-aks-lab
```

This also deletes the `MC_...` group.

## 🚑 11. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ImagePullBackOff`, `401` or `403` | No AcrPull role | `az aks check-acr`, then `az aks update --attach-acr` |
| `exec format error` | Image for the wrong processor | `az acr build`, or `--platform linux/amd64` |
| `EXTERNAL-IP` stays `<pending>` | Quota, or missing rights | `kubectl describe service shop` |
| Pods stay `Pending` | No room, or requests too high | Autoscaler, larger nodes |
| `QuotaExceeded` while creating | vCPU limit of the region | Smaller size, other region, request more |

## 🧪 12. Practice

1. Build `shop:1.1.0` with another text, and update the Deployment without downtime. Which command shows the progress?
2. Why is `latest` a bad tag for a Deployment?
3. Remove the AcrPull role. Do running Pods stop?

<details>
<summary>Solutions</summary>

1. `az acr build ... --image shop:1.1.0 .`, then `kubectl set image deployment/shop shop=$ACR.azurecr.io/shop:1.1.0` and `kubectl rollout status deployment/shop`. In real projects, change the tag in Git and let [Argo CD](../07-ArgoCD/README.md) do it.
2. You can't see what is running, a rollback isn't possible, and nodes may have different versions.
3. No. The image is already on the node. The problem appears later, when a Pod starts on a node without it. Such errors are found late, so check the role after every change.

</details>

## 🎯 13. Interview Questions

**Q1. How does AKS pull images from ACR without a password?**

The nodes have a managed identity with the role AcrPull on the registry.

**Q2. Why several node pools?**

To keep system parts separate, and for different hardware or prices: GPU nodes, or Spot nodes for work that can be interrupted.

**Q3. How do you prepare AKS for production?**

Standard tier, nodes in three zones, private or restricted API server, Entra ID sign-in, network policies, workload identity, automatic updates with a maintenance window, monitoring, and everything in code.

## 📚 14. Official References

- [AKS](https://learn.microsoft.com/azure/aks/what-is-aks) and [AKS Automatic](https://learn.microsoft.com/azure/aks/intro-aks-automatic)
- [AKS with ACR](https://learn.microsoft.com/azure/aks/cluster-container-registry-integration)
- [Supported versions](https://learn.microsoft.com/azure/aks/supported-kubernetes-versions)
- [Workload Identity](https://learn.microsoft.com/azure/aks/workload-identity-overview)

➡️ **Next:** [Azure DevOps pipelines](10-Azure-DevOps-Pipelines.md)
