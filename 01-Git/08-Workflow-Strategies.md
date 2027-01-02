# 🚦 Git Workflow Strategies

## 1. 🚦 Git Workflow Strategies

Choosing the right workflow is critical for team productivity. Here are the most common strategies.

---

### 1.1 🏢 Centralized Workflow

**Best for:** Small teams or beginners transitioning from SVN.

All developers commit directly to the `main` branch.

```
Developer A ──┐
Developer B ──┼──► main branch ──► Remote (origin/main)
Developer C ──┘
```

```bash
git clone <repo-url>
# make changes
git pull origin main      # Sync before pushing
git push origin main
```

> ⚠️ Risk of frequent conflicts. No code review process. Not recommended for large teams.

---

### 1.2 🌿 Feature Branch Workflow

**Best for:** Most teams. Enables parallel development and code review via Pull Requests.

Each feature or fix is developed on its own branch and merged via a Pull Request.

```
main ──────────────────────────────────────────► main
         │                              ↑
         └──► feature/login ───────────┘  (PR + Merge)
```

```bash
# 1. Create a feature branch
git checkout -b feature/login

# 2. Work on the feature, commit regularly
git add .
git commit -m "Add login form"

# 3. Push to remote
git push origin feature/login

# 4. Open a Pull Request on GitHub/GitLab for code review

# 5. After approval, merge into main and delete branch
git checkout main
git merge feature/login
git branch -d feature/login
```

---

### 1.3 🌊 Git Flow (Advanced)

**Best for:** Structured production environments with scheduled releases.

Git Flow defines a strict branching model with dedicated roles for each branch.

#### Branch Structure

| Branch | Purpose |
|--------|---------|
| 🔵 `main` | Production-ready code only. Tagged with version numbers. |
| 🟢 `develop` | Integration branch where features are merged. |
| 🌱 `feature/*` | New features, branched from `develop`. |
| 🟡 `release/*` | Preparation for a new release. Branched from `develop`. |
| 🔴 `hotfix/*` | Emergency fixes to `main`. Merged into both `main` and `develop`. |

#### Git Flow Diagram

```
main      ──────────────────────────────────── v1.0 ─────────────────► v1.1
               ↑                                  ↑                     ↑
develop   ─────┴──────────────────────────────────┴─────────────────────┴──►
               │              ↑         ↑
feature/*  ────┘──────────────┘         │
                                        │
release/*                    ───────────┘
```

```bash
# Start a new feature
git checkout develop
git checkout -b feature/payment

# Finish feature — merge back into develop
git checkout develop
git merge feature/payment
git branch -d feature/payment

# Start a release
git checkout -b release/1.0 develop

# Finish release — merge into main and develop
git checkout main
git merge release/1.0
git tag -a v1.0 -m "Version 1.0"
git checkout develop
git merge release/1.0

# Emergency hotfix
git checkout -b hotfix/1.0.1 main
# fix bug, then:
git checkout main
git merge hotfix/1.0.1
git checkout develop
git merge hotfix/1.0.1
```

---

### 1.4 🍴 Forking Workflow

**Best for:** Open-source projects. Every contributor has their own server-side fork.

```
Upstream Repo ──────────────────────────────────────────────────────►
      │                                        ↑ Pull Request
      │ fork                                   │
      ▼                                        │
 Your Fork (origin) ◄── git push ── Local Repo ─────────────────────►
```

---

## 📌 2. Workflow Strategies

Different project sizes and team structures require different Git workflow models. Choosing the right workflow helps reduce merge conflicts, improve collaboration, and make releases more predictable.

### 🔹 Centralized Workflow

Best for small teams.

### 🔹 Feature Branch Workflow

Best for most teams.

### 🔹 Git Flow

Structured branching model for release management.

### 🔹 Forking Workflow

Best for open-source projects.
