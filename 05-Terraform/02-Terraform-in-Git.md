# 🐙 Terraform in Git and GitHub

> 🔗 "Section 01 — Git Security" is the [Git DevSecOps lesson](../01-Git/16-DevSecOps-Git.md).

## 🐙 1. Securing Terraform in Git

### 🔹 1.1 Pre-Commit Hook — GitLeaks

Use **GitLeaks** as a pre-commit hook to prevent accidental commits of Terraform credentials in GitHub repositories. This is identical to the Git security setup covered in Section 01 and applies equally to Terraform repositories.

```bash
# Install pre-commit framework
brew install pre-commit          # macOS
pip install pre-commit           # Linux

# Create .pre-commit-config.yaml at repo root
vi .pre-commit-config.yaml
```

```yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.24.2
    hooks:
      - id: gitleaks
```

```bash
# Activate the hooks
pre-commit install
```

Any attempt to commit Terraform files containing AWS keys, secret keys, or tokens will be **automatically blocked** before the commit is finalised.

---

### 🔹 1.2 GitHub Actions — GitLeaks Workflow

For team-wide enforcement, add GitLeaks as a mandatory CI/CD check in `.github/workflows/gitleaks.yaml`. This acts as the **last automated safety net** — catches anything that bypasses local hooks.

```yaml
name: gitleaks

on: [pull_request, push, workflow_dispatch]

jobs:
  scan:
    name: gitleaks
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
        with:
          fetch-depth: 0
      - uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

> 💡 See **Section 01 — Git Security** for full GitLeaks setup details and all available options.

---

## 📦 2. Advantages of Storing Terraform in GitHub

Keeping Terraform configuration files in a GitHub repository provides multiple benefits beyond basic version control:

| ✅ Benefit | 📖 Description |
|---|---|
| 👀 **Code Review** | Every infrastructure change goes through a PR — peers spot misconfigs before deployment |
| 🔒 **Security Scanning** | GitLeaks + Checkov run automatically on every PR via GitHub Actions |
| 💾 **Backup** | Git history is a complete, versioned backup of every infrastructure definition |
| 🕵️ **Auditing** | Full audit trail — who changed what, when, and why (via commit messages and PR descriptions) |
| 🔄 **State Auditing** | Any change to `.tfstate` (stored in remote backend) can be tracked and reviewed |
| 🤝 **Collaboration** | Multiple engineers can work on infrastructure simultaneously using branches and PRs |
| ↩️ **Rollback** | Any infrastructure change can be reverted by reverting the Git commit and re-running the pipeline |
| 📋 **Compliance** | Provides documented evidence of change management for compliance audits (SOC2, ISO 27001) |

> ⚠️ **Important:** Only Terraform **configuration files** (`.tf`) go in GitHub. Never commit `.tfstate` files — use a remote backend (S3 + DynamoDB on AWS, GCS on GCP, or Terraform Cloud).

---
