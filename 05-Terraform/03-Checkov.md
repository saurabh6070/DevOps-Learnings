# 🔍 Checkov

## 🔍 1. Checkov — IaC Misconfiguration Scanner

### 🔹 1.1 What is Checkov?

**Checkov** is an open-source static analysis tool specifically designed to scan **Infrastructure as Code files** for security misconfigurations and compliance violations — before they are ever deployed.

- Supports: **Terraform, CloudFormation, Kubernetes, Helm, Dockerfile, Bicep, ARM**
- Checks against: **CIS Benchmarks, SOC2, PCI-DSS, HIPAA, GDPR, NIST**
- Runs: locally in CLI, as a pre-commit hook, or in CI/CD pipelines
- Output: pass/fail report with CVE references and remediation guidance

---

### 🔹 1.2 Why Checkov is Needed

**Real-world scenario:**

> A junior DevOps engineer creates a Terraform config to provision an S3 bucket. They focus on getting it working and inadvertently leave the bucket publicly accessible. During code review, this misconfiguration is missed — reviewers are checking logic, not security settings. The bucket is deployed and contains sensitive data. It is discovered and scraped within hours.

**This is exactly the scenario Checkov prevents.**

Checkov catches issues like:
- 🪣 S3 bucket is publicly accessible
- 🔓 S3 bucket versioning disabled
- 🔐 S3 bucket encryption not enabled
- 🌐 Security group allows `0.0.0.0/0` on port 22 (SSH open to internet)
- 📝 CloudTrail logging disabled
- 🔑 IAM policies with wildcard `*` actions
- 🗄️ RDS instance publicly accessible
- 🔒 No MFA delete on S3 bucket

---

### 🔹 1.3 Installing and Running Checkov

**Install:**

```bash
# Install via pip
pip install checkov

# Verify installation
checkov --version
```

**Scan a Terraform directory:**

```bash
# Scan the current directory
checkov -d .

# Scan a specific Terraform file
checkov -f main.tf

# Scan and output as JUnit XML (for CI/CD integration)
checkov -d . -o junitxml > checkov-report.xml

# Scan and output as JSON
checkov -d . -o json > checkov-report.json
```

**Example — Checkov report output:**

```
Passed checks: 4, Failed checks: 3, Skipped checks: 0

Check: CKV_AWS_20: "Ensure the S3 bucket has access control list (ACL) applied"
  FAILED for resource: aws_s3_bucket.vault_test_bucket
  File: /terraform/main.tf:10-25

Check: CKV_AWS_18: "Ensure the S3 bucket has access logging enabled"
  FAILED for resource: aws_s3_bucket.vault_test_bucket
  File: /terraform/main.tf:10-25

Check: CKV_AWS_145: "Ensure that S3 buckets are encrypted with KMS by default"
  FAILED for resource: aws_s3_bucket.vault_test_bucket
  File: /terraform/main.tf:10-25
```

---

### 🔹 1.4 Checkov in CI/CD Pipeline

Add Checkov as a mandatory stage in your GitHub Actions pipeline — block deployment if any **HIGH** or **CRITICAL** misconfigurations are detected:

```yaml
name: Terraform Security Scan

on: [pull_request, push]

jobs:
  checkov:
    name: Checkov IaC Scan
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.x'

      - name: Install Checkov
        run: pip install checkov

      - name: Run Checkov Scan
        run: |
          checkov -d ./terraform \
            --output cli \
            --output junitxml \
            --output-file-path checkov-results.xml \
            --soft-fail   # Remove this flag to fail the pipeline on any issue

      - name: Upload Checkov Results
        uses: actions/upload-artifact@v3
        if: always()
        with:
          name: checkov-results
          path: checkov-results.xml
```

> 💡 **Remove `--soft-fail`** once your team has addressed existing findings. In a mature DevSecOps pipeline, any Checkov failure should **block the PR from merging**.

---
