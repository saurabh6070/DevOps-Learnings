# 🏗️ DevSecOps — IaC Security with Terraform

---

> 🔗 "Section 6" (HashiCorp Vault) is now [lesson 04](04-Vault-Dynamic-Secrets.md).

## 🔐 1. What is IaC Security?

Infrastructure as Code (IaC) means your cloud infrastructure — VPCs, EC2 instances, S3 buckets, IAM roles, databases — is defined and managed through **code files** (e.g., Terraform `.tf` files). This brings all the benefits of software development to infrastructure: version control, peer review, automated testing, and repeatability.

However, it also brings **software security risks directly into your infrastructure layer**.

---

### 🔹 1.1 Why IaC Security Matters

| ⚠️ Risk | 💥 Impact |
|---|---|
| Hardcoded AWS credentials in `.tf` files | Full cloud account compromise |
| Public S3 buckets misconfigured in Terraform | Sensitive data exposed to the internet |
| `.tfstate` file committed to public repo | All infrastructure secrets leaked in plaintext |
| No peer review on Terraform PRs | Silent misconfigurations reach production |
| Long-lived CI/CD credentials in GitHub Secrets | Persistent attack vector if secrets are leaked |

> 💡 **Key mindset:** A misconfiguration in a Terraform file is not just a bug — it is a **security vulnerability** that can expose cloud accounts, databases, storage, and customer data at infrastructure scale.

---

### 🔹 1.2 IaC Security Threat Surface

```
┌─────────────────────────────────────────────────────────────────────┐
│                    IaC Security Threat Surface                      │
├──────────────────────┬──────────────────────────────────────────────┤
│  🗂️  Source Code      │  Hardcoded credentials, insecure configs     │
│  📦  Dependencies     │  Outdated provider versions with CVEs        │
│  🪣  S3 / Storage     │  Public buckets, missing encryption          │
│  🔑  Secrets          │  .tfstate, .tfvars, .env exposed in Git      │
│  🤖  CI/CD Pipeline   │  Long-lived credentials in GitHub Secrets    │
│  🌐  Network          │  Open security groups, no VPC isolation      │
│  👤  IAM              │  Over-permissive roles, wildcard policies     │
└──────────────────────┴──────────────────────────────────────────────┘
```

---

## ⚙️ 2. Terraform Basics and Security Posture

### 🔹 2.1 Best Practices — No Hardcoded Credentials

The most common — and most dangerous — IaC security mistake is hardcoding cloud credentials directly in Terraform files.

```hcl
# ❌ NEVER DO THIS — hardcoded credentials
provider "aws" {
  region     = "us-east-1"
  access_key = "AKIAIOSFODNN7EXAMPLE"       # ← hardcoded! instant compromise if pushed
  secret_key = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
}

# ✅ CORRECT — use environment variables or dynamic credentials (Vault)
provider "aws" {
  region = "us-east-1"
  # Credentials injected via environment variables:
  # AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY
}
```

**Approved patterns for credential injection:**
- ✅ Environment variables in CI/CD (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`)
- ✅ **HashiCorp Vault** with short-lived dynamic credentials *(recommended — see Section 6)*
- ✅ IAM Instance Profiles / IRSA (for EKS) — no credentials at all
- ✅ AWS SSO / OIDC-based federation
- ❌ Hardcoded in `.tf` files
- ❌ Stored in `.env` files committed to Git

---

### 🔹 2.2 Files to Always Exclude via .gitignore

Terraform generates several files that **must never be committed** to a Git repository:

```gitignore
# ── Terraform State ────────────────────────────────
# Contains all infrastructure details + secrets in plaintext
*.tfstate
*.tfstate.backup

# ── Terraform Variable Files ───────────────────────
# May contain cloud credentials, DB passwords, API keys
*.tfvars
*.tfvars.json

# ── Terraform Working Directory ────────────────────
.terraform/
.terraform.lock.hcl

# ── Sensitive Environment Files ────────────────────
.env
.env.*

# ── SSH & TLS Keys ─────────────────────────────────
*.pem
*.key
id_rsa
id_rsa.pub
```

> ⚠️ **Critical:** The `.tfstate` file contains **every resource's current configuration in plaintext** — including passwords, connection strings, and IAM credentials. Even on a private repository, `.tfstate` should be stored in a **remote backend** (e.g., S3 + DynamoDB for locking), not committed to Git.

---
