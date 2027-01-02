# 🛠️ Jenkins Installation and First Pipeline

You will install Jenkins, run a pipeline that builds and tests something, break it on purpose, and then load it from Git.

> 💡 New to the terms *controller*, *agent* and *stage*? Read [lesson 01](01-Introduction-to-CI-CD-and-Jenkins.md) first.

## 📋 1. Choose a Way to Install

| Way | Best for |
|---|---|
| **Docker** (section 2) | Learning on a laptop; easy to delete |
| **Ubuntu package** (section 3) | A server or EC2 machine that stays |

Jenkins needs **Java 21 or 25**. The Docker image already contains it. Older guides install Java 11 or 17; current Jenkins versions do not start with those.

Use the **LTS** (long-term support) release. Weekly releases get features sooner but are tested less.

## 🐳 2. Install with Docker

```bash
docker volume create jenkins_home

docker run -d --name jenkins \
  -p 8080:8080 \
  -v jenkins_home:/var/jenkins_home \
  --restart unless-stopped \
  jenkins/jenkins:lts-jdk21
```

- `-p 8080:8080` opens the web page on port 8080.
- `-v jenkins_home:/var/jenkins_home` keeps jobs and settings in a volume. Without it you could lose everything when the container is removed.
- `--restart unless-stopped` starts Jenkins again after a reboot.

Verify, and read the first password:

```bash
docker logs jenkins 2>&1 | grep "fully up and running"
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

If the first command prints nothing, wait a minute and run it again. Then go to section 4.

## 🐧 3. Install on Ubuntu or Debian

Install Java **first**. If Jenkins is installed before Java, its service may fail to start.

```bash
sudo apt update
sudo apt install fontconfig openjdk-21-jre
java -version
```

Add the Jenkins LTS repository and install:

```bash
sudo mkdir -p /etc/apt/keyrings
sudo wget -O /etc/apt/keyrings/jenkins-keyring.asc \
  https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key
echo "deb [signed-by=/etc/apt/keyrings/jenkins-keyring.asc]" \
  https://pkg.jenkins.io/debian-stable binary/ | sudo tee \
  /etc/apt/sources.list.d/jenkins.list > /dev/null
sudo apt update
sudo apt install jenkins
```

> ⚠️ The key's name contains a year, because Jenkins replaces its signing key from time to time. If `apt update` reports a signature error, copy the current commands from the [official page](https://www.jenkins.io/doc/book/installing/linux/).

Verify, and read the first password:

```bash
sudo systemctl enable --now jenkins
sudo systemctl status jenkins
sudo cat /var/lib/jenkins/secrets/initialAdminPassword
```

> 🔐 **On a cloud machine**, allow port 8080 in the security group only from your own IP address. A Jenkins server open to the internet is a common target, because it holds credentials for your other systems.

## 🔓 4. First Login

1. Open `http://localhost:8080`, or `http://<server-ip>:8080`.
2. Paste the password into **Unlock Jenkins**.
3. Choose **Install suggested plugins**. These include Git and Pipeline.
4. Create your admin user. Don't keep using the generated password.
5. Keep the suggested URL and finish.

## 🚀 5. Your First Pipeline

1. Click **New Item**, enter `hello-pipeline`, choose **Pipeline**, then **OK**.
2. Scroll to **Pipeline** and keep **Pipeline script** selected.
3. Paste this and click **Save**:

```groovy
pipeline {
    agent any

    environment {
        APP_NAME = 'shop'
    }

    stages {
        stage('Build') {
            steps {
                sh 'mkdir -p dist'
                sh 'echo "$APP_NAME build $BUILD_NUMBER" > dist/app.txt'
            }
        }
        stage('Test') {
            steps {
                sh 'grep "$APP_NAME" dist/app.txt'
            }
        }
    }

    post {
        success {
            archiveArtifacts artifacts: 'dist/app.txt'
        }
        failure {
            echo 'Build failed. Open the first red stage.'
        }
    }
}
```

4. Click **Build Now**.

What is new here:

- `environment` sets variables for every stage.
- `BUILD_NUMBER` is one of the variables Jenkins sets for you. It grows by one with each build.
- `grep` is our small test: it fails if the text is missing.
- `post` runs after the stages. `success` and `failure` choose what happens for each result.
- `archiveArtifacts` keeps a file with the build, so you can download it later.

> 💡 The `sh` commands use **single quotes**, so the shell fills in `$APP_NAME`. With double quotes Jenkins fills it in first. That matters for passwords: in double quotes they can leak into logs and process lists.

> ⚠️ `agent any` runs on the controller here, because this small installation has no other agent. That is fine for learning only.

## 🔍 6. Read the Result

Open build **#1** and click **Console Output**:

```text
Running on Jenkins in /var/jenkins_home/workspace/hello-pipeline
[Pipeline] { (Build)
+ mkdir -p dist
+ echo shop build 1
[Pipeline] { (Test)
+ grep shop dist/app.txt
shop build 1
Archiving artifacts
Finished: SUCCESS
```

(Shortened.) Lines starting with `+` are the shell commands that ran. The last line is the result.

## 💥 7. Break It on Purpose

In **Configure**, change the test to look for a word that isn't there, save, and build again:

```groovy
sh 'grep "payment" dist/app.txt'
```

```text
[Pipeline] { (Test)
+ grep payment dist/app.txt
Build failed. Open the first red stage.
ERROR: script returned exit code 1
Finished: FAILURE
```

Jenkins does not understand your test. It only looks at the **exit code**: `0` means success and anything else means failure.

To investigate any failed build, work in this order:

1. **Stage:** which one failed first?
2. **Command:** what is the last `+` line before the error?
3. **Message:** what did that command print?
4. **Agent:** which machine ran it? Does that machine have the tool?

Put `$APP_NAME` back and check that the build is green again.

## 🌿 8. Load the Pipeline from Git

![Animated flow: the job reads the Jenkinsfile from Git, starts a build, runs the stages and shows the result](images/02-pipeline-from-git-flow.gif)

*From the repository to a result*

1. The job reads the Jenkinsfile from the repository.
2. It starts a build, and the code is checked out.
3. The stages run one after the other.
4. If a stage fails, the later stages are skipped and the build fails.

Typing pipelines into Jenkins is only for experiments. In real projects the file lives in the repository.

1. Save the pipeline from section 5 as a file named `Jenkinsfile`, with no extension, at the top of a Git repository.
2. Commit and push it:

```bash
git add Jenkinsfile
git commit -m "Add Jenkins pipeline"
git push
```

3. In Jenkins create another **Pipeline** job, `from-git`.
4. Under **Pipeline**, set:

| Field | Value |
|---|---|
| Definition | Pipeline script from SCM |
| SCM | Git |
| Repository URL | `https://github.com/<your-user>/<your-repo>.git` |
| Branch Specifier | `*/main` |
| Script Path | `Jenkinsfile` |

5. Save and click **Build Now**.

The output now begins with a **Checkout SCM** stage. Jenkins added it: it downloads your code to the workspace before your own stages start.

A public repository needs no credentials. For a private one, add them under **Credentials** in Jenkins. Never write them in the `Jenkinsfile`.

## 🚑 9. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `port is already allocated` | Something else uses 8080 | Use `-p 8081:8080` and open port 8081 |
| Service fails: no valid Java found | Java missing or too old | Install Java 21, then `sudo systemctl restart jenkins` |
| Page doesn't open on a cloud machine | Port blocked | Allow 8080 from your IP in the security group |
| `couldn't find remote ref` or no revision to build | Wrong branch name | Use `*/main` or `*/master` to match the repository |
| `docker: not found` in a build | The agent has no Docker | Use an agent that has the tool |
| Build waits: "Waiting for next available executor" | All executors are busy or offline | Check **Manage Jenkins → Nodes** |

Logs: `docker logs jenkins`, or `sudo journalctl -u jenkins` on Ubuntu.

## 🧪 10. Practice

1. Add a `Package` stage after `Test` that creates `dist/app.tar.gz`, and archive that file too.
2. Make the `Test` stage fail. Does `Package` run?
3. Delete the container, start it again with the same `docker run` command, and check that your jobs are still there.

<details>
<summary>Solutions</summary>

```groovy
// 1. Add after the Test stage
stage('Package') {
    steps {
        sh 'tar -czf dist/app.tar.gz -C dist app.txt'
    }
}
// and in post:
archiveArtifacts artifacts: 'dist/*'
```

2. No. A failed stage stops the pipeline, so a broken version is never packaged.

```bash
# 3. The jobs are in the volume, not in the container
docker rm -f jenkins
# run the docker run command from section 2 again
```

</details>

## 🧹 11. Clean Up

> ⚠️ The second command permanently deletes all jobs, settings and build history.

```bash
docker rm -f jenkins
docker volume rm jenkins_home
```

## 🎯 12. Interview Questions

**Q1. How does Jenkins decide that a step failed?**

By the exit code of the command. Anything other than 0 fails the step, then the stage and the build. A test script that always exits with 0 hides failures.

**Q2. Why keep the `Jenkinsfile` in the repository?**

It is versioned and reviewed with the code it builds, each branch can have its own version, and it survives the loss of the Jenkins server.

**Q3. A build passes on one agent and fails on another. What do you check?**

What differs between the machines: tool versions, environment variables, permissions, disk space and leftover files in the workspace. Running builds in containers removes most of these differences.

## 📚 13. Official References

- [Installing Jenkins on Linux](https://www.jenkins.io/doc/book/installing/linux/) and [with Docker](https://www.jenkins.io/doc/book/installing/docker/)
- [Java support policy](https://www.jenkins.io/doc/book/platform-information/support-policy-java/)
- [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)

➡️ **Next:** [Declarative pipelines and the Jenkinsfile](03-Declarative-Pipelines-and-Jenkinsfile.md)
