# ⚙️ Git Setup and Configuration

## 1. ⚙️ Setting Up Git

### 📥 Installation

```bash
# 🪟 Windows: Download from https://git-scm.com

# 🍎 macOS (via Homebrew):
brew install git

# 🐧 Linux (Debian/Ubuntu):
sudo apt-get install git

# ✅ Verify installation:
git --version
```

### 🛠️ Configuration

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
git config --global core.editor "vi"           # Set default editor
git config --global init.defaultBranch main    # Set default branch name

# 📋 View all configurations:
git config --list
```

---

## 📌 2. Setting Up Git

Before you can work with Git effectively, you need a working Git environment on your machine and a basic identity configuration. These setup steps ensure that each commit is attributed correctly and that Git behaves consistently across systems.

### 🔹 Installation

```bash
# Windows
# Download Git from https://git-scm.com

# macOS (Homebrew)
brew install git

# Ubuntu/Debian
sudo apt install git
```

### 🔹 Verify installation

```bash
git --version
```

### 🔹 Initial configuration

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
git config --global core.editor "vi"
git config --global init.defaultBranch main
git config --list
```

## 3. ⚙️ Git Config Levels

Git configuration works in three levels, each overriding the one above it:

| Level | 🎯 Scope | 📄 File Location |
|-------|---------|----------------|
| `--system` | All users on the machine | `/etc/gitconfig` |
| `--global` | Current user (all repos) | `~/.gitconfig` |
| `--local` | Current repository only | `.git/config` |

### 3.1 Set Config at Each Level

```bash
git config --system core.editor "vim"       # System-wide
git config --global user.name "Your Name"   # Your user
git config --local user.email "work@co.com" # This repo only
```

### 3.2 View Config with Origins

```bash
git config --list --show-origin
# Shows each setting AND which file it comes from
```

### 3.3 Edit Config File Directly

```bash
git config --global --edit    # Opens ~/.gitconfig in your editor
git config --local --edit     # Opens .git/config in your editor
```

---
