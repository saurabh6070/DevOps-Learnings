# 🔧 Azure DevOps Pipelines

**Azure DevOps** is Microsoft's platform for the whole development process. This lesson concentrates on **Azure Pipelines**: a pipeline that builds an image, pushes it to ACR, and deploys it to AKS after approval.

> 📌 The ideas are the same as in [Jenkins](../06-Jenkins/README.md). Mainly the words and the file format are different.

## 🧭 1. The Parts of Azure DevOps

| Part | For | Similar to |
|---|---|---|
| **Boards** | Tasks and planning | Jira |
| **Repos** | Git repositories | GitHub |
| **Pipelines** | CI/CD | Jenkins, GitHub Actions |
| **Artifacts** | Packages (npm, Maven, NuGet, Python) | Nexus |
| **Test Plans** | Manual tests | |

You can use single parts. Many teams have their code on GitHub and only use Pipelines.

## 🧱 2. The Words

```text
Pipeline
└── Stage            Build, Staging, Production
    └── Job          runs on one agent
        └── Step     a script or a ready-made task
```

| Azure Pipelines | Jenkins |
|---|---|
| `azure-pipelines.yml` | `Jenkinsfile` |
| Agent pool | Label |
| Task, such as `Docker@2` | Plugin step |
| Service connection | Credentials |
| Variable group | Global variables and credentials |
| Environment with approval | `input` |
| Template | Shared library |

| Agents | Good | Bad |
|---|---|---|
| **Microsoft-hosted** | No work; a clean machine for every job | No access to private networks; nothing is kept |
| **Self-hosted** | Your network, your tools, caches | You look after them |

> 💰 The free allowance for private projects is one job at a time with up to 1,800 minutes per month. You must connect a valid Azure subscription to your organisation to get it. Check the [current conditions](https://learn.microsoft.com/azure/devops/pipelines/licensing/concurrent-jobs).

## 🔑 3. Connect to Azure Without a Secret

![Animated flow: the pipeline job asks Entra ID for a token using workload identity federation, receives a short-lived token, and uses it to push to ACR and deploy to AKS](images/10-service-connection-flow.gif)

*Service connection with workload identity federation*

1. A pipeline job starts.
2. Entra ID checks the job's identity and issues a short-lived token.
3. With this token the job pushes the image to ACR.
4. With the same identity it deploys to AKS.

1. In Azure DevOps, open **Project settings → Service connections → New service connection → Azure Resource Manager**.
2. Choose **App registration (automatic)** with **Workload identity federation**.
3. Select the subscription **and the resource group**, so that the identity gets rights only there.
4. Name it `azure-lab`.
5. Leave *Grant access permission to all pipelines* **off**, and allow each pipeline when it asks.

With federation nothing has to be stored or renewed. Older guides use a client secret: it can leak, and when it expires, all deployments stop.

> 💡 The connection's identity needs rights. For this lab: *AcrPush* on the registry (more precisely, *Contributor* on the lab group also allows `az acr build`), and *Azure Kubernetes Service Cluster User Role* plus rights in the cluster.

## 🚀 4. The Pipeline

Use the files from [lesson 09](09-ACR-and-AKS.md): `Dockerfile`, `index.html` and `shop.yaml`. In `shop.yaml`, write `IMAGE_PLACEHOLDER` as the image. Save as `azure-pipelines.yml`:

```yaml
trigger:
  branches:
    include:
      - main
  paths:
    exclude:
      - README.md

variables:
  acrName: youracrname
  resourceGroup: rg-aks-lab
  cluster: aks-lab
  tag: $(Build.BuildId)

pool:
  vmImage: ubuntu-latest

stages:
  - stage: Build
    jobs:
      - job: Image
        timeoutInMinutes: 15
        steps:
          - script: |
              set -euo pipefail
              docker build -t "$(acrName).azurecr.io/shop:$(tag)" .
              docker run -d --name test -p 8080:80 "$(acrName).azurecr.io/shop:$(tag)"
              sleep 3
              curl -fsS http://localhost:8080 | grep "Shop"
            displayName: Build and smoke test

          - task: AzureCLI@2
            displayName: Push to ACR
            condition: and(succeeded(), ne(variables['Build.Reason'], 'PullRequest'))
            inputs:
              azureSubscription: azure-lab
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                set -euo pipefail
                az acr login --name "$(acrName)"
                docker push "$(acrName).azurecr.io/shop:$(tag)"

          - publish: shop.yaml
            artifact: manifests

  - stage: Production
    dependsOn: Build
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: Deploy
        environment: production
        strategy:
          runOnce:
            deploy:
              steps:
                - task: AzureCLI@2
                  displayName: Deploy to AKS
                  inputs:
                    azureSubscription: azure-lab
                    scriptType: bash
                    scriptLocation: inlineScript
                    inlineScript: |
                      set -euo pipefail
                      az aks get-credentials --resource-group "$(resourceGroup)" --name "$(cluster)"
                      sed "s|IMAGE_PLACEHOLDER|$(acrName).azurecr.io/shop:$(tag)|" \
                        "$(Pipeline.Workspace)/manifests/shop.yaml" | kubectl apply -f -
                      kubectl rollout status deployment/shop --timeout=180s
```

What to notice:

- `$(name)` is replaced by Azure Pipelines **before** the script starts. `$NAME` is a normal shell variable.
- `deployment` instead of `job` records every deployment in the **environment** `production`.
- `condition` replaces the normal rule. So always write `succeeded()` too, or the stage also runs after a failure.
- `kubectl rollout status` makes the pipeline fail if the new Pods don't start.

Create it: **Pipelines → New pipeline → (your repository) → Existing Azure Pipelines YAML file**.

### 🔹 Add the approval

The approval is **not** in the file, so nobody can remove it with a commit:

**Pipelines → Environments → production → Approvals and checks → Approvals**. Choose the people, and don't allow them to approve their own runs.

## 🔐 5. Secrets

```yaml
variables:
  - group: shop-secrets            # Connected to Azure Key Vault

steps:
  - script: ./deploy.sh
    env:
      API_TOKEN: $(apiToken)       # Secrets must be passed on explicitly
```

- Create the group under **Pipelines → Library**, and connect it to **Key Vault**.
- Secret variables are not available in scripts automatically. Pass them through `env`.
- They are shown as `***` in logs. As in Jenkins, this only protects against accidents.
- Pull requests from forks get no secrets by default. Leave it like that.

## ♻️ 6. Templates

Save as `templates/image.yml`:

```yaml
parameters:
  - name: imageName
    type: string

steps:
  - script: docker build -t "${{ parameters.imageName }}:$(Build.BuildId)" .
    displayName: Build ${{ parameters.imageName }}
```

Use it:

```yaml
steps:
  - template: templates/image.yml
    parameters:
      imageName: shop
```

`${{ }}` is filled in when the file is read, and `$( )` later, when the step runs.

## ⚖️ 7. Azure DevOps or GitHub Actions?

Both belong to Microsoft. New features often appear on GitHub first. Azure DevOps remains supported and is strong in planning, approvals and large organisations. For a new project on GitHub, GitHub Actions is the simpler choice. Existing Azure DevOps projects don't have to move.

## 🚑 8. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `No hosted parallelism has been purchased or granted` | No free allowance yet | Connect a subscription under billing, or use a self-hosted agent |
| `There was a resource authorization issue` | The pipeline may not use the connection yet | Open the run and choose **Permit** |
| `AuthorizationFailed` | The identity lacks a role | Check its role assignments |
| The stage is skipped | `condition` or branch | Open the stage; the reason is shown |
| A variable is empty in the script | It is secret, or a wrong `$( )` / `$` | Pass it through `env` |
| The pipeline doesn't start | `trigger`, or YAML in another branch | **Triggers** and the validation in the editor |

## 🧪 9. Practice

1. Add a stage *Staging* between Build and Production, without approval.
2. Why is the smoke test in the same job as the build?
3. A developer removes the approval check by changing the YAML file. Does this work?

<details>
<summary>Solutions</summary>

1. Copy the stage *Production*, name it *Staging*, use `environment: staging` and another namespace, and set `dependsOn: Staging` in *Production*.
2. Each job gets a new machine. The image exists only on the machine that built it.
3. No, because the approval belongs to the environment. But they could use *another* environment or service connection, so protect the service connection with its own checks as well.

</details>

## 🎯 10. Interview Questions

**Q1. What is a service connection?**

The stored way for a pipeline to sign in to another system. For Azure it should use workload identity federation, have rights only on the needed scope, and be allowed only for certain pipelines.

**Q2. How do you protect production deployments?**

An environment with approvals, branch control on the service connection, protected `main`, and the same tested image for every stage.

**Q3. Microsoft-hosted or self-hosted agents?**

Hosted by default. Self-hosted for private networks, special tools or very large builds, and then best as temporary machines in a scale set.

## 📚 11. Official References

- [Azure Pipelines](https://learn.microsoft.com/azure/devops/pipelines/) and the [YAML reference](https://learn.microsoft.com/azure/devops/pipelines/yaml-schema/)
- [Service connections](https://learn.microsoft.com/azure/devops/pipelines/library/connect-to-azure)
- [Environments and approvals](https://learn.microsoft.com/azure/devops/pipelines/process/approvals)

➡️ **Next:** [Monitoring, cost and interview questions](11-Monitoring%2C%20Cost%2C%20Interview-Questions.md)
