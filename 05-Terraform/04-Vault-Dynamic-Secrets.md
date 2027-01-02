# 🔑 HashiCorp Vault with Terraform

## 🔑 1. HashiCorp Vault — Dynamic Secret Management

### 🔹 1.1 What is Vault?

**HashiCorp Vault** is a **secret management system** that provides short-lived, dynamically generated credentials for applications, CI/CD pipelines, and infrastructure tools — eliminating the need for long-lived static credentials entirely.

Instead of storing a permanent AWS access key in GitHub Secrets, Vault **creates a temporary IAM user on demand** (e.g., valid for 10–30 minutes), uses it for the task, and then automatically revokes it.

```
Traditional approach:              Vault approach:
GitHub Secrets:                    Vault:
  AWS_KEY = AKIA... (permanent)      → Creates IAM user (valid 30 min)
                                     → Returns key to pipeline
  Never expires ❌                   → Key auto-expires ✅
  Must be manually rotated ❌        → Zero manual rotation ✅
  Leaked = permanent access ❌       → Leaked = useless in 30 min ✅
```

---

### 🔹 1.2 GitHub Secrets vs Vault — Why Vault Wins

| 🔍 Aspect | 🔴 GitHub Secrets | 🟢 HashiCorp Vault |
|---|---|---|
| **Credential lifetime** | Long-lived (months/years) | Short-lived (minutes) |
| **Rotation** | Manual — easy to forget | Automatic — zero effort |
| **Audit trail** | Basic GitHub audit log | Full Vault audit log with request metadata |
| **Leaked credential risk** | High — key is valid until manually rotated | Minimal — key expires automatically |
| **Fine-grained access** | Limited to repo-level | Policy-based per role, per path |
| **Cloud-native integration** | Static credentials only | Dynamic IAM users, roles, tokens |
| **Compliance** | Harder to prove zero-standing-privilege | Designed for zero-standing-privilege |

> 💡 **Common assumption:** Vault is only for storing credentials (like a more secure GitHub Secrets). In reality, its core value is **generating short-lived credentials on demand** — so no long-lived credentials ever exist to be stolen.

---

### 🔹 1.3 How Vault Works with GitHub Actions via OIDC

The full end-to-end flow using **OIDC (OpenID Connect / JWT)**:

```
┌─────────────────────────────────────────────────────────────────────────┐
│              GitHub Actions + Vault + AWS — Full OIDC Flow              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  1. Developer pushes Terraform code to GitHub                           │
│         ↓                                                               │
│  2. GitHub Actions pipeline triggers                                    │
│         ↓                                                               │
│  3. Pipeline sends OIDC JWT token to Vault                              │
│         ↓                                                               │
│  4. Vault validates JWT (checks repo, branch, audience)                 │
│         ↓                                                               │
│  5. Vault requests AWS to create a short-lived IAM user                 │
│         ↓                                                               │
│  6. AWS creates temporary IAM user (valid 10–60 min)                    │
│         ↓                                                               │
│  7. Vault returns AWS_ACCESS_KEY + AWS_SECRET_KEY to pipeline           │
│         ↓                                                               │
│  8. Terraform uses credentials to create/update infrastructure          │
│         ↓                                                               │
│  9. Credentials auto-expire → IAM user auto-deleted                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**Key security properties:**
- ✅ No long-lived credentials stored anywhere in the pipeline
- ✅ Credentials scoped to the exact permissions defined in the Vault policy
- ✅ Every credential request is logged in Vault's audit log
- ✅ Leaked credentials are useless after TTL expires (10 min–1 hr)
- ✅ GitHub repository identity is cryptographically verified via OIDC

---

### 🔹 1.4 Installing Vault

Vault can be installed in two ways depending on your infrastructure:

**Option 1 — On an EC2 Instance (as a service):**

```bash
# Install Vault on Ubuntu EC2
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install vault

# Start Vault in dev mode (for testing only)
vault server -dev

# For production — configure a proper storage backend (Raft, Consul, S3)
```

**Option 2 — On Kubernetes (as a Pod/Helm chart):**

```bash
# Install Vault via Helm on Kubernetes
helm repo add hashicorp https://helm.releases.hashicorp.com
helm repo update
helm install vault hashicorp/vault \
  --namespace vault \
  --create-namespace \
  --set "server.dev.enabled=true"    # dev mode only; use HA mode for production
```

> 💡 **Practical Note:** For detailed production installation steps on both EC2 and Kubernetes, refer to HashiCorp's official documentation or use AI tools to generate environment-specific setup commands.

---

### 🔹 1.5 Vault Configuration — Step by Step

Once Vault is running, configure it to issue short-lived AWS credentials for GitHub Actions pipelines.

**Step 1 — Login to Vault:**

```bash
export VAULT_ADDR='http://127.0.0.1:8200'
vault login root
# Output: Token, accessor, policies, lease duration
```

**Step 2 — Enable the AWS Secrets Engine:**

```bash
vault secrets enable aws
# This creates the path: secrets/aws in Vault console
```

**Step 3 — Configure Vault with your AWS root credentials:**

```bash
vault write aws/config/root \
  access_key="ACCESS_KEY" \
  secret_key="SECRET_KEY" \
  region="us-east-1"
```

**Step 4 — Create an AWS IAM Role in Vault (for S3 access):**

```bash
vault write aws/roles/terraform-role \
  credential_type=iam_user \
  policy_document=-<<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:*",
      "Resource": "*"
    }
  ]
}
EOF
```

> 💡 **Scope down permissions** in production — replace `"s3:*"` and `"*"` with the exact actions and specific resource ARNs your pipeline needs. Least privilege applies here too.

**Step 5 — Enable JWT/OIDC Authentication:**

```bash
vault auth enable jwt

vault write auth/jwt/config \
  oidc_discovery_url="https://token.actions.githubusercontent.com" \
  bound_issuer="https://token.actions.githubusercontent.com"
```

**Step 6 — Create a Vault Policy:**

```bash
vault policy write terraform-policy - <<EOF
path "aws/creds/terraform-role" {
  capabilities = ["read"]
}
EOF
```

**Step 7 — Create a JWT Role for GitHub Actions:**

```bash
vault write auth/jwt/role/gh-actions-role - <<EOF
{
  "role_type": "jwt",
  "bound_audiences": ["https://github.com/iam-veeramalla"],
  "user_claim": "sub",
  "bound_claims_type": "glob",
  "bound_claims": {
    "sub": "iam-veeramalla/DevSecOps-Zero-to-Hero:*"
  },
  "token_policies": ["terraform-policy"],
  "token_ttl": "1h"
}
EOF
```

> ✅ **Vault configuration is now complete.** The pipeline is now authorised to request short-lived AWS credentials using its GitHub OIDC identity.

---
