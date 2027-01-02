# 🔔 Triggers, Webhooks and Multibranch Pipelines

So far you clicked **Build Now**. In real projects a push starts the build, and every branch and pull request gets its own.

## ⏰ 1. Ways to Start a Build

| Trigger | How it works | Use it for |
|---|---|---|
| **Webhook** | The Git server calls Jenkins after a push | The normal choice; starts within seconds |
| **Poll SCM** | Jenkins asks Git regularly whether something changed | When Git can't reach Jenkins |
| **Cron** | A timetable | Nightly tests, clean-up |
| **Upstream** | Another job finished | Chains of jobs |
| **Manual / API** | A click or an HTTP call | Releases |

Polling is like opening your letterbox every five minutes. A webhook is the postman ringing the bell.

## 🗓️ 2. Cron and Polling

```groovy
triggers {
    cron('H 2 * * 1-5')         // Once between 02:00 and 02:59, Monday to Friday
    pollSCM('H/5 * * * *')      // Every 5 minutes, build only if something changed
}
```

The five fields are minute, hour, day of month, month and day of week.

**`H` means "a fixed minute chosen from the job's name".** If 100 jobs used `0 2 * * *`, all would start at 02:00 and overload Jenkins. `H` spreads them out, and each job keeps its own time.

> ⚠️ Triggers in a `Jenkinsfile` become active only after the job has run once.

## 🪝 3. Webhooks from GitHub

![Animated flow: a push reaches GitHub, GitHub calls the Jenkins webhook, Jenkins finds the matching job, checks out the commit, builds it and reports the status back](images/04-webhook-flow.gif)

*From push to status*

1. You push a commit.
2. GitHub sends an HTTP request to Jenkins.
3. Jenkins finds the jobs that use this repository.
4. An agent checks out the commit and builds it.
5. Jenkins reports the result to GitHub, where it appears beside the commit.

Set it up:

1. In GitHub, open **Settings → Webhooks → Add webhook**.
2. **Payload URL:** `https://<your-jenkins>/github-webhook/`. The slash at the end is required.
3. **Content type:** `application/json`.
4. Enter a **Secret**, a long random text. Add the same secret in Jenkins as a *Secret text* credential and select it under **Manage Jenkins → System → GitHub → Advanced → Shared secrets**. Jenkins can then refuse faked requests.
5. Choose **Just the push event**. For pull requests in a multibranch job, also select **Pull requests**.
6. In a normal pipeline job, tick **GitHub hook trigger for GITScm polling**. A multibranch job doesn't need this.

**Verify:** push a commit, then open the webhook in GitHub and look at **Recent Deliveries**. A green tick means Jenkins answered.

> 💡 GitHub can't reach `localhost` or a private server. Use polling for practice. At work, put Jenkins behind HTTPS and a reverse proxy, and allow only what is needed.

## 🌿 4. Multibranch Pipelines

A normal pipeline job builds one branch. A **multibranch pipeline** scans the repository and creates a job for every branch and pull request that contains a `Jenkinsfile`. When a branch is deleted, its job goes too.

1. **New Item → Multibranch Pipeline**.
2. Under **Branch Sources**, add **GitHub** or **Git**, the repository and, if it is private, credentials.
3. Under **Scan Multibranch Pipeline Triggers**, tick **Periodically if not otherwise run**, for example every hour. This catches missed webhooks.
4. Save. Jenkins scans the repository at once.

One file now behaves differently on each branch:

```groovy
pipeline {
    agent any
    stages {
        stage('Test') {
            steps { sh 'echo "Testing branch $BRANCH_NAME"' }
        }
        stage('Deploy') {
            when { branch 'main' }
            steps { sh 'echo "Deploying $BRANCH_NAME"' }
        }
    }
}
```

On a feature branch the log shows:

```text
Testing branch feature-login
Stage "Deploy" skipped due to when conditional
```

| Variable | Value |
|---|---|
| `BRANCH_NAME` | The branch, or `PR-12` for a pull request |
| `CHANGE_ID` | The pull request number; only in pull request builds |
| `CHANGE_TARGET` | The branch it will be merged into |

For steps that belong only to pull requests, use `when { changeRequest() }`.

## 🔐 5. Pull Requests from Strangers

A `Jenkinsfile` is code. If Jenkins builds pull requests from forks of a public repository, anyone can change the `Jenkinsfile` and try to print your secrets.

- In the GitHub branch source, keep **Trust** for forks at *From users with Admin or Write permission*, or stricter.
- Don't give deployment credentials to pull request builds.
- Run them on separate, temporary agents.

## ✅ 6. Protect `main`

Builds help only if people can't ignore them. In GitHub, add a rule for `main` that requires a pull request and a successful Jenkins check. See [Git branching and pull requests](../01-Git/07-Remotes%2C%20Upstream%2C%20Pull-Requests.md).

## 🚑 7. Troubleshooting

| Symptom | Check |
|---|---|
| Nothing happens after a push | **Recent Deliveries** in GitHub: no answer means a network problem; 403 means security settings; 404 often means the final `/` is missing |
| Delivery is green, but no build | Is the trigger ticked? Is the repository URL in the job the same? Has the job run once? |
| A branch has no job | Does it contain a `Jenkinsfile`? Look at **Scan Repository Log** |
| `when { branch 'main' }` is always skipped | It works only in multibranch jobs |
| Two builds for each push | Polling and a webhook are both active, or both branch and pull request are built |

## 🧪 8. Practice

1. Write a cron line for every Sunday at some time between 03:00 and 03:59.
2. Create a multibranch job with the pipeline above and push a branch named `feature-login`. Which stage is skipped?
3. Delete the branch and choose **Scan Repository Now**. What happens to its job?

<details>
<summary>Solutions</summary>

1. `cron('H 3 * * 0')`
2. `Deploy`, because the branch is not `main`.
3. Jenkins removes or disables the job, depending on the **Orphaned Item Strategy** of the multibranch project.

</details>

## 🎯 9. Interview Questions

**Q1. Webhook or polling?**

Webhook: it is immediate and causes no load while nothing changes. Polling is the fallback when the Git server can't reach Jenkins.

**Q2. What does `H` do in a Jenkins schedule?**

It picks a stable time from a hash of the job name, which spreads the load.

**Q3. How do you deploy only from `main`, but test every branch?**

A multibranch pipeline with one `Jenkinsfile`, and `when { branch 'main' }` on the deploy stage. Protect `main` so that only reviewed and tested changes get there.

## 📚 10. Official References

- [Branches and pull requests](https://www.jenkins.io/doc/book/pipeline/multibranch/)
- [Trigger syntax](https://www.jenkins.io/doc/book/pipeline/syntax/#triggers)
- [GitHub plugin](https://plugins.jenkins.io/github/)

➡️ **Next:** [Credentials, plugins and security](05-Credentials%2C%20Plugins%2C%20Security.md)
