# 📅 Day 7 — DevOps Prompt Library

## 📅 Day 7 — DevOps Prompt Library

### 🎯 Goal for Day 7

Build a personal, reusable prompt library for high-impact day-to-day DevOps work — so you spend less time writing prompts and more time using them.

---

### 📌 How to Use This Library

1. Copy the prompt
2. Replace placeholders (`< >`) with your actual data
3. Paste into ChatGPT, Claude, or GitHub Copilot
4. Iterate with follow-up questions as needed

---

### 🔧 Kubernetes Troubleshooting Prompts

#### 1️⃣ Pod Crash / Restart Loop

```
You are a Kubernetes expert.
Analyze the following issue and provide:
- Root cause
- Evidence from logs and events
- Immediate fix
- Long-term prevention

kubectl describe pod output:
<PASTE HERE>

kubectl logs output:
<PASTE HERE>
```

---

#### 2️⃣ OOMKilled / Resource Issues

```
Investigate this Kubernetes pod being OOMKilled.
Provide:
- Why it happened
- Whether the current limits and requests are appropriate
- Recommended corrected values
- Monitoring and alerting improvements

Pod spec:
<PASTE POD YAML>

Metrics (if available):
<PASTE METRICS>
```

---

#### 3️⃣ Service Not Reachable

```
A Kubernetes service is not reachable from within the cluster.
Analyze:
- Service type and configuration
- Whether selectors match pod labels
- Endpoints status
- Potential network policy impact

Service YAML:
<PASTE SERVICE YAML>

Pod labels:
<PASTE LABELS>
```

---

### 🐳 Docker Optimization Prompts

#### 4️⃣ Dockerfile Optimization

```
Review the following Dockerfile.
Goals:
- Reduce final image size
- Improve build layer caching
- Follow security best practices

Dockerfile:
<PASTE DOCKERFILE>
```

---

#### 5️⃣ Slow Docker Builds

```
My Docker builds are taking too long.
Analyze this Dockerfile and suggest:
- Layer caching improvements
- Optimal instruction ordering
- Where to apply multi-stage builds

Dockerfile:
<PASTE DOCKERFILE>
```

---

#### 6️⃣ Container Security Review

```
Review this Dockerfile from a security perspective.
Check for:
- Root user usage
- Vulnerable or outdated base images
- Secrets or credentials exposure
- Runtime hardening opportunities

Dockerfile:
<PASTE DOCKERFILE>
```

---

### 🔁 CI/CD Pipeline Prompts

#### 7️⃣ Pipeline Failure Analysis

```
Analyze the following CI/CD pipeline failure.
Provide:
- Root cause of the failure
- Explanation of the failing stage
- Quick fix to unblock the build
- Preventive improvements for future runs

Pipeline logs:
<PASTE LOGS>
```

---

#### 8️⃣ CI/CD Best Practices Review

```
Review this CI/CD pipeline configuration.
Evaluate across four dimensions:
- Security
- Performance
- Maintainability
- Environment separation (dev / staging / prod)

Pipeline YAML:
<PASTE PIPELINE YAML>
```

---

#### 9️⃣ Pre-Merge Safety Check

```
Act as a senior DevOps reviewer.
Review this change before it is merged to main:
- Identify risks
- Flag missing checks or gates
- Assess rollback readiness
- Describe potential production impact

Change details:
<PASTE PR / DIFF / CONFIG>
```

---

### 🛡️ Bonus — Production Readiness Assessment

```
Assess the production readiness of the following service.
Evaluate across five pillars:
- Scalability
- Resilience and fault tolerance
- Observability (logs, metrics, traces)
- Security posture
- Cost risks

Architecture and configs:
<PASTE DETAILS>
```

---

### 📈 Suggested Next Steps

- Version this library in a Git repo
- Add real incident examples as context
- Tag prompts by severity: `P0 / P1 / P2`
- Share with your team as a shared prompt runbook

---

### ✅ End-of-Day Checklist

- [ ] Save the full prompt library to your own repo or notes
- [ ] Test at least 3 prompts with real or sample data
- [ ] Customize placeholders for your actual stack and tooling
- [ ] Identify 1–2 prompts you'll use this week in real work

---
---
