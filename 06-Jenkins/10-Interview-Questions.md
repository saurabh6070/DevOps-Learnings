# 🎯 Jenkins Interview Questions

Try to answer aloud before you read on. Interviewers look for the *reason* behind an answer, and for what you would check first. Each lesson also ends with its own questions.

![Diagram: four areas of Jenkins questions: pipelines, infrastructure, security and operations, all around the idea of a safe and repeatable release](images/10-interview-map.png)

*What interviewers ask about*

## 🟢 1. Basics

**Q1. What is Jenkins, in two sentences?**

An open-source automation server that builds, tests and deploys software when something happens, such as a Git push. It is extended with plugins and runs on your own infrastructure.

**Q2. What is the difference between a controller, an agent and an executor?**

The controller plans and shows; agents run builds; an executor is one place for a running build on an agent.

**Q3. Freestyle job or pipeline?**

Pipeline. It is code in Git: reviewed, versioned, and easy to restore. Freestyle jobs are configured by clicking and are hard to reproduce.

**Q4. What happens between `git push` and a finished build?**

The Git server calls a webhook. Jenkins finds the matching job and puts a build in the queue. A free agent with the right label takes it, checks out the commit and runs the stages. The status goes back to the Git server.

**Q5. How does Jenkins know that a command failed?**

From its exit code. In a pipe such as `test | tee log`, the shell reports only the last command, so failures can be hidden. In a `sh` step with Bash, use `set -o pipefail`.

## 🟡 2. Pipelines

**Q6. Explain `agent none`.**

No agent is reserved for the whole pipeline; each stage asks for its own. Useful with `input`, so that a waiting pipeline doesn't block an executor.

**Q7. What is the difference between `environment`, `params` and `env`?**

`environment` is the block that sets variables. `env` reads and sets them in Groovy. `params` holds the values chosen when the build was started.

**Q8. `archiveArtifacts` or `stash`?**

`archiveArtifacts` keeps files with the build, for people to download. `stash` passes files between stages of one run.

**Q9. How do you run only the parts of a large repository that changed?**

`when { changeset 'backend/**' }` for stages. For large repositories also use sparse checkout, as in the [Git lesson](../01-Git/14-Git-LFS-and-Sparse-Checkout.md).

**Q10. Two builds of the same job deploy at once. How do you prevent it?**

`disableConcurrentBuilds()` within one job. For several jobs that use the same environment, the Lockable Resources plugin and its `lock` step.

## 🔴 3. Security and Operations

**Q11. A secret was printed in a build log. What do you do?**

Revoke and replace it immediately, because people may already have read it. Then check where it was used, delete the log, fix the pipeline, and limit what the new secret may do.

**Q12. How would you make Jenkins highly available?**

Open-source Jenkins has one active controller. So aim for fast recovery: configuration as code, pipelines in Git, tested backups, storage that survives the machine, and temporary agents. Say this honestly in an interview; many candidates claim that two active controllers are possible.

**Q13. How do you reduce the number of plugins?**

List what is used, prefer command-line tools in container images over plugins for each tool, remove the rest on a test instance first, and keep the list in `plugins.txt`.

**Q14. Jenkins is slow. Where do you look?**

First decide which part: the page, the queue or the builds. For the page: memory, disk and builds running on the controller. For the queue: number of agents and labels. For builds: timestamps, caches and parallel stages.

**Q15. When would you *not* choose Jenkins?**

For a small team whose code is on GitHub or GitLab, the built-in CI needs less maintenance. Jenkins is worth it with private networks, special hardware, or many existing pipelines.

## 🏢 4. Scenarios

**Q16. The pipeline is green, but production is broken. What was missing?**

Nothing checked the running system. Add a smoke test after deployment, watch error rates, and have a rollback ready. Also check that the same image was tested and deployed.

**Q17. A test fails about once in ten runs. What do you do?**

Don't just add `retry`. Find the cause: timing, shared data or order of tests. Until it is fixed, separate the test, make its failures visible, and give someone the task.

**Q18. A developer needs to deploy a fix at night, but the approver is asleep.**

Agree on an emergency process beforehand: a second approver or an on-call person, a fast but still tested path, and a review the next day. Don't remove the approval.

**Q19. Design CI/CD for a service on Kubernetes.**

Jenkins: multibranch, tests, one image tagged with the commit, scan, push. Then Jenkins changes the tag in a config repository, and Argo CD deploys to staging. A pull request promotes the same tag to production. Undo with `git revert`.

**Q20. You take over an old Jenkins with 300 jobs and no documentation. First month?**

Backup and a test restore. Update the security-critical parts. Find out which jobs are still used. Move builds off the controller. Then put settings into code and convert the most important jobs to a `Jenkinsfile`, one at a time.

## ⚡ 5. Quick Reference

| Task | Code |
|---|---|
| Any agent | `agent any` |
| Agent by label | `agent { label 'linux' }` |
| Container | `agent { docker { image 'node:22-alpine' } }` |
| Only on main | `when { branch 'main' }` |
| Run together | `parallel { stage(...) { } stage(...) { } }` |
| Ask a person | `input { message 'Deploy?' }` |
| Time limit | `options { timeout(time: 10, unit: 'MINUTES') }` |
| Keep 10 builds | `options { buildDiscarder(logRotator(numToKeepStr: '10')) }` |
| Secret | `withCredentials([string(credentialsId: 'id', variable: 'TOKEN')]) { }` |
| Output of a command | `sh(script: 'cmd', returnStdout: true).trim()` |
| Keep a file | `archiveArtifacts artifacts: 'dist/**'` |
| Test results | `junit 'reports/*.xml'` |
| Clean up | `post { cleanup { deleteDir() } }` |

## 🧪 6. Final Exercise

Build a complete pipeline for a small application of your own:

1. Multibranch, started by a push or by polling
2. Tests in a container
3. One image, tagged with the commit
4. A scan that can stop the pipeline
5. Push only from `main`, with the login from the credentials store
6. Timeouts and cleanup

Then explain each decision to someone else in five minutes. If you can do that, you are ready for the interview.

➡️ **Continue with:** [Argo CD](../07-ArgoCD/README.md)
