# 📚 Shared Libraries

Ten services with ten copies of the same `Jenkinsfile` mean ten changes for every improvement. A **shared library** keeps the common part in one Git repository.

## 🧠 1. The Idea

![Architecture diagram: three service repositories each have a short Jenkinsfile that uses one shared library repository, which holds the vars and src directories](images/08-shared-library.png)

*Many short Jenkinsfiles, one library*

It is the same idea as a function: write it once, give it a name, call it with different values.

Use a library when at least two or three pipelines really share something. Before that, it only makes pipelines harder to follow.

## 📁 2. Structure

```text
jenkins-shared-library/
├── vars/                  Steps you can call by file name
│   ├── buildInfo.groovy
│   └── standardPipeline.groovy
├── src/                   Groovy classes, for more complex logic
│   └── org/example/Version.groovy
└── resources/             Other files, loaded with libraryResource
```

The directory names are fixed. Most libraries need only `vars/`.

## ✍️ 3. Write One

Create a Git repository and add a **small step**, `vars/buildInfo.groovy`:

```groovy
def call(Map config = [:]) {
    String app = config.app ?: 'unknown'
    echo "App: ${app}, build: ${env.BUILD_NUMBER}"
}
```

- The file name is the name of the step: `buildInfo`.
- Jenkins runs the method `call`.
- `config.app ?: 'unknown'` means "use this, or else the default".

A **class**, `src/org/example/Version.groovy`:

```groovy
package org.example

class Version implements Serializable {
    static String next(String current) {
        def parts = current.tokenize('.')
        return "${parts[0]}.${parts[1]}.${parts[2].toInteger() + 1}"
    }
}
```

`implements Serializable` is needed because Jenkins saves running pipelines to disk, so they can continue after a restart.

A **whole pipeline**, `vars/standardPipeline.groovy`:

```groovy
def call(Map config) {
    pipeline {
        agent any
        options {
            timeout(time: 15, unit: 'MINUTES')
            buildDiscarder(logRotator(numToKeepStr: '10'))
        }
        stages {
            stage('Info') {
                steps { buildInfo(app: config.app) }
            }
            stage('Test') {
                steps { sh config.testCommand }
            }
        }
    }
}
```

Commit, then mark a version:

```bash
git add .
git commit -m "Add first shared steps"
git tag v1.0.0
git push origin main v1.0.0
```

## 🔌 4. Connect It to Jenkins

**Manage Jenkins → System → Global Trusted Pipeline Libraries → Add**:

| Field | Value |
|---|---|
| Name | `shop-lib` |
| Default version | `v1.0.0` |
| Load implicitly | No; pipelines should say what they use |
| Retrieval method | Modern SCM → Git, with the repository URL |

> 🔐 **Trusted** means that the library runs *without* the safety checks for normal pipelines. Anyone who can push to it effectively controls Jenkins. Protect the repository with reviews. There is also an *untrusted* section, and libraries set on a **folder** are always untrusted. Prefer these if you don't need special rights.

## 🚀 5. Use It

Call single steps:

```groovy
@Library('shop-lib@v1.0.0') _
import org.example.Version

pipeline {
    agent any
    stages {
        stage('Info') {
            steps {
                buildInfo(app: 'shop')
                echo "Next version: ${Version.next('1.4.2')}"
            }
        }
    }
}
```

```text
App: shop, build: 1
Next version: 1.4.3
```

The `_` is required when no `import` follows directly, because an annotation must belong to something.

Or use the complete pipeline. This is now the whole `Jenkinsfile` of a service:

```groovy
@Library('shop-lib@v1.0.0') _

standardPipeline(app: 'shop', testCommand: 'echo "All tests passed"')
```

## 🏷️ 6. Versions

| You write | You get |
|---|---|
| `@Library('shop-lib') _` | The default version |
| `@Library('shop-lib@v1.0.0') _` | Exactly this tag |
| `@Library('shop-lib@main') _` | The newest commit, which can change at any time |

With `@main`, one wrong commit breaks every pipeline at once. Use tags for real work, and a branch such as `@my-fix` to test a change in one pipeline.

## 🚑 7. Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `No such DSL method 'buildInfo'` | Library not loaded, or a different file name | Check `@Library` and the spelling in `vars/` |
| `Library ... expected to contain at least one of src or vars` | The directories aren't at the top of the repository | Move them, or set *Library Path* |
| `No version specified for library` | No default and no `@version` | Add one |
| `NotSerializableException` | An object that can't be saved is kept in a variable | Implement `Serializable`, or use a method marked `@NonCPS` |
| `Scripts not permitted to use method` | An untrusted library calls a restricted method | Use a normal step instead |

## 🧪 8. Practice

1. Write `vars/notifyResult.groovy`, which prints `SUCCESS: shop #7` with the real result, name and number. Call it from `post { always { ... } }`.
2. All teams use `@main`. What can go wrong, and how do you change it safely?
3. Should every stage be in the library?

<details>
<summary>Solutions</summary>

```groovy
// 1. vars/notifyResult.groovy
def call(String app) {
    echo "${currentBuild.currentResult}: ${app} #${env.BUILD_NUMBER}"
}
// In the Jenkinsfile: post { always { notifyResult('shop') } }
```

2. A bad commit breaks all builds at the same moment. Tag the current state, let the teams change to the tag one by one, and then release new tags for changes.
3. No. Keep what is special to a service in its own `Jenkinsfile`. If a library needs many options for special cases, it does too much.

</details>

## 🎯 9. Interview Questions

**Q1. What is the difference between `vars` and `src`?**

`vars` holds steps that you call by file name. `src` holds normal Groovy classes that you import. Start with `vars`.

**Q2. How do you change a library used by 50 pipelines?**

On a branch, tested by one pipeline with `@branch`. Then a new tag with release notes, and the pipelines move to it step by step.

**Q3. Why is a trusted library a security topic?**

It runs outside the sandbox, so write access to its repository is close to administrator rights in Jenkins.

## 📚 10. Official References

- [Extending with shared libraries](https://www.jenkins.io/doc/book/pipeline/shared-libraries/)
- [Pipeline best practices](https://www.jenkins.io/doc/book/pipeline/pipeline-best-practices/)

➡️ **Next:** [Configuration as code, backup, upgrades and troubleshooting](09-Configuration-as-Code%2C%20Backup%2C%20Upgrades.md)
