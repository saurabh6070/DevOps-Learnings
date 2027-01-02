# 🔐 Credentials, Plugins and Security

Jenkins can often push to Git, publish images and deploy to production. Whoever controls Jenkins controls those systems. This lesson shows how to store secrets and how to close the usual gaps.

## 🗝️ 1. Why Not Put Passwords in the Jenkinsfile?

A `Jenkinsfile` is in Git. Everyone with read access sees the password, and it stays in the history after you delete it. Jenkins stores secrets encrypted in its own **credentials store**, and the pipeline uses only a name, the **ID**.

| Kind | Example |
|---|---|
| Secret text | An API token |
| Username with password | A registry login |
| SSH username with private key | Git over SSH, connecting to an agent |
| Secret file | A kubeconfig file |

| Scope | Who can use it |
|---|---|
| **Global** | Every job |
| **System** | Jenkins itself, for example to connect agents; not available to jobs |
| **Folder** | Only jobs in that folder. Best for separating teams |

Add one: **Manage Jenkins → Credentials → (global) → Add Credentials**. For the examples below, create:

- *Secret text*, ID `demo-api-token`, any value
- *Username with password*, ID `demo-registry`, any values

Choose clear IDs such as `shop-registry-prod`. An ID can't be changed later.

## 🧪 2. Use Them in a Pipeline

![Animated flow: the pipeline asks for a credential by ID, the controller decrypts it, the agent gets it as a temporary variable, and the log shows stars instead of the value](images/05-credentials-flow.gif)

*How a secret reaches a build step*

1. The pipeline asks for a credential by its ID.
2. The controller reads it from the store and decrypts it.
3. The agent receives it as a variable, only for that block.
4. If the value appears in the output, Jenkins prints `****` instead.

```groovy
pipeline {
    agent any
    stages {
        stage('Call API') {
            environment {
                API_TOKEN = credentials('demo-api-token')
            }
            steps {
                sh 'echo "Token is $API_TOKEN"'
            }
        }
        stage('Log in') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'demo-registry',
                    usernameVariable: 'REG_USER',
                    passwordVariable: 'REG_PASS'
                )]) {
                    sh 'echo "Logging in as $REG_USER with $REG_PASS"'
                }
            }
        }
    }
}
```

The output shows that the secrets are hidden. The username is not treated as a secret (here it is `bob-user`):

```text
Token is ****
Logging in as bob-user with ****
```

Printing a secret is only for this demonstration. `withCredentials` is usually the better choice, because the secret exists only inside its block. For a username and password, the `credentials()` form also creates `NAME_USR` and `NAME_PSW`.

> ⚠️ **Masking is not protection.** It only hides the exact text. Anyone who can edit the pipeline can print the secret in another form, for example encoded, and read it. Real protection is limiting **who can change pipelines** and **what each credential may do**.

> ⚠️ Use **single quotes**: `sh 'curl -H "Authorization: Bearer $API_TOKEN" ...'`. In double quotes, Groovy inserts the secret into the command, where it can appear in the process list. Jenkins warns: *"A secret was passed to sh using Groovy String interpolation, which is insecure."*

## ♻️ 3. Better Than Stored Passwords

1. **No stored secret:** on AWS, give the agent machine an IAM role; on Azure, a managed identity.
2. **Short-lived secrets:** let the pipeline fetch them from Vault. See [Vault with Terraform](../05-Terraform/04-Vault-Dynamic-Secrets.md).
3. **Stored, but limited:** a token for one repository, replaced regularly.

If a secret leaks, **revoke it first**. Cleaning up logs or Git history comes afterwards.

## 🧩 4. Plugins

Every plugin is code that runs inside your controller. More plugins mean more updates, more conflicts and more weak points.

- Before installing, check on [plugins.jenkins.io](https://plugins.jenkins.io/) when it was last released, how many use it, and whether it has open security warnings.
- Remove plugins you don't use.
- Read the red warnings in **Manage Jenkins**. Jenkins publishes [security advisories](https://www.jenkins.io/security/advisories/) regularly.
- Update on a test instance first, and make a backup before updating (lesson 09).

| Plugin | Gives you |
|---|---|
| Pipeline | `Jenkinsfile` support |
| Git, GitHub Branch Source | Checkout, multibranch for GitHub |
| Credentials Binding | `withCredentials` |
| Docker Pipeline | `agent { docker { ... } }` |
| Kubernetes | Agents as Pods |
| Configuration as Code | Settings in a YAML file |
| Matrix Authorization | Detailed permissions |

## 👥 5. Users and Permissions

Two separate questions, in **Manage Jenkins → Security**:

- **Security Realm:** who are you? Jenkins' own users, LDAP or single sign-on.
- **Authorization:** what may you do?

| Strategy | Use it? |
|---|---|
| Anyone can do anything | Never |
| Logged-in users can do anything | Only alone on a laptop |
| Matrix-based, or project-based matrix | Yes: choose permissions for each user or group |

Give developers *Read* and *Build*. Keep *Administer* for very few people: an administrator can run any code on the controller and read every secret.

## 🛡️ 6. Security Checklist

- [ ] HTTPS in front of Jenkins; not reachable from the whole internet
- [ ] No anonymous access
- [ ] **0 executors on the controller**; builds run on agents ([lesson 06](06-Agents-Static%2C%20Docker%2C%20Kubernetes.md))
- [ ] Jenkins and its plugins are up to date
- [ ] Credentials in folders, each with the fewest rights possible
- [ ] Pull requests from strangers get no secrets
- [ ] Backups are made and protected, because they contain the encrypted secrets
- [ ] CSRF protection stays on; scripts use API tokens, not passwords

To set the controller's executors: **Manage Jenkins → Nodes → Built-In Node → Configure → Number of executors: 0**. Add an agent first, or builds will wait forever.

### 🔹 Script approval

If a pipeline uses a Groovy method that Jenkins doesn't consider safe, it stops with `Scripts not permitted to use method ...`. An administrator can allow it under **In-process Script Approval**. Don't approve out of habit: some methods give full control over Jenkins. Look for a normal step or plugin first.

## 🚑 7. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `Could not find credentials entry with ID 'x'` | Typing error, wrong folder, or *System* scope | Check the ID and its scope |
| The secret is visible in the log | Encoded, split, or from another source | Revoke it, then fix the command |
| `403 No valid crumb was included` | A script uses a password | Use an API token |
| Git: `Permission denied (publickey)` | Wrong key or user | Check the SSH credential; the user is usually `git` |

## 🧪 8. Practice

1. Run the pipeline above. Then change the first command to `echo "$API_TOKEN" | rev`, which reverses the text. What appears in the log?
2. Two teams share one Jenkins. How do you make sure that team A can't use team B's production password?
3. A colleague asks for admin rights "just to install a plugin". What do you answer?

<details>
<summary>Solutions</summary>

1. The reversed secret appears, and anyone can turn it round again. Jenkins also hides some common forms, such as base64, but it can't know every form. Masking prevents accidents, not attacks.
2. One folder per team, the credentials stored in the folder, and permissions per folder.
3. Ask which problem the plugin solves, check it, test it on a second instance, and install it yourself. Admin rights would give access to every secret.

</details>

## 🎯 9. Interview Questions

**Q1. How do you handle secrets in Jenkins?**

Best is not to store them: roles or managed identities, or short-lived secrets from Vault. Otherwise use the credentials store with folder scope and limited rights, `withCredentials`, and single quotes in `sh`.

**Q2. Is a masked secret safe?**

Safe from accidental display, but not from someone who can edit the pipeline. Control who can change pipelines.

**Q3. Why should the controller have no executors?**

Build code would run with access to Jenkins home, where secrets and their keys are stored.

## 📚 10. Official References

- [Using credentials](https://www.jenkins.io/doc/book/using/using-credentials/)
- [Securing Jenkins](https://www.jenkins.io/doc/book/security/)
- [Credentials Binding steps](https://www.jenkins.io/doc/pipeline/steps/credentials-binding/)

➡️ **Next:** [Agents: static, Docker and Kubernetes](06-Agents-Static%2C%20Docker%2C%20Kubernetes.md)
