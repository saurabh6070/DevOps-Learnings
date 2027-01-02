# 🙈 Git Ignore and Clean

## 1. 🙈 Git Ignore

A `.gitignore` file tells Git which files and directories to **exclude from tracking**.

### 1.1 Create and Commit a .gitignore

```bash
touch .gitignore
git add .gitignore
git commit -m "Add .gitignore"
```

### 1.2 Common .gitignore Patterns

```gitignore
# 📄 Specific file
myfile.txt
secrets.json

# 🔠 All files with an extension
*.log
*.mov
*.class
*.pyc

# 📁 Directories
node_modules/
build/
dist/
__pycache__/

# 🔐 Environment and secrets
.env
.env.local
.env.production

# 💻 OS files
.DS_Store
Thumbs.db

# 🛠️ IDE files
.vscode/
.idea/
*.swp
```

### 1.3 Untrack a Previously Tracked File

```bash
git rm --cached <file-name>    # Untrack without deleting locally
git commit -m "Stop tracking <file>"
```

> 📝 Add files to `.gitignore` **before** committing them. If already tracked, use `git rm --cached`.

---

## 2. 🧹 Git Clean

`git clean` removes **untracked files** from your working directory.

### 2.1 Dry Run (Preview What Will Be Deleted)

```bash
git clean -n            # Show what would be removed (no actual deletion)
git clean -nd           # Include directories in preview
```

### 2.2 Delete Untracked Files

```bash
git clean -f            # Delete untracked files
git clean -fd           # Delete untracked files AND directories
git clean -fX           # Delete only ignored files
git clean -fx           # Delete all untracked + ignored files
```

> ⚠️ **Warning:** `git clean -f` permanently deletes files. Always run `git clean -n` first to preview.

---
