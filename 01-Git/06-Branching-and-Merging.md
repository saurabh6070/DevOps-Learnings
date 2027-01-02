# 🌿 Branching and Merging

## 1. 🌿 Branching and Merging

### 1.1 Create a New Branch

```bash
git branch <branch-name>
```

### 1.2 Switch to a Branch

```bash
git checkout <branch-name>
# OR (modern syntax):
git switch <branch-name>

# Create and switch in one step:
git checkout -b <branch-name>
git switch -c <branch-name>
```

### 1.3 List All Branches

```bash
git branch        # Local branches
git branch -a     # Local and remote branches
git branch -v     # With last commit info
```

### 1.4 ⚡ Fast-Forward Merge

If no new commits exist on the base branch since the feature branch was created, Git performs a **fast-forward merge** — the simplest merge with no conflicts.

```bash
git merge <branch-name>
```

> 📝 The output will mention `Fast-forward` when this type of merge occurs.

### 1.5 🗑️ Delete a Branch

```bash
git branch -d <branch-name>   # Safe delete (merged branches only)
git branch -D <branch-name>   # Force delete
```

### 1.6 ⚠️ 3-Way Merge / Merge Conflict

A **3-way merge** occurs when both the feature branch and the base branch have new commits since the branch was created. If the same lines were modified, a **conflict** occurs and must be resolved manually.

```bash
# Setup example:
mkdir my_Git_Project && cd my_Git_Project
git init
echo "initial content" > file.txt
git add file.txt
git commit -m "Initial commit on main"

# Create feature branch and make changes:
git checkout -b feature
echo "Feature branch changes" >> file.txt
git commit -am "Added changes to feature branch"

# Switch to master and make a conflicting change:
git checkout master
echo "Master branch content" >> file.txt
git commit -am "Changes on master"

# Merge — this triggers a conflict:
git merge feature

# Resolve conflicts in file.txt manually, then:
git add file.txt
git commit -m "Resolved merge conflict"
```

> ⚠️ After a conflict, `git status` shows files that need resolution. Open conflicting files, resolve the `<<<<<<<`, `=======`, `>>>>>>>` markers, then stage and commit.

---

## 🌿 Branching, Merging, and Pull Requests

This note preserves the original content on branching strategies, merging, and contributor workflows.

### 🔹 Key takeaways

- Understand how branches support parallel work.
- Learn how merges and conflicts are handled in real projects.
- Follow the pull request workflow used by modern teams.

## 📌 2. Branching Basics

Branching is one of Git’s most powerful features because it allows multiple streams of work to exist independently. This is essential for feature development, experimentation, and safe collaboration in team environments.

```bash
git branch <branch-name>
git checkout <branch-name>
git switch <branch-name>
git checkout -b <branch-name>
git switch -c <branch-name>
```

## 📌 3. Listing and Deleting Branches

```bash
git branch
git branch -a
git branch -v
git branch -d <branch-name>
git branch -D <branch-name>
```

## 📌 4. Fast-Forward Merge

When the base branch has not changed since the feature branch started, Git can merge by moving the branch pointer forward. This is the simplest and cleanest merge path.

```bash
git merge <branch-name>
```

## 📌 5. Three-Way Merge and Merge Conflicts

When both branches have changed, Git must compare the common ancestor with both versions before combining them. This is called a three-way merge, and it may require human intervention when the same lines were edited differently.

When both the current branch and the base branch have new commits, Git may need a three-way merge.

```bash
# Example flow
mkdir my_Git_Project && cd my_Git_Project
git init
echo "initial content" > file.txt
git add file.txt
git commit -m "Initial commit on main"

git checkout -b feature
echo "Feature branch changes" >> file.txt
git commit -am "Added changes to feature branch"

git checkout master
echo "Master branch content" >> file.txt
git commit -am "Changes on master"

git merge feature
```

If conflicts appear, resolve the conflicting markers, then:

```bash
git add file.txt
git commit -m "Resolved merge conflict"
```
