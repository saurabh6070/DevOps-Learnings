# 📦 Stash and Tags

## 1. 📦 Git Stash

Git Stash **temporarily saves uncommitted changes** so you can switch context (e.g., switch branches) without committing incomplete work.

### 1.1 Basic Stash Commands

```bash
git stash               # Stash current changes (tracked files only)
git stash -u            # Also stash untracked files
git stash -m "message"  # Stash with a descriptive name
```

### 1.2 View Stashes

```bash
git stash list
# Output: stash@{0}: On main: WIP - login form
#         stash@{1}: On feature: WIP - dashboard
```

### 1.3 Apply Stash

```bash
git stash apply           # Apply most recent stash (keeps it in list)
git stash apply stash@{2} # Apply a specific stash
git stash pop             # Apply most recent stash AND remove it from list
```

### 1.4 Remove Stash

```bash
git stash drop            # Remove the most recent stash
git stash drop stash@{1}  # Remove a specific stash
git stash clear           # Remove all stashes
```

### 💡 Use Case Example

```bash
# You're mid-feature and need to fix a bug on main urgently:
git stash                   # Save your work-in-progress
git checkout main
git checkout -b hotfix/bug  # Fix the bug
# ... fix and commit ...
git checkout feature/login
git stash pop               # Restore your work
```

---

## 📌 2. Git Stash

At times you need to set aside incomplete work to switch tasks without committing. Stash provides a temporary storage area so the current changes can be restored later.

```bash
git stash
git stash -u
git stash -m "message"
git stash list
git stash apply
git stash pop
git stash drop
git stash clear
```

## 📌 3. Temporary Save with Git Stash

During development, a team member may need to switch context quickly without losing unfinished work. Stash provides a temporary place to store those in-progress changes safely.

```bash
git stash
git stash -u
git stash -m "message"
git stash list
git stash apply
git stash pop
git stash drop
git stash clear
```

## 4. 🏷️ Git Tags

Tags mark **specific points in history** — typically used for version releases (v1.0, v2.0).

### Types of Tags

| Type | Description |
|------|-------------|
| 🪶 **Lightweight** | Just a name pointing to a commit. No extra metadata. |
| 📋 **Annotated** | Full object with tagger name, date, message. Recommended for releases. |

### 4.1 Create Tags

```bash
# Lightweight tag:
git tag v1.0

# Annotated tag (recommended):
git tag -a v1.0 -m "First stable release"

# Tag a specific (past) commit:
git tag -a v0.9 <commit-hash> -m "Beta release"
```

### 4.2 View Tags

```bash
git tag               # List all tags
git tag -l "v1.*"     # Filter tags by pattern
git show v1.0         # Show tag details and commit info
```

### 4.3 Push Tags to Remote

```bash
git push origin v1.0       # Push a specific tag
git push origin --tags     # Push all tags
```

### 4.4 Delete Tags

```bash
git tag -d v1.0                    # Delete local tag
git push origin --delete v1.0      # Delete remote tag
```

---

## 📌 5. Git Tags

Tags are used to mark meaningful points in history, especially releases. They make it easier to refer to a known-good version of the project later.

```bash
git tag v1.0
git tag -a v1.0 -m "First stable release"
git push origin v1.0
git push origin --tags
git tag -d v1.0
```

## 📌 6. Working with Tags

Tags are useful when a project reaches a milestone such as a release or a stable version. They create a human-readable marker for a specific point in history.

```bash
git tag v1.0
git tag -a v1.0 -m "First stable release"
git push origin v1.0
git push origin --tags
git tag -d v1.0
```
