# 🪝 Aliases, Hooks and Submodules

## 1. 🔑 Git Aliases

Aliases let you create shortcuts for frequently used Git commands.

### 1.1 Create Aliases

```bash
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.cm commit
git config --global alias.st status
git config --global alias.lg "log --oneline --graph --all --decorate"
```

### 1.2 Use Aliases

```bash
git co main          # Instead of: git checkout main
git br               # Instead of: git branch
git cm -m "msg"      # Instead of: git commit -m "msg"
git st               # Instead of: git status
git lg               # Beautiful log in one command!
```

### 1.3 View & Remove Aliases

```bash
git config --global --list | grep alias     # View all aliases
git config --global --unset alias.co        # Remove an alias
```

> 💡 Aliases are stored in `~/.gitconfig` and can also be edited directly there.

---

## 2. 🪝 Git Hooks

Git Hooks are **scripts that run automatically** at certain points in the Git lifecycle. They are used for enforcing code quality, automating tasks, and CI/CD integration.

### 2.1 Hook Location

```bash
.git/hooks/          # Local hooks (not tracked by Git)
```

### 2.2 Common Hooks

| Hook | ⏱️ When It Runs | 🔧 Common Use |
|------|----------------|--------------|
| `pre-commit` | Before a commit is created | Run linters, formatters |
| `commit-msg` | After commit message is entered | Enforce message format |
| `post-commit` | After commit is created | Notifications, logging |
| `pre-push` | Before `git push` | Run test suite |
| `post-merge` | After a merge completes | Install dependencies |
| `pre-rebase` | Before rebasing | Safety checks |

### 2.3 Creating a Hook

```bash
# Create a pre-commit hook:
nano .git/hooks/pre-commit

# Make it executable:
chmod +x .git/hooks/pre-commit
```

### 2.4 Example: pre-commit Hook

```bash
#!/bin/sh
# Run tests before every commit
npm test
if [ $? -ne 0 ]; then
  echo "❌ Tests failed. Commit aborted."
  exit 1
fi
echo "✅ Tests passed."
```

> 💡 Use **Husky** (for Node.js projects) to manage and share hooks across a team via `package.json`.

---

## 3. 📎 Git Submodules

Submodules allow you to **include one Git repository inside another**. Useful when your project depends on an external library or shared component that lives in its own repo.

### 3.1 Add a Submodule

```bash
git submodule add <repo-url>
git submodule add <repo-url> <path>   # Add to a specific path
```

### 3.2 Initialize & Update Submodules

```bash
# After cloning a repo with submodules:
git submodule init
git submodule update

# Or in one command:
git submodule update --init --recursive
```

### 3.3 Clone a Repo with Submodules

```bash
git clone --recurse-submodules <repo-url>
```

### 3.4 Update Submodules to Latest

```bash
git submodule update --remote
```

> ⚠️ Submodules add complexity. Make sure your team understands how they work before using them.

---
