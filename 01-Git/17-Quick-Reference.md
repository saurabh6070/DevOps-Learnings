# ⚡ Git Quick Reference

## 1. ⚡ Quick Reference Cheat Sheet

### 🛠️ Setup

| Command | Description |
|---------|-------------|
| `git init` | Initialize a new local repository |
| `git clone <url>` | Clone a remote repository |
| `git config --global user.name "Name"` | Set global username |
| `git config --global user.email "email"` | Set global email |
| `git config --list` | View all configuration |

### 📝 Everyday Commands

| Command | Description |
|---------|-------------|
| `git status` | Show working directory status |
| `git add <file>` | Stage a specific file |
| `git add .` | Stage all changes |
| `git commit -m "msg"` | Commit staged changes |
| `git commit --amend` | Edit the last commit |
| `git diff` | Show unstaged changes |
| `git diff --staged` | Show staged changes |

### 🌿 Branching

| Command | Description |
|---------|-------------|
| `git branch` | List local branches |
| `git branch <n>` | Create a new branch |
| `git checkout -b <n>` | Create and switch to a branch |
| `git switch <n>` | Switch to a branch (modern) |
| `git merge <n>` | Merge a branch into current |
| `git branch -d <n>` | Delete a branch (safe) |
| `git rebase <branch>` | Rebase current branch onto another |
| `git cherry-pick <hash>` | Apply a specific commit |

### 🌐 Remote

| Command | Description |
|---------|-------------|
| `git remote -v` | List remote connections |
| `git remote add origin <url>` | Add a remote |
| `git fetch origin` | Fetch changes (no merge) |
| `git pull origin <branch>` | Pull and merge remote changes |
| `git push origin <branch>` | Push local changes to remote |
| `git push -u origin <branch>` | Push and set upstream |

### ↩️ Undoing Changes

| Command | Description |
|---------|-------------|
| `git restore <file>` | Discard working directory changes |
| `git restore --staged <file>` | Unstage a file |
| `git reset --soft HEAD~1` | Undo commit, keep staged |
| `git reset --mixed HEAD~1` | Undo commit, keep in working dir |
| `git reset --hard HEAD~1` | ⚠️ Undo commit, discard all changes |
| `git revert <hash>` | New commit that safely undoes a previous one |

### 📦 Stash

| Command | Description |
|---------|-------------|
| `git stash` | Temporarily save uncommitted changes |
| `git stash -u` | Stash including untracked files |
| `git stash list` | View all stashes |
| `git stash pop` | Restore and remove most recent stash |
| `git stash apply` | Restore stash (keep in list) |
| `git stash drop` | Delete a stash |
| `git stash clear` | Delete all stashes |

### 🏷️ Tags

| Command | Description |
|---------|-------------|
| `git tag` | List all tags |
| `git tag v1.0` | Create a lightweight tag |
| `git tag -a v1.0 -m "msg"` | Create an annotated tag |
| `git push origin v1.0` | Push a tag to remote |
| `git push origin --tags` | Push all tags |
| `git tag -d v1.0` | Delete a local tag |

### 🔍 Inspection & Debugging

| Command | Description |
|---------|-------------|
| `git log --oneline --graph --all` | Visual branch history |
| `git log --author="name"` | Filter commits by author |
| `git diff branch1 branch2` | Compare two branches |
| `git bisect start` | Start binary search for a bug |
| `git blame <file>` | Show who changed each line |
| `git show <hash>` | Show a specific commit's details |
| `git clean -n` | Preview untracked file removal |
| `git clean -fd` | Remove untracked files and folders |

---

> 💡 **Pro Tip:** When in doubt, `git status` is your best friend — it tells you exactly where you are and what to do next.

> 🌟 **Golden Rule:** Commit early, commit often. Small, focused commits make your history readable and debugging much easier.

---

*📘 Made with ❤️ for developers learning Git — from zero to production-ready workflows.*
