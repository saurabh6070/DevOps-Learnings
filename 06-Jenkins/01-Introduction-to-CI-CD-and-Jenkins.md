# 🔧 Introduction to CI/CD and Jenkins

This lesson explains the problem CI/CD solves, how Jenkins is built, and what a pipeline looks like. You install Jenkins in the [next lesson](02-Installation-and-First-Pipeline.md).

## 😰 1. The Problem: Releasing by Hand

Imagine a team without automation. On release day someone pulls the code, builds it on a laptop, copies the files to a server and restarts the service.

| What goes wrong | Why |
|---|---|
| "It works on my machine" | Every laptop has different versions and settings |
| Bugs are found late | Nobody runs all the tests after each change |
| Merges are painful | Everyone's work is combined once, just before the release |
| Steps are forgotten | The process lives in one person's head |
| Nobody knows what is running | There is no record of who released which version |

The fix is to let a machine repeat the same steps after every change, and keep a record.

## 🔁 2. CI, Continuous Delivery and Continuous Deployment

| Term | Meaning | Who releases to production? |
|---|---|---|
| **Continuous Integration (CI)** | Merge small changes often; each one is built and tested automatically | Not covered by CI |
| **Continuous Delivery (CD)** | Every change that passes is ready to release | A person approves |
| **Continuous Deployment (CD)** | Every change that passes is released | Nobody; it is automatic |

> 💡 "CD" can mean either one. In an interview, say which you mean. The only difference is the manual approval.

![Animated flow: a developer pushes code to a Git repository, Jenkins is notified, an agent builds and tests the code, and the result is deployed or reported back](images/01-ci-cd-flow.gif)

*One change moving through CI/CD*

1. A developer pushes a change to the Git repository.
2. The repository tells Jenkins about it, usually through a webhook.
3. The Jenkins controller gives the work to an agent.
4. The agent builds the code and runs the tests.
5. If everything passes, the agent deploys the new version.

If a step fails, the pipeline stops there, and the developer is told within minutes instead of weeks.

## 🤵 3. What is Jenkins?

**Jenkins** is a free, open-source automation server written in Java. It watches for events, such as a Git push, and runs the steps you define.

By itself Jenkins knows very little. **Plugins** teach it to work with Git, Docker, cloud providers, chat tools and much more. That is its strength, because it can automate almost anything, and its cost, because plugins must be kept updated.

## 🏗️ 4. Jenkins Architecture

![Architecture diagram: users and Git connect to the Jenkins controller, which stores data in Jenkins home and sends builds to a Linux agent, a Docker agent and a Windows agent](images/01-jenkins-architecture.png)

*The controller plans the work; agents do it*

| Part | What it does |
|---|---|
| **Controller** | Serves the web page, stores configuration, schedules builds |
| **Agent** | A machine or container that runs the build steps |
| **Executor** | One slot for a build. An agent with 2 executors runs 2 builds at once |
| **Jenkins home** | The directory with all jobs, settings, plugins and build history; `/var/lib/jenkins` on Ubuntu, `/var/jenkins_home` in the Docker image |
| **Workspace** | The directory on the agent where a build's files are placed |

Think of a restaurant. The controller is the manager who takes orders and decides who cooks. Agents are the cooks, and executors are how many dishes each can prepare at once. The comparison breaks down in one place: Jenkins agents are often created for one build and thrown away afterwards.

> ⚠️ **Don't run production builds on the controller.** Build steps run code from your repositories. On the controller, that code could read Jenkins' own files, including stored credentials, and a heavy build could freeze Jenkins for everyone.

> 💡 Older articles say *master* and *slave*. The current terms are *controller* and *agent*.

## 📄 5. What a Pipeline Looks Like

A **pipeline** is the list of steps written as code, in a file called `Jenkinsfile` that is stored in Git beside the application:

```groovy
pipeline {
    agent any                      // Run on any free agent

    stages {
        stage('Build') {           // A named part, shown in the Jenkins page
            steps {
                sh 'echo Building' // sh runs a shell command
            }
        }
        stage('Test') {
            steps {
                sh 'echo Testing'
            }
        }
    }
}
```

| Word | Meaning |
|---|---|
| `pipeline` | Everything is inside this block |
| `agent` | Where to run |
| `stages` / `stage` | The phases, run from top to bottom |
| `steps` | The commands inside a stage |

If one stage fails, the later ones are skipped.

### 🔹 Pipeline or freestyle job?

| | Freestyle job | Pipeline |
|---|---|---|
| Defined by | Clicking in the web page | A `Jenkinsfile` in Git |
| Reviewed in a pull request | No | Yes |
| History of changes | Needs a plugin | Git history |
| Survives losing the server | Only with a backup | Yes, it is in Git |
| Good for | Seeing how Jenkins works | Real projects |

These notes use pipelines from the start.

## ⚖️ 6. When to Choose Jenkins

| Tool | Runs where | Choose it when |
|---|---|---|
| **Jenkins** | Your own servers | You need full control, private networks or unusual tools |
| **GitHub Actions** | GitHub's or your own machines | Your code is on GitHub and you want little to maintain |
| **GitLab CI/CD** | GitLab's or your own machines | Your code is on GitLab |
| **Argo CD** | Inside Kubernetes | You need to deploy to Kubernetes from Git; it does not build code |

Jenkins is free to download, but not free to run: someone must maintain its server, plugins, backups and security.

## 🧪 7. Practice

1. A team merges daily and every merge is tested. A manager clicks a button to release. Which practices are they using?
2. An agent has 3 executors and 5 builds are waiting. What happens?
3. Why is a `Jenkinsfile` in Git better than settings typed into the web page? Give two reasons.
4. The "Test" stage fails. Does "Deploy" run?

<details>
<summary>Solutions</summary>

1. Continuous integration and continuous **delivery**. It would be continuous *deployment* without the button.
2. Three builds run on that agent and two wait in the queue, unless another agent has a free executor.
3. Any two: changes are reviewed, there is a history, the pipeline can be restored with the code, and each branch can have its own version.
4. No. By default a failed stage stops the pipeline.

</details>

## 🎯 8. Interview Questions

**Q1. What is the difference between continuous delivery and continuous deployment?**

Both keep every passing change ready to release. Delivery waits for a person to approve production; deployment does not.

**Q2. What does the controller do, and why not build on it?**

It schedules builds, serves the UI and stores configuration. Building on it exposes credentials to untrusted code and lets a heavy build slow down the whole system. Builds belong on agents.

**Q3. Your Jenkins server is destroyed. What do you need to rebuild it?**

A backup of Jenkins home, above all its configuration, credentials and the keys that decrypt them. Pipelines are safe in Git if you used `Jenkinsfile`s.

## 📚 9. Official References

- [Jenkins glossary](https://www.jenkins.io/doc/book/glossary/)
- [Pipeline overview](https://www.jenkins.io/doc/book/pipeline/)
- [Controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/)

➡️ **Next:** [Installation and first pipeline](02-Installation-and-First-Pipeline.md)
