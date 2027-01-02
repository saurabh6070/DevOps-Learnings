# 🔀 Rebase and Cherry-Pick

## 1. 🔀 Git Rebase

Rebasing re-applies commits from the current branch on top of another branch. It produces a **cleaner, linear history** compared to merging, but rewrites commit hashes.

### 1.1 Regular Rebase

```bash
git rebase master
```

### 1.2 Interactive Rebase

Opens an editor to squash, reorder, edit, or drop commits:

```bash
git rebase -i HEAD~3
```

**Interactive rebase options:**

| Command | Action |
|---------|--------|
| `pick` | ✅ Keep the commit as-is |
| `reword` | ✏️ Keep commit, edit message |
| `edit` | 🛑 Pause to amend commit |
| `squash` | 🔗 Combine with previous commit |
| `fixup` | 🔗 Like squash, discard message |
| `drop` | 🗑️ Remove the commit entirely |

> ⚠️ **Warning:** Avoid rebasing commits already pushed to a shared remote. Use `git merge` instead in those cases.

---

## ⚙️ Rebase, Stash, Tags, Diff, Log, and Advanced Commands

This note preserves the original content on rebase, stash, tags, diff, log, and related advanced Git operations.

### 🔹 Key takeaways

- Use rebase when you want a cleaner commit history.
- Use stash to pause work safely and return later.
- Use diff and log to inspect and understand repository history.

## 📌 2. Git Rebase

Rebase is used when you want to keep the project history visually linear and clean. It moves the work from one branch onto another so that commits appear to have been created in a more sequential order.

```bash
git rebase master
git rebase -i HEAD~3
```

### 🔹 Interactive rebase options

| Command | Action |
|---|---|
| `pick` | Keep commit as-is |
| `reword` | Edit commit message |
| `edit` | Pause to amend |
| `squash` | Combine with previous |
| `fixup` | Combine and discard message |
| `drop` | Remove commit |

## 3. 🍒 Git Cherry-Pick

Cherry-pick applies a **specific commit from one branch to another** without merging the entire branch.

### 3.1 Cherry-Pick a Single Commit

```bash
git cherry-pick <commit-hash>
```

### 3.2 Cherry-Pick Multiple Commits

```bash
git cherry-pick <commit1> <commit2>         # Specific commits
git cherry-pick <commit1>..<commit2>         # A range of commits
```

### 3.3 Cherry-Pick Without Auto-Commit

```bash
git cherry-pick <commit-hash> --no-commit   # Stage changes without committing
```

### 💡 Use Case

```bash
# Bug was fixed on 'develop', but you need it on 'main' NOW:
git log develop --oneline     # Find the fix commit hash
git checkout main
git cherry-pick a1b2c3d       # Apply just that fix
```

> ⚠️ Cherry-picking creates a **new commit** with a different hash. Useful for targeted fixes, but can cause confusion if overused.

---

## 📌 4. Git Cherry-Pick

Sometimes a single fix from one branch is needed in another branch without bringing the whole branch history. Cherry-pick allows that targeted transfer of one commit at a time.

```bash
git cherry-pick <commit-hash>
git cherry-pick <commit1> <commit2>
git cherry-pick <commit-hash> --no-commit
```
