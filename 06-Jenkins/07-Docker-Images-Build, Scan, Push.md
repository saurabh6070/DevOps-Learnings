# 🐳 Building, Scanning and Pushing Docker Images

This lesson builds the pipeline most teams need: test the code, build an image, scan it for known weaknesses, and push it to a registry.

> 📌 You need the [Dockerfile](../03-Docker/03-Dockerfile-and-Multi-Stage-Builds.md) and [registry](../03-Docker/04-Images-and-Registries.md) lessons.

![Animated flow: checkout, build the image, smoke test it, scan it with Trivy, push to the registry with the commit as tag](images/07-image-pipeline-flow.gif)

*One image, built once and checked before it is published*

1. Jenkins checks out the commit.
2. Docker builds an image and tags it with the commit.
3. A smoke test starts the image and calls it.
4. Trivy scans the image. Serious problems stop the pipeline.
5. Only then is the image pushed to the registry.

## 🔧 1. Give Jenkins Access to Docker

The standard Jenkins image contains no Docker client. Save as `Dockerfile` in an empty directory:

```dockerfile
FROM jenkins/jenkins:lts-jdk21
USER root
RUN apt-get update && apt-get install -y ca-certificates curl \
    && install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc \
    && chmod a+r /etc/apt/keyrings/docker.asc \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $(. /etc/os-release && echo "$VERSION_CODENAME") stable" > /etc/apt/sources.list.d/docker.list \
    && apt-get update && apt-get install -y docker-ce-cli docker-buildx-plugin \
    && rm -rf /var/lib/apt/lists/*
USER jenkins
RUN jenkins-plugin-cli --plugins workflow-aggregator git docker-workflow credentials-binding timestamper
```

Build it, remove the old container (the volume keeps your jobs), and start the new one:

```bash
docker build -t jenkins-docker:local .
docker rm -f jenkins

# The group that owns the Docker socket, as seen from a container
SOCK_GID=$(docker run --rm -v /var/run/docker.sock:/var/run/docker.sock alpine stat -c '%g' /var/run/docker.sock)

docker run -d --name jenkins \
  -p 8080:8080 \
  -v jenkins_home:/var/jenkins_home \
  -v /var/run/docker.sock:/var/run/docker.sock \
  --group-add "$SOCK_GID" \
  jenkins-docker:local
```

Verify:

```bash
docker exec jenkins docker version
```

It should show a **Client** and a **Server** part.

> ⚠️ **The Docker socket gives full control of the host.** A build that can use it can start a container that reads every file on the machine. Use this setup for learning, or on a separate build machine that holds no secrets.

| Way to build images | Safety | Note |
|---|---|---|
| Docker socket | Low | Simple; the build controls the host |
| Docker-in-Docker | Low to medium | Separate Docker, but needs a privileged container |
| Rootless BuildKit or Buildah | Higher | No Docker daemon with root rights; good on Kubernetes |
| Cloud build service | Higher | The provider runs the build |

> 💡 Many older guides use **Kaniko**. Google archived the project in 2025, so choose something else for new setups.

## 📦 2. The Example Application

Put these files in a Git repository:

`index.html`

```html
<h1>Shop</h1>
```

`Dockerfile`

```dockerfile
FROM nginx:1.30-alpine
COPY index.html /usr/share/nginx/html/index.html
```

## 🏷️ 3. Which Tag?

| Tag | Good for production? |
|---|---|
| `latest` | No. You can't tell what it contains, and it changes |
| Build number, `42` | Better, but it is lost if Jenkins is rebuilt |
| **Commit, `a1b2c3d`** | Yes. It leads straight to the source code |
| Version, `1.4.2` | Yes, for releases, together with the commit tag |

Never push different content under a tag that already exists.

## 🚀 4. The Pipeline

In Jenkins, add a *Username with password* credential with the ID `registry-login`. For Docker Hub, use an **access token** instead of your password.

Save as `Jenkinsfile` in the same repository, and change `IMAGE`:

```groovy
pipeline {
    agent any

    options {
        timeout(time: 20, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    environment {
        REGISTRY = 'docker.io'
        IMAGE    = 'docker.io/your-user/shop'
        TRIVY    = 'ghcr.io/aquasecurity/trivy:0.77.0'
    }

    stages {
        stage('Build') {
            steps {
                script {
                    env.TAG = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                }
                sh 'docker build -t "$IMAGE:$TAG" .'
            }
        }

        stage('Smoke test') {
            steps {
                sh '''
                    docker run -d --name "shop-test-$BUILD_NUMBER" "$IMAGE:$TAG"
                    sleep 3
                    docker exec "shop-test-$BUILD_NUMBER" wget -qO- http://127.0.0.1 | grep Shop
                '''
            }
            post {
                always { sh 'docker rm -f "shop-test-$BUILD_NUMBER"' }
            }
        }

        stage('Scan') {
            steps {
                sh '''
                    docker run --rm \
                      -v /var/run/docker.sock:/var/run/docker.sock \
                      -v trivy-cache:/root/.cache/ \
                      "$TRIVY" image --scanners vuln \
                      --severity CRITICAL --ignore-unfixed --exit-code 1 \
                      "$IMAGE:$TAG"
                '''
            }
        }

        stage('Push') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'registry-login',
                    usernameVariable: 'REG_USER',
                    passwordVariable: 'REG_PASS'
                )]) {
                    sh '''
                        echo "$REG_PASS" | docker login "$REGISTRY" -u "$REG_USER" --password-stdin
                        docker push "$IMAGE:$TAG"
                    '''
                }
            }
            post {
                always { sh 'docker logout "$REGISTRY"' }
            }
        }
    }

    post {
        cleanup {
            sh 'docker image rm "$IMAGE:$TAG" || true'
            deleteDir()
        }
    }
}
```

What to notice:

- `returnStdout: true` brings a command's output into Groovy. `.trim()` removes the line break.
- `--password-stdin` keeps the password out of the process list.
- `post` inside a stage cleans up even if the stage fails.
- **Trivy options:** `--severity CRITICAL` reports only the most serious level, `--ignore-unfixed` skips problems with no fix yet, and `--exit-code 1` makes the stage fail. Start strict only on *Critical*, then add `HIGH`.

> 💡 The scan may stop your very first run. New weaknesses are published all the time, so a base image that passed last month can fail today. Use the newest stable tag from [Docker Hub](https://hub.docker.com/_/nginx) and run again.

**Verify:** the log ends with a line such as `a1b2c3d: digest: sha256:...`, and the tag appears in your registry.

## 🔐 5. Pin Your Tools Too

In **March 2026** attackers took over part of Trivy's release process and published harmful Trivy versions, including Docker images under normal tags and `latest`. They tried to steal secrets from the pipelines that used them. ([Advisory](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23), [Docker's report](https://www.docker.com/blog/trivy-supply-chain-compromise-what-docker-hub-users-should-know/))

What to learn from it:

- **Never use `latest`** for tools in a pipeline.
- A tag can be moved. A **digest** can't: `ghcr.io/aquasecurity/trivy@sha256:<digest>`. Use digests for important pipelines.
- Scan *before* the login step, as above, so the scanner never sees registry credentials.
- Update tools on purpose: read the release notes, then change the version in a pull request.

Find the digest of an image you have checked:

```bash
docker buildx imagetools inspect ghcr.io/aquasecurity/trivy:0.77.0
```

## 🔁 6. Build Once, Deploy Many

Don't rebuild for staging and then again for production. The second build could contain other library versions. Build **one** image, test it, and move that same image from one environment to the next.

On Kubernetes, the last step is usually not `kubectl` from Jenkins. Jenkins writes the new tag to a config repository and [Argo CD](../07-ArgoCD/01-Introduction-to-GitOps-and-Argo-CD.md) deploys it.

## 🚑 7. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `permission denied ... docker.sock` | The Jenkins user isn't in the socket's group | Check `--group-add` |
| `docker: not found` | The image has no Docker client | Section 1 |
| `denied: requested access to the resource is denied` | Wrong image name, or the token can't write | The name must contain your account |
| `toomanyrequests` | The registry's download limit | Log in before pulling, or use a mirror |
| The scan suddenly fails without code changes | A new weakness was published | Update the base image. That is the scan doing its job |
| `no space left on device` | Old images | `docker image prune` on the build machine, on a schedule |

## 🧪 8. Practice

1. Change the heading in `index.html` to `<h1>Store</h1>`. Which stage stops the pipeline? Is the image pushed?
2. Use the older `nginx:1.28-alpine` as the base image. What does the scan say?
3. Push the extra tag `main`, but only when the branch is `main`.

<details>
<summary>Solutions</summary>

1. *Smoke test*, because `grep Shop` finds nothing. *Scan* and *Push* don't run.
2. *Scan* fails and *Push* is skipped. In January 2027 it found 8 critical problems that already had fixes. Updating the base image solves them without changing your own code.

```groovy
// 3. In a multibranch job, after the Push stage (log in again as in Push)
stage('Tag main') {
    when { branch 'main' }
    steps {
        sh 'docker tag "$IMAGE:$TAG" "$IMAGE:main" && docker push "$IMAGE:main"'
    }
}
```

</details>

## 🎯 9. Interview Questions

**Q1. Describe a good image pipeline.**

Check out, run unit tests, build once, tag with the commit, smoke test, scan, log in, push. Then deploy the same image to each environment.

**Q2. What is the risk of mounting the Docker socket?**

It equals root on the host. Use rootless builders or separate, temporary build machines.

**Q3. The scanner reports 200 problems. What now?**

Start with those that are critical *and* have a fix, usually by updating the base image or using a smaller one. Block new critical ones, and record accepted risks with a reason and an end date.

## 📚 10. Official References

- [Docker with Pipeline](https://www.jenkins.io/doc/book/pipeline/docker/)
- [Jenkins with Docker, full setup](https://www.jenkins.io/doc/book/installing/docker/)
- [Trivy documentation](https://trivy.dev/)

➡️ **Next:** [Shared libraries](08-Shared-Libraries.md)
