# 🚀 End-to-End Demo and Summary

## 🚀 1. End-to-End Demo — Terraform + Vault + GitHub Actions

### 🔹 1.1 Terraform Config — S3 Bucket

Create the Terraform configuration to provision an S3 bucket:

```bash
mkdir terraform
vi terraform/main.tf
```

**`terraform/main.tf`:**

```hcl
# ── 1. Define the AWS Provider ────────────────────────────────
provider "aws" {
  region = "us-east-1"
  # Credentials injected via environment variables from Vault
}

# ── 2. Create a Random ID for unique bucket naming ────────────
resource "random_id" "bucket_suffix" {
  byte_length = 4
}

# ── 3. Create the S3 Bucket ───────────────────────────────────
resource "aws_s3_bucket" "vault_test_bucket" {
  bucket = "devsecops-vault-demo-${random_id.bucket_suffix.hex}"

  tags = {
    Name        = "Vault Dynamic Secret Test"
    Environment = "Dev"
    ManagedBy   = "Terraform"
  }
}

# ── 4. Output the bucket name (visible in GitHub Actions logs) ─
output "bucket_name" {
  value = aws_s3_bucket.vault_test_bucket.id
}
```

---

### 🔹 1.2 GitHub Actions Workflow — infra-set.yml

Create the CI/CD workflow that fetches short-lived credentials from Vault and applies the Terraform config:

```bash
mkdir -p .github/workflows/
vi .github/workflows/infra-set.yml
```

**`.github/workflows/infra-set.yml`:**

```yaml
name: Terraform Deployment

on: [push]

permissions:
  id-token: write      # Required for OIDC JWT token generation
  contents: read       # Required for actions/checkout

jobs:
  deploy:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: ./terraform

    steps:
      # ── Step 1: Checkout the repository ──────────────────────
      - uses: actions/checkout@v4

      # ── Step 2: Fetch short-lived AWS credentials from Vault ──
      - name: Fetch Keys from Vault
        uses: hashicorp/vault-action@v3
        with:
          url: http://<YOUR_EC2_IP>:8200
          role: gh-actions-role
          method: jwt
          secrets: |
            aws/creds/terraform-role access_key | AWS_ACCESS_KEY_ID ;
            aws/creds/terraform-role secret_key | AWS_SECRET_ACCESS_KEY

      # ── Step 3: Setup Terraform ───────────────────────────────
      - uses: hashicorp/setup-terraform@v3

      # ── Step 4: Initialise Terraform ──────────────────────────
      - run: terraform init

      # ── Step 5: Preview the planned changes ───────────────────
      - run: terraform plan

      # ── Step 6: Apply infrastructure changes ──────────────────
      - run: terraform apply -auto-approve
```

---

### 🔹 1.3 How the Full Flow Works

Once this workflow file is committed and pushed, here is exactly what happens:

```
1. 📤  Developer pushes code to GitHub
        ↓
2. ⚙️  GitHub Actions pipeline triggers automatically
        ↓
3. 🔐  Pipeline sends OIDC JWT token to Vault (vault-action step)
        ↓
4. ✅  Vault validates JWT — confirms the request comes from
        the correct GitHub repo and branch
        ↓
5. 🏭  Vault requests AWS to create a temporary IAM user
        with s3:* permissions (as defined in terraform-role)
        ↓
6. 🔑  AWS creates the IAM user — valid for 10–15 minutes
        ↓
7. 📬  Vault returns AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY
        to the GitHub Actions environment
        ↓
8. 🏗️  Terraform init → plan → apply runs using those credentials
        ↓
9. 🪣  S3 bucket is created in AWS
        ↓
10. ⏱️  Credentials TTL expires → IAM user is automatically deleted
```

> ✅ **The main purpose of Vault here:** Provide **short-lived, zero-standing-privilege AWS credentials** to GitHub Actions via OIDC JWT — so no permanent credentials ever exist anywhere in the pipeline or codebase.

---

## 🔒 2. IaC Security — Defence in Depth

A secure IaC pipeline uses multiple overlapping controls — if one layer is missed, another catches it:

```
┌──────────────────────────────────────────────────────────────────────┐
│              IaC SECURITY — DEFENCE IN DEPTH                         │
├────────┬─────────────────────────────────────────────────────────────┤
│ Layer  │ Control                                                      │
├────────┼─────────────────────────────────────────────────────────────┤
│   1    │ 📄  .gitignore         → Block .tfstate, .tfvars, .env      │
│   2    │ 🪝  GitLeaks Hook      → Block hardcoded credentials        │
│   3    │ 🔍  Checkov (local)    → Scan .tf files before committing   │
│   4    │ 🔍  Checkov (CI/CD)    → Mandatory misconfiguration gate    │
│   5    │ ⚙️  GitLeaks Actions   → Repo-wide secret scan on every PR  │
│   6    │ 🛡️  Branch Protection  → PR + 2 approvals before merge      │
│   7    │ 🔑  Vault + OIDC       → Short-lived dynamic credentials    │
│   8    │ 📋  CODEOWNERS         → Infra changes reviewed by platform │
│   9    │ 🔒  Remote Backend     → .tfstate in S3, never in Git       │
│  10    │ 🤖  Dependabot         → Auto-update provider versions      │
└────────┴─────────────────────────────────────────────────────────────┘
```

| 🔢 Layer | 🛠️ Control | 🎯 What It Prevents |
|---|---|---|
| 1 | `.gitignore` | `.tfstate`, `.tfvars`, `.env` pushed to Git |
| 2 | GitLeaks pre-commit hook | Hardcoded AWS keys, secrets in `.tf` files |
| 3 | Checkov (local CLI) | Misconfigs caught before commit |
| 4 | Checkov (CI/CD) | Misconfigs block PR merge entirely |
| 5 | GitLeaks GitHub Actions | Secrets in any push or PR — last automated net |
| 6 | Branch Protection | Unreviewed infra changes reaching main |
| 7 | Vault + OIDC | Long-lived credentials — replaced with dynamic |
| 8 | CODEOWNERS | Terraform changes merged without platform review |
| 9 | Remote Backend | State file secrets exposed in Git history |
| 10 | Dependabot | Outdated Terraform provider versions with CVEs |

---

## ✅ 3. Summary

| 🏷️ Topic | 💡 Key Takeaway |
|---|---|
| 🏗️ **IaC Security** | Infrastructure code carries the same security risks as application code — treat it accordingly |
| 🚫 **No Hardcoded Creds** | Never hardcode AWS keys in `.tf` files — use env vars, Vault, or IAM Instance Profiles |
| 📄 **.gitignore** | Always exclude `.tfstate`, `.tfvars`, `.env`, `.pem` — state files contain plaintext secrets |
| 🪝 **GitLeaks Hook** | Block accidental credential commits in Terraform repos before they reach GitHub |
| 🔍 **Checkov** | Static IaC scanner — catches public buckets, open ports, missing encryption before deployment |
| ⚙️ **Checkov in CI/CD** | Make Checkov a mandatory PR gate — misconfigs block merge until fixed |
| 📦 **Terraform in GitHub** | Enables review, backup, auditing, rollback, and automated security scanning |
| 🔑 **HashiCorp Vault** | Dynamic secret management — generates short-lived credentials on demand via OIDC |
| 🆚 **Vault vs GitHub Secrets** | GitHub Secrets = long-lived, manual rotation; Vault = short-lived, automatic, audited |
| 🤝 **OIDC JWT Flow** | GitHub Actions authenticates to Vault via OIDC → Vault creates temp IAM user → pipeline runs → creds expire |
| ⏱️ **Short-lived Creds** | Vault creates a temporary IAM user for 10–60 min — expired and deleted automatically after use |
| 🏭 **End-to-End Flow** | Push code → Actions triggers → Vault issues creds → Terraform applies → creds auto-expire |
| 🔒 **Remote Backend** | Store `.tfstate` in S3 + DynamoDB — never in Git, never local |

---
