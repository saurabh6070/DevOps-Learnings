# 📅 Day 6 — AI for Real DevOps Tasks

## 📅 Day 6 — AI for Real DevOps Tasks

### 🎯 Goal for Day 6

Apply AI to four high-value, everyday DevOps workflows:

- RCA generation after incidents
- YAML explanation and review
- Helm values pre-deployment checks
- Security scan summarization

> By the end of today, AI should feel like a natural part of your daily DevOps toolkit.

---

### 🧪 Practice Use Cases

#### 🛠️ Use Case 1 — RCA (Root Cause Analysis) Generation

**Scenario:** A production incident occurred — service down, latency spike, pod crash, or pipeline failure.

**Prompt:**

```
Generate an RCA for the following incident:

- Date: 23 Apr 2026
- Impact: Checkout service unavailable for 15 minutes
- Symptoms:
    - Pods restarted repeatedly
    - Error: "OOMKilled"
- Environment: Kubernetes, 3 replicas
- Recent change: New release deployed 10 minutes before incident

Provide:
- Summary
- Root cause
- Contributing factors
- Resolution
- Preventive actions
```

**✅ Expected Output Structure:**

| Section | Example Content |
|---|---|
| **Incident Summary** | Service outage for 15 min, checkout impacted |
| **Root Cause** | Memory limit too low / memory leak introduced in release |
| **Contributing Factors** | No HPA, missing memory requests, no pre-deploy load test |
| **Resolution** | Rollback deployment, increase memory limits |
| **Preventive Actions** | Load testing in staging, alerting on OOM events, LimitRange policies |

> 💡 **Daily Use Tip:** Run this prompt after every Sev-2 or Sev-3 incident to standardize RCAs and save hours of post-incident writing.

---

#### 🛠️ Use Case 2 — YAML Explanation

**Sample YAML:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout
spec:
  replicas: 3
  selector:
    matchLabels:
      app: checkout
  template:
    metadata:
      labels:
        app: checkout
    spec:
      containers:
      - name: checkout
        image: checkout:v2
        resources:
          limits:
            memory: "512Mi"
            cpu: "500m"
```

**Prompt:**

```
Explain this Kubernetes YAML line by line.
Highlight potential issues and suggest best practices.
```

**✅ What AI Should Catch:**
- What each field does and why it matters
- Missing `resources.requests` (only `limits` defined)
- No `readinessProbe` or `livenessProbe`
- No `imagePullPolicy` defined
- No annotations for monitoring or alerting

> 💡 **Daily Use Tip:** Any YAML you don't fully understand → paste it into AI before deploying.

---

#### 🛠️ Use Case 3 — Helm Values Review

**Sample `values.yaml`:**

```yaml
replicaCount: 1
resources:
  limits:
    cpu: 100m
    memory: 128Mi
autoscaling:
  enabled: false
service:
  type: LoadBalancer
```

**Prompt:**

```
Review this Helm values.yaml from a production readiness perspective.
Suggest improvements and flag risks.
```

**✅ Expected Feedback:**

| Flag | Issue |
|---|---|
| 🚩 | Single replica — no high availability |
| ⚠️ | Memory limit of 128Mi is likely too low for production |
| ⚠️ | HPA disabled — no auto-scaling under load |
| 🚩 | `LoadBalancer` type exposes service publicly |
| ✅ | Suggest separate prod vs non-prod values files |

> 💡 **Daily Use Tip:** Make AI your Helm reviewer before every release PR.

---

#### 🛠️ Use Case 4 — Security Scan Summary

**Sample Input (Trivy / Snyk / Prisma output):**

```
CRITICAL: openssl 1.1.1 vulnerable to CVE-2023-0286
HIGH:     curl <7.87.0 vulnerable to CVE-2023-23916
LOW:      bash informational issue
```

**Prompt:**

```
Summarize this security scan for engineering leadership.
Include risk level, impact, and remediation priority for each finding.
```

**✅ Expected Output:**
- Executive-friendly summary with plain-language impact
- Clear split: what needs an immediate fix vs what goes to backlog
- Specific upgrade recommendations per package
- Deployment risk assessment for the current build

> 💡 **Daily Use Tip:** AI turns raw security scan output into actionable decisions — not just noise.

---

### ✅ End-of-Day Checklist

- [ ] Generate a structured RCA using AI from a sample incident
- [ ] Paste a Kubernetes YAML and identify AI-flagged issues
- [ ] Review a Helm `values.yaml` for production readiness gaps
- [ ] Convert a raw security scan output into a leadership-ready summary

---
---
