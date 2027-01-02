# 🔍 Diff, Log and Bisect

## 1. 🔍 Git Diff

`git diff` compares changes between commits, branches, files, or the working directory and staging area.

### 1.1 Basic Diff

```bash
git diff                        # Unstaged changes vs last commit
git diff --staged               # Staged changes vs last commit
git diff HEAD                   # All changes (staged + unstaged) vs last commit
```

### 1.2 Compare Branches

```bash
git diff branch1 branch2              # All differences between two branches
git diff main..feature/login          # Changes in feature not in main
git diff main...feature/login         # Changes since branches diverged
```

### 1.3 Compare Commits

```bash
git diff <commit1> <commit2>          # Between two specific commits
git diff HEAD~1 HEAD                  # Last commit vs previous
```

### 1.4 Diff a Specific File

```bash
git diff <file-name>                  # Changes in one file
git diff branch1 branch2 -- <file>    # File diff across branches
```

### 1.5 Useful Output Options

```bash
git diff --stat                  # Summary (files + lines changed)
git diff --name-only             # Only show changed filenames
git diff --word-diff             # Show word-level differences
```

> 💡 **Tip:** Use `git diff --stat` before opening a PR to quickly review what you've changed.

---

## 📌 2. Git Diff

Diff commands are used to inspect the exact changes between versions, branches, or commits. They are essential for code review, debugging, and understanding the impact of a change.

```bash
git diff
git diff --staged
git diff HEAD
git diff branch1 branch2
git diff main..feature/login
git diff main...feature/login
git diff --stat
git diff --name-only
git diff --word-diff
```

## 3. 📜 Git Log — Advanced

### 3.1 Basic Log Options

```bash
git log                          # Full detailed log
git log --oneline                # One line per commit
git log --oneline --graph        # With ASCII branch graph
git log --oneline --graph --all  # All branches visualized
git log --decorate               # Show branch/tag names
```

### 3.2 Filter Log Output

```bash
git log --author="John"          # Commits by a specific author
git log --since="2024-01-01"     # Commits after a date
git log --until="2024-12-31"     # Commits before a date
git log --grep="fix"             # Commits with "fix" in the message
git log -n 5                     # Last 5 commits only
```

### 3.3 Log for a Specific File

```bash
git log -- <file-name>           # Commits that changed a file
git log -p -- <file-name>        # With full diff for each commit
```

### 3.4 ⭐ Power Command

```bash
git log --oneline --graph --all --decorate
```

> This single command gives you the **full picture** of your entire repository's branch history in a compact visual format.

---

## 📌 4. Git Log

The log provides a historical view of the project. It helps developers understand who changed what, when, and in what order, which is especially valuable in debugging and auditing.

```bash
git log
git log --oneline
git log --oneline --graph
git log --oneline --graph --all
git log --decorate
git log --author="John"
git log --since="2024-01-01"
git log --until="2024-12-31"
git log --grep="fix"
```

## 5. 🐛 Git Bisect

Git Bisect uses **binary search** to find the exact commit that introduced a bug. Instead of manually checking each commit, Git narrows it down in O(log n) steps.

### 5.1 Start Bisect

```bash
git bisect start
git bisect bad              # Mark current commit as broken
git bisect good <commit>    # Mark a known-good commit
```

Git will now checkout a commit halfway between good and bad for you to test.

### 5.2 During Bisect — Mark Each Commit

```bash
git bisect good    # If this commit is fine
git bisect bad     # If this commit has the bug
```

Git continues narrowing down until it identifies the **first bad commit**.

### 5.3 End Bisect

```bash
git bisect reset   # Return to original HEAD
```

### 💡 Example Workflow

```bash
git bisect start
git bisect bad                    # Current version is broken
git bisect good v1.0              # v1.0 was working fine

# Git checks out a commit halfway — you test it
# Repeat: git bisect good / git bisect bad
# Git prints: "a1b2c3d is the first bad commit"

git bisect reset                  # Done! Back to original state
```

---
