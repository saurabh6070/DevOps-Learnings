# 🌐 Remotes, Upstream and Pull Requests

## 1. 🌐 Working with Remotes

### 1.1 Add a Remote Repository

```bash
git remote add origin <repository-url>
```

### 1.2 View Remotes

```bash
git remote -v
```

### 1.3 📤 Push Changes to Remote

```bash
git push origin <branch-name>
git push -u origin <branch-name>   # Push and set upstream
```

### 1.4 📥 Pull Changes from Remote

```bash
git pull origin <branch-name>
```

### 1.5 Fetch Changes (Without Merging)

```bash
git fetch origin       # Fetch all remote changes
git fetch --all        # Fetch from all remotes
```

---

## 📌 2. Working with Remotes

A remote is the shared version of the repository that others can access. Working with remotes allows local changes to be pushed, fetched, and synchronized across machines and teams.

```bash
git remote add origin <repository-url>
git remote -v
git push origin <branch-name>
git push -u origin <branch-name>
git pull origin <branch-name>
git fetch origin
git fetch --all
```

## 3. 🔗 Git Upstream

**Upstream** refers to the remote repository your local branch tracks — typically the original repo from which you cloned.

### 3.1 Set Upstream for a Branch

```bash
git push --set-upstream origin <branch-name>
# Shorthand:
git push -u origin <branch-name>
```

### 3.2 Check Upstream Branch

```bash
git branch -vv
# Output: * main a1b2c3d [origin/main] Last commit message
```

### 3.3 Fetch Changes from Upstream

Downloads changes **without** merging them into your local branch.

```bash
git fetch upstream
```

### 3.4 Pull Changes from Upstream

Fetches and merges changes from the upstream branch.

```bash
git pull upstream <branch-name>
```

### 3.5 Push Changes to Your Fork

```bash
git push origin main
```

### 🔄 Fork Workflow Diagram

```
📦 Original Repo (upstream)
        │
        │  🍴 fork (GitHub UI)
        ▼
📦 Your Fork (origin)  ◄──── git push origin main ◄───┐
        │                                               │
        │  git clone                                    │
        ▼                                               │
💻 Local Repository ──── work + commit ────────────────┘
```

---

## 4. 🔁 Pull Request Workflow

A **Pull Request (PR)** is the standard way to contribute code to a shared repository. It enables code review, discussion, and controlled merging.

### 4.1 Complete PR Workflow

```
1. 🍴 Fork the Repository      → GitHub: click "Fork"
2. 📥 Clone Your Fork          → git clone <your-fork-url>
3. 🌿 Create a Branch          → git checkout -b feature/my-feature
4. ✏️  Make Changes & Commit    → git add . && git commit -m "feat: add feature"
5. 📤 Push to Your Fork        → git push origin feature/my-feature
6. 🔁 Open a Pull Request      → GitHub: "Compare & pull request"
7. 👀 Code Review              → Team reviews, comments, requests changes
8. ✅ Approval & Merge         → PR merged into main branch
9. 🧹 Clean Up                 → Delete the feature branch
```

### 4.2 Commands

```bash
# Step 2: Clone
git clone <your-fork-url>
cd <project-folder>

# Step 3: Branch
git checkout -b feature/my-feature

# Step 4: Commit
git add .
git commit -m "feat: add my feature"

# Step 5: Push
git push origin feature/my-feature

# Step 9: Clean up after merge
git checkout main
git pull upstream main                       # Sync with original repo
git branch -d feature/my-feature
git push origin --delete feature/my-feature
```

### 4.3 Keeping Your Fork in Sync

```bash
# Add the original repo as upstream (one-time setup):
git remote add upstream <original-repo-url>

# Sync your fork:
git fetch upstream
git checkout main
git merge upstream/main
git push origin main
```

### 4.4 ✅ PR Best Practices

| ✅ Do | ❌ Avoid |
|-------|---------|
| Keep PRs small and focused | Giant PRs with 50+ files changed |
| Write a clear PR description | Empty or vague descriptions |
| Reference related issues | Opening PRs to unrelated branches |
| Respond to review comments promptly | Ignoring reviewer feedback |
| Test your code before opening | Pushing broken or untested code |

---

## 📌 5. Pull Request Workflow

Pull requests are the standard way to propose changes in modern Git workflows. They provide a review process where teammates can inspect, discuss, and approve changes before merging them into the main branch.

```text
1. Fork the repository
2. Clone your fork
3. Create a branch
4. Commit changes
5. Push to your fork
6. Open a Pull Request
7. Review and merge
```
