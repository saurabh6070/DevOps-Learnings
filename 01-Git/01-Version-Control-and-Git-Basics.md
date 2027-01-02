# 📘 Git & Version Control — Complete Reference Guide

> 🚀 A comprehensive guide covering Git fundamentals, advanced commands, workflows, and internals — ready for real-world team development.

---

## 1. 🗂️ Version Control System (VCS)

A **Version Control System (VCS)** is a tool that helps manage changes to source code over time, allowing multiple developers to collaborate efficiently. It tracks revisions, enabling you to revert to previous versions and maintain a complete history of changes.

### Types of Version Control Systems

| Type | Description |
|------|-------------|
| 🏢 **Centralised VCS (CVCS)** | A single central repository that all developers connect to (e.g., SVN, CVS) |
| 🌐 **Distributed VCS (DVCS)** | Every developer has a full local copy of the repository (e.g., Git, Mercurial) |

### CVCS vs DVCS — Comparison

| Feature | CVCS | DVCS |
|---------|------|------|
| **Architecture** | Centralized | Distributed |
| **Repository Location** | Single central repository | Multiple repositories (local and remote) |
| **Access** | Requires network access to central server | Can work offline with local repository |
| **Commit History** | Stored on central server | Stored locally, can be pushed to remote |
| **Collaboration** | Changes shared via central server | Changes shared directly between developers |
| **Backup** | ❌ Single point of failure | ✅ Multiple copies of the repository |
| **Performance** | 🐢 Slower (network dependency) | ⚡ Faster (local operations) |
| **Branching & Merging** | Complex, less flexible | Easier and more flexible |
| **Conflict Resolution** | Handled on central server | Handled locally before pushing |
| **Security** | Centralized control | Decentralized control |
| **Scalability** | Limited by central server | Highly scalable |
| **Examples** | SVN, CVS | Git, Mercurial |

---

## 2. 🔧 What is Git?

**Git** is a free, open-source distributed version control system created by **Linus Torvalds** in 2005. It allows multiple developers to work on a project simultaneously, keeps track of changes made to files and directories, and enables reverting to previous versions if needed. Git is fast, efficient, and supports non-linear development through powerful branching and merging.

---

## 3. 📖 Basic Terminologies

| Term | 💡 Description |
|------|----------------|
| 🗃️ **Repository (Repo)** | A directory where Git stores all files and their history |
| 📸 **Commit** | A snapshot of your changes; each commit has a unique ID and message |
| 🌿 **Branch** | A separate line of development; default branch is `main` or `master` |
| 🔀 **Merge** | Combining changes from different branches into one |
| 🌐 **Remote** | A version of your repository hosted on a network (e.g., GitHub, GitLab) |
| 🎭 **Staging Area (Index)** | A preparation zone where changes are gathered before committing |
| 👉 **HEAD** | A pointer to the current commit in your working branch |
| 📋 **Clone** | A local copy of a remote repository |
| 🍴 **Fork** | A personal copy of someone else's repository on a hosting service |
| 🏷️ **Tag** | A named reference to a specific commit, usually used for releases |
| 🔃 **Rebase** | Re-applying commits on top of another branch for a cleaner history |
| 🎣 **Hook** | A script that runs automatically at certain Git events |

---

## 🌱 Git Fundamentals and Setup

This note preserves the full content of the original Git introduction guide and presents it as a structured learning document for beginners and DevOps students.

### 🔹 Key takeaways

- Understand why version control matters in software development.
- Learn the core Git concepts and terminology.
- Set up Git correctly so your commits are traceable and consistent.

## 📌 4. Version Control System (VCS)

A Version Control System is a tool that helps manage changes to files over time. It allows teams to collaborate, track history, and recover previous versions.

### 🔹 Types of VCS

| Type | Description |
|---|---|
| Centralized VCS | A single central repository is used by all users |
| Distributed VCS | Every developer has a full local copy of the repository |

### 🔹 CVCS vs DVCS

| Feature | CVCS | DVCS |
|---|---|---|
| Architecture | Centralized | Distributed |
| Repository location | Single central repo | Multiple local and remote repos |
| Offline work | Limited | Full support |
| Backup | Single point of failure | Multiple copies |
| Performance | Depends on network | Faster for local tasks |
| Example | SVN, CVS | Git, Mercurial |

## 📌 5. What is Git?

Git is a free and open-source distributed version control system created by Linus Torvalds in 2005. It supports branching, merging, collaboration, and fast local operations.

## 📌 6. Basic Terminologies

| Term | Meaning |
|---|---|
| Repository (Repo) | A directory where Git stores files and history |
| Commit | A snapshot of your changes |
| Branch | A separate line of development |
| Merge | Combine changes from different branches |
| Remote | A version of the repository hosted on a network |
| Staging Area | A place to prepare changes before committing |
| HEAD | Pointer to the current commit |
| Clone | Local copy of a remote repo |
| Fork | Personal copy of someone else’s repository |
| Tag | Named reference to a specific commit |
| Rebase | Reapply commits on top of another branch |
| Hook | Script that runs during Git events |
