# 🔗 Full Pipeline: Jenkins Builds, Argo CD Delivers

This lesson joins both tools. A commit in the application repository ends as a running version in the cluster, and Jenkins never touches the cluster.

> 📌 You need the [image pipeline](../06-Jenkins/07-Docker-Images-Build%2C%20Scan%2C%20Push.md) from the Jenkins notes and the [Kustomize overlays](05-Helm-and-Kustomize.md) from lesson 05.

## 🗺️ 1. The Whole Picture

![Animated flow: a developer pushes code, Jenkins tests, builds and pushes an image, then commits the new tag to the config repository, and Argo CD deploys it to staging](images/09-full-pipeline-flow.gif)

*From a commit to a running version*

1. A developer merges a change into the application repository.
2. Jenkins tests it and builds an image.
3. Jenkins pushes the image to the registry.
4. Jenkins commits the new tag to the config repository.
5. Argo CD notices the commit and syncs staging.

| | Jenkins | Argo CD |
|---|---|---|
| Job | Is this code good? Make an image | Does the cluster match Git? |
| May write to | Registry, config repository | Cluster |
| Has no access to | Cluster | Registry (writing), application code |

## 📂 2. Why Two Repositories?

| Application repository | Config repository |
|---|---|
| Source code, `Dockerfile`, `Jenkinsfile` | Kubernetes manifests, image tags |
| Many commits by developers | One commit for each deployment |

- **No endless loop.** If Jenkins wrote the tag to the application repository, its own commit would start the next build.
- **A clear history.** The log of the config repository is the list of deployments.
- **Different rights.** Not everyone who writes code may change production.

## 🔑 3. Access for Jenkins

Jenkins needs to write to *one* repository:

1. In GitHub, create a **fine-grained personal access token** for a technical user, or use a GitHub App. Only the repository `gitops-demo`, only *Contents: Read and write*, with an end date.
2. In Jenkins, add a *Username with password* credential with the ID `gitops-push`: the username and the token as password.

## 🚀 4. The Jenkins Stage

Add this after the *Push* stage in the `Jenkinsfile` of lesson 07 of the Jenkins notes:

```groovy
stage('Update staging') {
    when { branch 'main' }
    environment {
        CONFIG_REPO = 'github.com/your-user/gitops-demo.git'
        OVERLAY     = 'shop/overlays/staging'
    }
    steps {
        withCredentials([usernamePassword(
            credentialsId: 'gitops-push',
            usernameVariable: 'GIT_USER',
            passwordVariable: 'GIT_TOKEN'
        )]) {
            sh '''
                set -eu
                rm -rf config
                git clone --depth 1 "https://$CONFIG_REPO" config
                cd config

                sed -i -E "s|^([[:space:]]*newTag:).*|\\1 \\"$TAG\\"|" "$OVERLAY/kustomization.yaml"
                grep -q "newTag: \\"$TAG\\"" "$OVERLAY/kustomization.yaml"

                if git diff --quiet; then
                    echo "Tag $TAG is already set"
                    exit 0
                fi

                git config user.name  "jenkins"
                git config user.email "jenkins@example.com"
                git commit -am "shop: deploy $TAG to staging"

                git -c credential.helper='!f() { echo "username=$GIT_USER"; echo "password=$GIT_TOKEN"; }; f' \
                    push origin HEAD:main
            '''
        }
    }
}
```

What happens here:

- `sed` replaces only the line with `newTag`. In the `sh '''` text, Groovy turns `\\` into one `\`.
- The quotes around the tag matter. A commit such as `1234567` or `12e4567` would otherwise be read as a number by YAML.
- `grep -q` proves that the change was made. Without this check, a renamed field would lead to a green build that deploys nothing.
- The credential helper passes the token without writing it into the URL or `.git/config`.
- This overlay has only one image. With several images, use `kustomize edit set image` instead.

The staging overlay must point to your image:

```yaml
images:
  - name: nginx                          # The name used in the base
    newName: docker.io/your-user/shop    # Your image
    newTag: "a1b2c3d"                    # Changed by Jenkins
```

**Verify:**

```bash
git -C gitops-demo pull
git -C gitops-demo log --oneline -3
argocd app get shop-staging --refresh
kubectl get deployment web -n shop-staging -o jsonpath='{.spec.template.spec.containers[0].image}'; echo
```

The tag in the cluster must be the same as in the last commit.

> 💡 Two builds at the same time can both push, and the second push is refused. `disableConcurrentBuilds()` in the pipeline prevents this within one job. If many services share one config repository, pull again and retry the push.

## 🏁 5. Production by Pull Request

Don't let Jenkins push to production directly. Open a pull request that changes the production overlay to the tag that staging has tested:

```bash
git switch -c release-shop-a1b2c3d
sed -i.bak -E 's|^([[:space:]]*newTag:).*|\1 "a1b2c3d"|' shop/overlays/production/kustomization.yaml
rm shop/overlays/production/kustomization.yaml.bak
git commit -am "shop: deploy a1b2c3d to production"
git push -u origin release-shop-a1b2c3d
```

A reviewer sees one changed line, which is exactly what will happen. Merging is the deployment.

**Undo:**

```bash
git revert --no-edit <commit>
git push
```

No new build is needed, because the old image is still in the registry. So don't delete images too early.

## ⚡ 6. Faster Than Three Minutes

Argo CD checks Git every few minutes. For an immediate reaction, add a webhook in the config repository:

- URL: `https://<your-argocd>/api/webhook`
- Content type: `application/json`
- Secret: a long random text, also stored under `webhook.github.secret` in the Secret `argocd-secret`

Argo CD must be reachable from GitHub for this. Polling still works as a fallback.

## 🤖 7. Alternative: Argo CD Image Updater

The separate project **Argo CD Image Updater** watches the registry and changes the tag itself, so Jenkins needs no access to the config repository. Use it if you have many services and simple rules such as "always the newest 1.x". With a pipeline you keep full control of when something is deployed.

## 🚑 8. Troubleshooting: Where Did It Stop?

Follow the change from left to right:

| Check | Command | If not |
|---|---|---|
| Did Jenkins build it? | Build log | Fix the pipeline |
| Is the image in the registry? | `docker pull <image>:<tag>` | Look at the *Push* stage |
| Is the tag in the config repository? | `git log -1 -p` | Look at *Update staging* and its token |
| Has Argo CD seen the commit? | `argocd app get shop-staging --refresh` | Branch, path, repository access |
| Synced, but not healthy? | `kubectl describe pod -n shop-staging` | `ImagePullBackOff`: registry access or wrong tag |

Two common surprises:

- **Exec format error:** the image was built for another processor, for example on an ARM Mac for an AMD64 cluster. Build with `--platform linux/amd64`.
- **ImagePullBackOff with a private registry:** the *cluster* needs its own pull secret. Jenkins' login doesn't help.

## 🧪 9. Practice

1. Build the whole chain. Measure the time from `git push` to the new page in the browser.
2. Push a change whose test fails. Which steps don't run, and what happens in the cluster?
3. Someone runs `kubectl set image` in staging. What does `selfHeal` do, and what should the person have done?

<details>
<summary>Solutions</summary>

1. Most of the time is usually the build, plus up to three minutes of polling. A webhook removes the second part.
2. No push, no commit in the config repository, and so nothing at all changes in the cluster.
3. It brings back the image from Git within seconds. The right way is a commit to the config repository.

</details>

## 🎯 10. Interview Questions

**Q1. Why doesn't Jenkins deploy with `kubectl`?**

Then Jenkins needs cluster credentials, changes outside Git go unnoticed, and there is no single source of truth. With a commit, Argo CD applies and watches the state.

**Q2. How do you prevent the pipeline from starting itself?**

With a separate config repository.

**Q3. How do you get a tested version to production?**

The same image tag goes into the production overlay by pull request. Nothing is built again.

**Q4. How do you roll back, and how long does it take?**

Revert the commit in the config repository. The image exists already, so it takes only a sync and a rolling update.

## 📚 11. Official References

- [Automation from CI pipelines](https://argo-cd.readthedocs.io/en/stable/user-guide/ci_automation/)
- [Argo CD best practices](https://argo-cd.readthedocs.io/en/stable/user-guide/best_practices/)
- [Webhook configuration](https://argo-cd.readthedocs.io/en/stable/operator-manual/webhook/)

➡️ **Next:** [Troubleshooting and interview questions](10-Troubleshooting-and-Interview-Questions.md)
