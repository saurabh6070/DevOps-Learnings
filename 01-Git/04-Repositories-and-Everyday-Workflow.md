# 📝 Repositories and Everyday Workflow

## 1. 📁 Repository Commands

### 1.1 Initialize a New Repository

```bash
git init
```

### 1.2 Clone an Existing Repository

```bash
git clone <repository-url>
git clone <repository-url> <folder-name>   # Clone into a specific folder
```

### 1.3 🍴 Forking

Forking creates a personal copy of someone else's repository on a hosting platform (e.g., GitHub). After forking on the platform, clone your fork locally:

```bash
git clone <your-fork-url>
```

---

## 2. 📝 Working with Files

### 🔄 Git File Lifecycle

```
Untracked  ──git add──►  Staged  ──git commit──►  Committed
                                                       │
              ◄──git restore──  Modified  ◄──── edit ──┘
```

### 2.1 Check Repository Status

```bash
git status
git status -s    # Short/compact format
```

### 2.2 ➕ Add Files to Staging Area

```bash
git add <file-name>     # Stage a specific file
git add .               # Stage all changes
git add *.js            # Stage all JS files
git add src/            # Stage an entire directory
```

### 2.3 💾 Commit Changes

```bash
git commit -m "Your commit message"
git commit -am "Message"        # Stage tracked files and commit in one step
git commit --amend -m "New msg" # Edit the last commit message
```

### 2.4 🗑️ Remove Files

```bash
git rm <file-name>              # Remove file from repo and disk
git rm --cached <file-name>     # Untrack file but keep it on disk
```

---

## 📌 3. Repository Commands

Once Git is installed, the next step is to create or obtain a repository. These commands form the foundation of working with Git because they define where your project history will live and how it will be shared.

### 🔹 Initialize a repository

```bash
git init
```

### 🔹 Clone a repository

```bash
git clone <repository-url>
git clone <repository-url> <folder-name>
```

### 🔹 Forking

Forking creates a personal copy of another user’s repo on a hosting platform.

```bash
git clone <your-fork-url>
```

## 📌 4. Working with Files

After a repository exists, the main activity becomes tracking and recording changes to files. Understanding the file lifecycle helps students reason about what happens when they create, edit, stage, and commit files.

### 🔹 Git file lifecycle

```text
Untracked -> Staged -> Committed
Modified <- edit <-
```

### 🔹 Status and staging

```bash
git status
git status -s
git add <file-name>
git add .
git add *.js
git add src/
```

### 🔹 Commit changes

```bash
git commit -m "Your commit message"
git commit -am "Message"
git commit --amend -m "New msg"
```

### 🔹 Remove files

```bash
git rm <file-name>
git rm --cached <file-name>
```

## 🔄 Git Repository Workflow and Everyday Commands

This file preserves the original content about the day-to-day repository workflow and common Git commands used by students and engineers.

### 🔹 Key takeaways

- Learn how to inspect the state of a repository before changing anything.
- Practice staging and committing in a structured way.
- Use tags and stash to manage workflow interruptions safely.

## 📌 5. Checking Repository Status

In daily Git work, the first thing a developer usually wants to know is what changed. Status checks provide a quick overview of modified, staged, or untracked files before any further action is taken.

```bash
git status
git status -s
```

## 📌 6. Adding Files to the Staging Area

The staging area acts as a review step between editing files and creating a commit. It allows developers to choose exactly which changes should be part of the next snapshot.

```bash
git add <file-name>
git add .
git add *.js
git add src/
```

## 📌 7. Committing Changes

A commit is the actual record of a logical change in the project history. Good commits help teams understand what changed, why it changed, and when it changed.

```bash
git commit -m "Your commit message"
git commit -am "Message"
git commit --amend -m "New msg"
```

## 📌 8. Removing Files from Git

Sometimes a file should no longer be part of the project history. Removing it properly from Git ensures the repository reflects the current architecture and intent of the project.

```bash
git rm <file-name>
git rm --cached <file-name>
```

## 📌 9. Viewing Changes

Before reviewing a change with a teammate or preparing a pull request, it is important to inspect what has been modified. Diff commands make it easier to understand the exact impact of the change.

```bash
git diff
git diff --staged
git diff HEAD
git diff --stat
git diff --name-only
git diff --word-diff
```
