# ♻️ Undoing Changes: Restore, Reset and Revert

## 1. ♻️ Git Restore

The `git restore` command discards changes in the working directory or removes files from the staging area.

### 1.1 Discard Changes in Working Directory

```bash
git restore <file-name>
```

### 1.2 Restore a File from a Specific Commit

```bash
git restore --source <commit-hash> <file-name>
```

### 1.3 Restore All Files in Working Directory

```bash
git restore .
```

### 1.4 Unstage a File

```bash
git add myapp.py               # Accidentally staged
git restore --staged myapp.py  # Remove from staging, keep changes
```

### 1.5 Full Example

```bash
echo "Adding second line" >> myapp.py
git status                      # Shows myapp.py as modified

git restore myapp.py            # Discard changes
git status                      # Clean again

echo "Adding second line" >> myapp.py
git add myapp.py
git restore --staged myapp.py   # Unstage without losing changes
git status
```

---

## 2. ↩️ Git Reset

The `git reset` command moves the `HEAD` pointer and optionally modifies the staging area and working directory.

### Reset Types Comparison

| Type | HEAD | Staging Area | Working Directory |
|------|:----:|:------------:|:-----------------:|
| `--soft` | ✅ Moves | Unchanged | Unchanged |
| `--mixed` *(default)* | ✅ Moves | 🔄 Reset | Unchanged |
| `--hard` | ✅ Moves | 🔄 Reset | 🔄 Reset (⚠️ lost) |

### 2.1 🟢 Soft Reset

Moves HEAD but keeps changes in the staging area.

```bash
git reset --soft HEAD~1
```

### 2.2 🟡 Mixed Reset (Default)

Moves HEAD and resets the staging area, but keeps changes in the working directory.

```bash
git reset --mixed HEAD~1
```

### 2.3 🔴 Hard Reset

Moves HEAD and resets everything. **All uncommitted changes are permanently lost.**

```bash
git reset --hard HEAD~1
git reset --hard <commit-hash>   # Reset to a specific commit
```

> ⚠️ **Warning:** `git reset --hard` is destructive and cannot be undone. If you've already pushed commits to a remote, use `git revert` instead.

---

## 3. ⏪ Git Revert

`git revert` creates a **new commit** that undoes the changes from a previous commit. The original commit remains in history — making it safe for shared/public branches.

### 3.1 Revert a Single Commit

```bash
git revert <commit-hash>
```

### 3.2 Revert a Range of Commits

```bash
git revert <commit1>..<commit2>
```

### 📊 git reset vs git revert

| | `git reset` | `git revert` |
|---|---|---|
| **History** | ❌ Rewrites history | ✅ Preserves history |
| **Safety on shared branch** | ⚠️ Risky | ✅ Safe |
| **Creates new commit?** | No | Yes |
| **Best for** | Local/private cleanup | Undoing on shared branches |

---

## 📘 ↩️ Undo, Restore, Reset, and Revert

This note preserves the original content on how to undo and recover from changes safely.

### 🔹 Key takeaways

- Know when to use restore, reset, or revert.
- Understand the difference between rewriting history and preserving it.
- Learn how to recover from mistakes without losing control of the project.

## 📌 4. Git Restore

Sometimes a file needs to return to a previous state because the latest edits are no longer wanted. Git restore provides a safe way to discard local changes or undo a staged change without affecting the full repository history.

```bash
git restore <file-name>
git restore --source <commit-hash> <file-name>
git restore .
git add myapp.py
git restore --staged myapp.py
```

## 📌 5. Git Reset

Reset is used when you want to move the current branch pointer to a different commit. It is powerful because it can change what is recorded in history, what is staged, and what remains in the working directory.

Reset moves the HEAD pointer and can modify the staging area and working directory.

| Type | Effect |
|---|---|
| `--soft` | Moves HEAD, keeps changes staged |
| `--mixed` | Moves HEAD, resets staging, keeps changes in working dir |
| `--hard` | Moves HEAD and deletes uncommitted changes |

```bash
git reset --soft HEAD~1
git reset --mixed HEAD~1
git reset --hard HEAD~1
git reset --hard <commit-hash>
```

## 📌 6. Git Revert

Revert is the safer alternative when the change has already been shared with others. Instead of rewriting history, it creates a new commit that undoes the effect of an earlier commit.

Revert creates a new commit that undoes an earlier change and is safe for shared branches.

```bash
git revert <commit-hash>
git revert <commit1>..<commit2>
```

## 📌 7. Reset vs Revert

| Command | History | Safe for shared branches |
|---|---|---|
| `git reset` | Rewrites history | No |
| `git revert` | Preserves history | Yes |
