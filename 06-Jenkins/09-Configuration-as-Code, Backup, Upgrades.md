# 🔧 Configuration as Code, Backup, Upgrades and Troubleshooting

Pipelines are in Git, but Jenkins' own settings are not, until you put them there. This lesson makes a Jenkins server that you can rebuild, restore and upgrade without fear.

## 📜 1. Configuration as Code (JCasC)

The **Configuration as Code** plugin reads the settings from a YAML file when Jenkins starts. You need three files in one directory.

`plugins.txt`, one plugin per line:

```text
configuration-as-code
workflow-aggregator
git
credentials-binding
timestamper
```

`jenkins.yaml`:

```yaml
jenkins:
  systemMessage: "Managed by code. Changes made here will be lost."
  numExecutors: 0
  securityRealm:
    local:
      allowsSignup: false
      users:
        - id: "admin"
          password: "${ADMIN_PASSWORD}"
  authorizationStrategy:
    loggedInUsersCanDoAnything:
      allowAnonymousRead: false
unclassified:
  location:
    url: "http://localhost:8080/"
```

`Dockerfile`:

```dockerfile
FROM jenkins/jenkins:lts-jdk21
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
COPY jenkins.yaml /usr/share/jenkins/jenkins.yaml
ENV CASC_JENKINS_CONFIG=/usr/share/jenkins/jenkins.yaml
ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false"
```

```bash
docker build -t jenkins-casc:1 .
read -rs ADMIN_PASSWORD && export ADMIN_PASSWORD      # Type a password, then Enter
docker run -d --name jenkins-casc -p 8081:8080 -e ADMIN_PASSWORD jenkins-casc:1
```

**Verify:** open `http://localhost:8081`, log in as `admin`, and look for the system message. There is no setup wizard.

- `${ADMIN_PASSWORD}` comes from the environment. Never write secrets in the file.
- `numExecutors: 0` follows the rule from [lesson 05](05-Credentials%2C%20Plugins%2C%20Security.md): no builds on the controller.
- To start from an existing server, use **Manage Jenkins → Configuration as Code → Download Configuration**. Read the result and keep only what you need.

> 💡 For production, add versions to `plugins.txt`, such as `git:<version>`. Otherwise the same file builds a different server next month.

## 💾 2. What to Back Up

Everything is in Jenkins home:

| Path | Content | Back up? |
|---|---|---|
| `*.xml` | Global settings | Yes |
| `jobs/*/config.xml` | Job definitions | Yes |
| `jobs/*/builds/` | Build history and logs | If you need the history; it is large |
| `credentials.xml`, `users/` | Encrypted secrets, accounts | Yes |
| `secrets/` | Keys for decrypting | Yes, but keep `master.key` **separately** |
| `plugins/` | Installed plugins | Not with a `plugins.txt` |
| `workspace/`, `caches/`, `war/` | Temporary files | No |

> 🔐 With `master.key` and the rest of the backup, anyone can decrypt every credential. Jenkins recommends that you never put this key in the normal backup, and store it somewhere safer.

## 🗄️ 3. Back Up and Restore

![Animated flow: stop Jenkins, save Jenkins home without the master key, save the key separately, restore both into a new volume and start Jenkins from it](images/09-backup-restore-flow.gif)

*A backup, and the test that proves it*

1. Stop Jenkins, so that files don't change while they are copied.
2. Save Jenkins home without the key and the temporary files.
3. Save the key in a different, safer place.
4. Unpack the backup into a new, empty volume.
5. Copy the key into the same volume.
6. Start Jenkins from that volume and check it.

```bash
mkdir -p backup key && chmod 700 key
STAMP=$(date +%F)

docker stop jenkins
docker run --rm -v jenkins_home:/data:ro -v "$PWD/backup:/backup" alpine \
  tar -czf "/backup/jenkins-$STAMP.tar.gz" \
  --exclude=./secrets/master.key --exclude=./workspace --exclude=./caches --exclude=./war \
  -C /data .
docker run --rm -v jenkins_home:/data:ro -v "$PWD/key:/key" alpine \
  cp /data/secrets/master.key /key/master.key
docker start jenkins
```

Test the restore in a **new** volume, never over the running one:

```bash
docker volume create jenkins_restore
docker run --rm -v jenkins_restore:/data -v "$PWD/backup:/backup:ro" -v "$PWD/key:/key:ro" alpine sh -c "
  tar -xzf /backup/jenkins-$STAMP.tar.gz -C /data &&
  cp /key/master.key /data/secrets/master.key &&
  chown -R 1000:1000 /data"

docker run -d --name jenkins-restore -p 8082:8080 \
  -v jenkins_restore:/var/jenkins_home jenkins/jenkins:lts-jdk21
```

Open `http://localhost:8082`. Your jobs must be there, and a pipeline that uses a credential must work. Use the same image as the original if you built your own.

> ⚠️ The restored copy is a **second Jenkins with the same jobs and credentials**. Its timers can start real deployments. Test it where it can't reach production, and delete it afterwards.

```bash
docker rm -f jenkins-restore jenkins-casc
docker volume rm jenkins_restore
```

A backup that was never restored is only a hope.

## ⬆️ 4. Upgrades

1. Read the [LTS upgrade guide](https://www.jenkins.io/doc/upgrade-guide/) for every version between yours and the new one. Check the Java version it needs.
2. Make a backup.
3. Try the new version on the restored copy.
4. Tell the users, and choose **Manage Jenkins → Prepare for Shutdown**. Running builds finish and no new ones start.
5. Upgrade Jenkins, then the plugins.
6. Run an important pipeline to check.

```bash
# Docker: new image, same volume
docker pull jenkins/jenkins:lts-jdk21
docker rm -f jenkins
# run the docker run command from lesson 02 again

# Ubuntu
sudo apt update && sudo apt install --only-upgrade jenkins
```

**Going back:** restore the backup *and* the old version together. Older versions often can't read settings saved by newer ones.

## 🚑 5. Troubleshooting Jenkins Itself

Start with the log: `docker logs jenkins`, `sudo journalctl -u jenkins`, or **Manage Jenkins → System Log**.

| Symptom | Likely cause | What to do |
|---|---|---|
| Jenkins doesn't start | Wrong Java version, a broken plugin, a full disk | Read the last error in the log; check `df -h` |
| Doesn't start after a plugin update | That plugin | Rename `plugins/<name>.jpi` to `<name>.jpi.disabled` and restart |
| Very slow | Too little memory, builds on the controller, endless history | Use agents, `buildDiscarder`, and then more memory |
| `No space left on device` | Old builds, workspaces, images | Find it with `du -sh jobs/* workspace/*`, then set `buildDiscarder` |
| Queue grows | Agents offline or labels don't match | **Manage Jenkins → Nodes** |
| Locked out after changing security settings | Wrong authorization | Restore `config.xml` from the backup |

### 🔹 A method for any problem

1. **What changed?** An update, a new plugin, a full disk, an expired certificate?
2. **How many are affected?** One job: look at the job. All jobs on one agent: look at the agent. Everything: look at the controller.
3. **Read the first error**, not the last one.
4. Change **one** thing at a time.

## 📈 6. What to Watch

- Free disk space on the controller and agents
- Memory of the controller
- Length of the build queue and waiting time
- Share of failed builds
- Age of the last **tested** backup

The **Prometheus metrics** plugin makes these available to [Prometheus and Grafana](../04-K8s/51-Prometheus-and-Grafana.md).

## 🧪 7. Practice

1. Change `systemMessage` in `jenkins.yaml`, build version 2 and replace the container. Did you need the web page?
2. Back up your Jenkins, restore it without `master.key`, and try a pipeline with a credential. What happens?
3. Jenkins fails to start after a plugin update. Write down your first four steps.

<details>
<summary>Solutions</summary>

1. No. That is the point: every change is a file in Git.
2. The jobs are there, but the credentials can't be decrypted. Even API tokens stop working, and the log shows `BadPaddingException`. The key is as important as the backup itself.
3. Read the log and find the plugin's name. Disable that plugin by renaming its file. Restart. Then look for a fixed version, or restore the backup if other plugins depend on it.

</details>

## 🎯 8. Interview Questions

**Q1. How would you rebuild a lost Jenkins server?**

Build the image from Git with `plugins.txt` and `jenkins.yaml`, get the secrets from a secret store or from the backup plus its key, and let a multibranch job find the pipelines. History comes from the backup.

**Q2. Why keep `master.key` apart from the backup?**

Together they reveal every stored secret. Separately, a stolen backup is much less useful.

**Q3. How do you upgrade with little risk?**

Read the upgrade guide, back up, test on a restored copy, let running builds finish, upgrade, check, and have a tested way back.

## 📚 9. Official References

- [Configuration as Code](https://www.jenkins.io/projects/jcasc/)
- [Backing up and restoring](https://www.jenkins.io/doc/book/system-administration/backing-up/)
- [Upgrade guide](https://www.jenkins.io/doc/upgrade-guide/)

➡️ **Next:** [Interview questions](10-Interview-Questions.md)
