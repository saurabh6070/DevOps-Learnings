# 🤖 Agents: Static, Docker and Kubernetes

Agents do the work, so that the controller stays fast and safe. You will connect a permanent agent, run builds in containers, and see how Pods can be agents.

## 🧭 1. Three Kinds of Agents

| | Static | Docker container | Kubernetes Pod |
|---|---|---|---|
| Lives | Always | For one build or stage | For one build |
| Tools | Installed by hand | From an image | From images |
| Old files | Stay, and can cause surprises | Gone after the build | Gone after the build |
| Scales | By adding machines | With the Docker host | With the cluster |
| Good for | Special hardware, Windows, macOS | Most builds | Many builds, changing load |

Temporary agents solve "it works on agent 1 but not on agent 2": every build starts from the same image.

## 🏷️ 2. Labels

Never write machine names in pipelines. Give agents **labels** that say what they can do, and ask for a label:

```groovy
pipeline {
    agent { label 'linux && docker' }
    stages {
        stage('Where am I?') {
            steps { sh 'hostname; uname -a' }
        }
    }
}
```

`&&` means both labels are needed, and `||` means either one. Any matching agent can take the build.

## 🔌 3. Connect a Static Agent over SSH

The controller logs in to the agent and starts a small Java program there. The agent needs **Java in a supported version** (21 or 25), an SSH server, and a user.

To practise without a second machine, use a container as the agent. Create a key pair and a network:

```bash
ssh-keygen -t ed25519 -f jenkins_agent_key -N "" -C "jenkins-agent"

docker network create jenkins
docker network connect jenkins jenkins       # Connect the controller from lesson 02

docker run -d --name agent1 --network jenkins \
  -e "JENKINS_AGENT_SSH_PUBKEY=$(cat jenkins_agent_key.pub)" \
  jenkins/ssh-agent:jdk21
```

Then, in Jenkins:

1. Add a credential: *SSH Username with private key*, ID `agent1-key`, username `jenkins`, and the content of `jenkins_agent_key`.
2. **Manage Jenkins → Nodes → New Node**: name `agent1`, **Permanent Agent**.
3. Fill in:

| Field | Value |
|---|---|
| Number of executors | `2` |
| Remote root directory | `/home/jenkins/agent` |
| Labels | `linux` |
| Launch method | Launch agents via SSH |
| Host | `agent1` |
| Credentials | `agent1-key` |
| Host Key Verification Strategy | *Manually trusted key*, then confirm the key |
| Advanced → JavaPath | `/opt/java/openjdk/bin/java` (needed for this image) |

4. Save. The agent's log should end with `Agent successfully connected and online`.

> 🔐 *Non verifying Verification Strategy* is easy but accepts any machine that answers at that address. Don't use it outside a practice setup.

If the agent can't be reached from the controller, for example behind a firewall, turn it round: an **inbound agent** connects *to* Jenkins.

## 🐳 4. A Container as the Agent

With the **Docker Pipeline** plugin and an agent that has Docker, a stage can run inside any image:

![Animated flow: the agent pulls an image, starts a container with the workspace mounted, runs the steps inside it, then removes the container while the files stay in the workspace](images/06-docker-agent-flow.gif)

*`agent { docker { ... } }`*

1. The agent pulls the image if it isn't there yet.
2. It starts a container and mounts the workspace.
3. The steps run inside the container.
4. The container is removed. The files stay in the workspace.

```groovy
pipeline {
    agent none

    stages {
        stage('Build') {
            agent { docker { image 'node:22-alpine' } }
            steps {
                sh 'node --version'
                sh 'mkdir -p dist && echo "console.log(42)" > dist/app.js'
                stash name: 'app', includes: 'dist/**'
            }
        }
        stage('Test') {
            agent { docker { image 'python:3.13-alpine' } }
            steps {
                unstash 'app'
                sh 'python3 -c "print(open(\'dist/app.js\').read())"'
            }
        }
    }
}
```

- `agent none` at the top: no executor is used until a stage needs one.
- Each stage may run on a different machine, with a different workspace. `stash` saves files on the controller, and `unstash` brings them back. Use it for small files only. Large results belong in an artifact store or registry.

No Node.js or Python is installed on the agent, and both versions are written in the `Jenkinsfile`.

Jenkins itself needs access to Docker for this. [Lesson 07](07-Docker-Images-Build%2C%20Scan%2C%20Push.md) sets it up and explains the risk.

## ☸️ 5. A Pod as the Agent

With the **Kubernetes** plugin, Jenkins creates a Pod for each build and deletes it afterwards. All containers in the Pod share the workspace.

```groovy
pipeline {
    agent {
        kubernetes {
            defaultContainer 'node'
            yaml '''
                apiVersion: v1
                kind: Pod
                spec:
                  containers:
                    - name: node
                      image: node:22-alpine
                      command: ["sleep"]
                      args: ["infinity"]
                      resources:
                        requests:
                          cpu: 250m
                          memory: 256Mi
            '''
        }
    }
    stages {
        stage('Build') {
            steps { sh 'node --version' }
        }
    }
}
```

- The plugin adds a container named `jnlp` by itself. It connects the Pod to Jenkins.
- `sleep infinity` keeps your container alive, so that Jenkins can run steps in it.
- `container('name') { ... }` switches to another container in the Pod.

Before this works, add the cluster under **Manage Jenkins → Clouds**, with a [ServiceAccount](../04-K8s/30-ServiceAccounts-and-Tokens.md) that may create Pods in **one** namespace.

## 🚑 6. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `There are no nodes with the label 'x'` | No agent has it, or the agent is offline | Check **Nodes** and the spelling |
| `Waiting for next available executor` | All are busy | Add executors or agents, and look for stuck builds |
| `java: command not found`, or an unsupported version | Java is missing or not in the PATH | Install Java 21, or set *JavaPath* |
| `docker: not found` | The agent has no Docker client | Choose another label, or see lesson 07 |
| Permission errors on files in a container | The container runs as another user | Don't write outside the workspace; set `HOME` to the workspace |
| `No such saved stash` | The name is wrong, or the earlier stage was skipped | Check the name and `when` |
| The Pod stays *Pending* | No room, or the image can't be pulled | `kubectl describe pod` |

## 🧪 7. Practice

1. Connect `agent1`, then set the controller's executors to 0. Run a pipeline with `agent any`. Where does it run?
2. In the Docker example, remove `unstash 'app'`. What could happen, and why not always?
3. A team runs 5 builds by day and 200 on release evenings. Which kind of agent fits?

<details>
<summary>Solutions</summary>

1. On `agent1`, because the controller has no executor left.
2. On another agent the file is missing and the stage fails. With only one agent, both stages may use the same workspace directory, so it can work by luck. Always pass files on explicitly.
3. Kubernetes Pods, or cloud machines created on demand: they grow with the load and cost little when idle.

</details>

## 🧹 8. Clean Up

```bash
docker rm -f agent1
docker network disconnect jenkins jenkins
docker network rm jenkins
rm jenkins_agent_key jenkins_agent_key.pub
```

Keep the network if you go straight on to the next lesson.

## 🎯 9. Interview Questions

**Q1. Static or temporary agents?**

Temporary by default: each build gets a clean and identical environment, and capacity follows demand. Static ones for special hardware or operating systems that can't run in containers.

**Q2. How do two stages on different agents share files?**

`stash` and `unstash` for small files, a registry or artifact store for large ones.

**Q3. Builds are waiting although agents are idle. Why?**

Usually labels: the idle agents don't match what the pipeline asks for. Other reasons are `disableConcurrentBuilds`, or agents marked offline.

## 📚 10. Official References

- [Using Jenkins agents](https://www.jenkins.io/doc/book/using/using-agents/)
- [Using Docker with Pipeline](https://www.jenkins.io/doc/book/pipeline/docker/)
- [Kubernetes plugin](https://plugins.jenkins.io/kubernetes/)

➡️ **Next:** [Building, scanning and pushing Docker images](07-Docker-Images-Build%2C%20Scan%2C%20Push.md)
