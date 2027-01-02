# 📄 Declarative Pipelines and the Jenkinsfile

[Lesson 02](02-Installation-and-First-Pipeline.md) used the basic blocks. Real pipelines also need choices, conditions, parallel work, approvals and time limits. This lesson adds them one at a time.

## 🧱 1. The Skeleton

```groovy
pipeline {
    agent any          // where
    options { }        // rules for the whole run
    parameters { }     // questions asked before the run
    environment { }    // variables
    triggers { }       // what starts it (lesson 04)
    stages { }         // the work
    post { }           // what happens afterwards
}
```

Only `agent` and `stages` are required. Leave out the blocks you don't use: an empty one is an error.

### 🔹 Declarative or scripted?

| | Declarative | Scripted |
|---|---|---|
| Starts with | `pipeline { }` | `node { }` |
| Style | Fixed structure, checked before it runs | Free Groovy code |
| Errors | Found before the first stage | Often found halfway through |
| Use it for | Almost everything | Old pipelines and unusual logic |

If you need a little Groovy inside a declarative pipeline, put it in a `script { }` block. If those blocks grow, move the code to a [shared library](08-Shared-Libraries.md).

## ⚙️ 2. Options Worth Having in Every Pipeline

```groovy
options {
    timeout(time: 10, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '10'))
    disableConcurrentBuilds()
    timestamps()
}
```

| Option | Problem it prevents |
|---|---|
| `timeout` | A stuck build holds an executor forever |
| `buildDiscarder` | Old builds fill the disk |
| `disableConcurrentBuilds` | Two runs deploy at the same time |
| `timestamps` | You can't see which command was slow |

## 🎚️ 3. Parameters

Parameters ask for values when someone starts the build:

```groovy
parameters {
    choice(name: 'TARGET', choices: ['staging', 'production'], description: 'Where to deploy')
    booleanParam(name: 'RUN_SLOW_TESTS', defaultValue: false, description: 'Also run slow tests')
}
```

- In Groovy, read them as `params.TARGET`.
- For the shell, copy them in the `environment` block: `DEPLOY_TARGET = "${params.TARGET}"`, then use `$DEPLOY_TARGET`. Jenkins also offers `$TARGET` directly, but it is **empty in the very first run**, before Jenkins knows the parameters.
- The first value of `choice` is the default.

> ⚠️ **Build Now** runs once without asking, because Jenkins learns the parameters only by running the file. After that the button becomes **Build with Parameters**.

> 🔐 Avoid free-text parameters in shell commands. If you need one, use single quotes around the `sh` text and double quotes around the variable: `sh 'deploy "$VERSION"'`. With `sh "deploy ${params.VERSION}"`, someone could enter `1.0; rm -rf .` and run their own command.

## 🔀 4. Conditions with `when`

```groovy
stage('Slow tests') {
    when { expression { params.RUN_SLOW_TESTS } }
    steps { sh 'echo Running slow tests' }
}
```

| Condition | True when |
|---|---|
| `branch 'main'` | Building that branch in a multibranch job (lesson 04) |
| `expression { ... }` | The Groovy expression is true |
| `changeset '**/*.js'` | A matching file changed |
| `buildingTag()` | Building a Git tag |
| `not { }`, `allOf { }`, `anyOf { }` | Combine other conditions |

A skipped stage is not a failure; the build continues.

## ⚡ 5. Parallel Stages

Checks that don't depend on each other can run at the same time. The whole block takes as long as its slowest part.

![Animated flow: Build finishes, then Unit tests and Lint run at the same time, and Deploy starts only after both pass](images/03-parallel-stages-flow.gif)

*Parallel stages*

1. Build creates the files that everything else needs.
2. Unit tests start.
3. Lint starts at the same time.
4. Both must pass. If one fails, Deploy does not start.
5. Deploy uses the tested result.

> 💡 Parallel stages on the same agent share one workspace. They must not write to the same files.

## ✋ 6. Ask a Person

`input` pauses the pipeline until someone approves. This is what makes a pipeline continuous *delivery* instead of *deployment*.

```groovy
stage('Approve') {
    when {
        beforeInput true
        expression { params.TARGET == 'production' }
    }
    input { message 'Deploy to production?' }
    steps { echo 'Approved' }
}
```

Without `beforeInput true`, Jenkins asks **first** and checks the condition afterwards, so people are asked about staging too.

> ⚠️ With `agent any` at the top, the waiting pipeline keeps its executor busy. In large setups, use `agent none` at the top and give each working stage its own agent. Always combine `input` with `timeout`.

## 🧹 7. After the Build: `post`

| Block | Runs |
|---|---|
| `always` | In every case |
| `success` | Only if everything passed |
| `failure` | Only if the build failed |
| `unstable` | If tests failed but the build completed |
| `changed` / `fixed` | If the result differs from the last build / is good again |
| `cleanup` | Last, after all the others |

Put `deleteDir()` in `cleanup`, so old files can't influence the next build.

## 🚀 8. Everything Together

Create a pipeline job with this script:

```groovy
pipeline {
    agent any

    options {
        timeout(time: 10, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
        disableConcurrentBuilds()
        timestamps()
    }

    parameters {
        choice(name: 'TARGET', choices: ['staging', 'production'], description: 'Where to deploy')
        booleanParam(name: 'RUN_SLOW_TESTS', defaultValue: false, description: 'Also run slow tests')
    }

    environment {
        APP_NAME      = 'shop'
        DEPLOY_TARGET = "${params.TARGET}"
    }

    stages {
        stage('Build') {
            steps {
                sh 'mkdir -p dist && echo "$APP_NAME $BUILD_NUMBER" > dist/app.txt'
            }
        }

        stage('Checks') {
            parallel {
                stage('Unit tests') {
                    steps { sh 'grep "$APP_NAME" dist/app.txt' }
                }
                stage('Lint') {
                    steps { sh 'test -s dist/app.txt' }
                }
            }
        }

        stage('Slow tests') {
            when { expression { params.RUN_SLOW_TESTS } }
            steps { sh 'sleep 3 && echo "Slow tests passed"' }
        }

        stage('Approve') {
            when {
                beforeInput true
                expression { params.TARGET == 'production' }
            }
            input { message 'Deploy to production?' }
            steps { echo 'Approved' }
        }

        stage('Deploy') {
            steps {
                retry(3) {
                    sh 'echo "Deploying $APP_NAME to $DEPLOY_TARGET"'
                }
            }
        }
    }

    post {
        success { archiveArtifacts artifacts: 'dist/app.txt' }
        failure { echo 'Open the first red stage.' }
        cleanup { deleteDir() }
    }
}
```

`retry(3)` repeats a step that may fail for a short time, such as a network call. Don't use it to hide tests that fail at random.

**Verify:** the first run shows *Slow tests* and *Approve* as skipped:

```text
Stage "Slow tests" skipped due to when conditional
Stage "Approve" skipped due to when conditional
Deploying shop to staging
Finished: SUCCESS
```

Now choose **Build with Parameters** and `production`. The build waits for your click.

## 🔎 9. Find Mistakes Before You Commit

- **Replay**, on a finished build, runs it again with changes you type in. Nothing is saved to Git, so copy a working change back.
- **Pipeline Syntax**, in the job's menu, builds steps for you from a form.
- The **declarative linter** checks a file without running it:

```bash
# JENKINS_URL, for example http://localhost:8080. Create the token under your user → Security.
curl -sS --user "<user>:<api-token>" -F "jenkinsfile=<Jenkinsfile" \
  "$JENKINS_URL/pipeline-model-converter/validate"
```

## 🚑 10. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `No such DSL method 'x'` | Typing error, or a missing plugin | Check the name in **Pipeline Syntax** |
| `Expected a step` | Groovy code such as `if` directly in `steps` | Wrap it in `script { }` |
| `Missing required section "agent"` | No `agent` | Add `agent any` |
| A variable is empty | `"..."` and `'...'` mixed up, or set in another `sh` | Each `sh` is a new shell; use `environment` |
| `No such property: TARGET` | Groovy needs the prefix | `params.TARGET` or `env.NAME` |

## 🧪 11. Practice

1. Add a parallel check named `Size` that fails if `dist/app.txt` is larger than 1 KB.
2. Make `Lint` fail. Does `Unit tests` still finish? Does `Deploy` run?
3. Why does `sh 'export COLOR=red'` followed by `sh 'echo $COLOR'` print an empty line?

<details>
<summary>Solutions</summary>

```groovy
// 1
stage('Size') {
    steps { sh 'test "$(wc -c < dist/app.txt)" -le 1024' }
}
```

2. `Unit tests` finishes and `Deploy` is skipped. Add `failFast true` inside the stage that contains `parallel` if you want the other checks to stop at once.
3. Each `sh` step starts a new shell, so the variable is lost. Put it in `environment`, or run both commands in one `sh`.

</details>

## 🎯 12. Interview Questions

**Q1. Declarative or scripted: which do you choose?**

Declarative by default: it is easier to read and is checked before it runs. Scripted, or a shared library, for logic that declarative can't express.

**Q2. How do you make a slow pipeline faster?**

Measure first with `timestamps`. Then run independent checks in parallel, cache dependencies, skip stages that aren't needed with `when`, and run quick checks first so that failures show early.

**Q3. Why is `sh "deploy ${params.VERSION}"` dangerous?**

Groovy puts the text into the command before the shell sees it, so a user can add commands of their own. Use single quotes and a quoted shell variable.

## 📚 13. Official References

- [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Pipeline best practices](https://www.jenkins.io/doc/book/pipeline/pipeline-best-practices/)
- [Pipeline development tools](https://www.jenkins.io/doc/book/pipeline/development/)

➡️ **Next:** [Triggers, webhooks and multibranch pipelines](04-Triggers%2C%20Webhooks%2C%20Multibranch.md)
