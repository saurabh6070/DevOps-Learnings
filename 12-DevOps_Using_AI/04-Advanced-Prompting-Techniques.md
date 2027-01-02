# 📅 Day 4 — Advanced Prompting Techniques

## 📅 Day 4 — Advanced Prompting Techniques

### 🎯 Goal for Day 4

Design production-grade prompts that:

- Enforce appropriate roles for context-aware reasoning
- Control reasoning depth and structure
- Produce consistent, automation-ready outputs

---

### 🧠 Learn

#### 1️⃣ Role Prompting

Role prompting tells the AI who it is, so it applies the right mental model, vocabulary, and priorities.

**Examples:**
- `"Act as a Kubernetes SRE"`
- `"Act as a production incident commander"`
- `"Act as a CI/CD reliability engineer"`

This improves:
- Correctness of technical vocabulary
- Prioritization of recommendations
- Actionability of suggested fixes

---

#### 2️⃣ Chain-of-Thought (Controlled Reasoning)

Chain-of-thought means asking the AI to reason step by step. In DevOps contexts, you want this reasoning to be:

- Structured and predictable
- Concise and operational
- Safe for production environments

> 💡 **Best Practice:** Ask for explicit sections rather than free-form reasoning.

```
"Provide analysis in clear steps: Symptoms → Root Cause → Impact → Fix"
```

---

#### 3️⃣ Constraints & Formatting

Constraints are what transform AI into a reliable automation tool.

**Common DevOps constraints:**
- Output as JSON or YAML
- Limit verbosity — no padding or filler
- No assumptions about missing information
- Use production-safe, operational language

> 💡 **Constraints = Deterministic outputs.** Treat them as required parameters, not optional polish.

---

### 🧪 Hands-On Tasks

#### 🛠️ Task 1 — Kubernetes Log Analysis (Production-Grade)

**Prompt:**

```
Role: You are a Kubernetes Site Reliability Engineer
Task: Analyze the following application logs
Context: Production Kubernetes cluster
Instructions:
  - Analyze step by step
  - Separate output into: Symptoms, Root Cause, Impact, Remediation
  - Do not assume missing information
  - Keep output concise and operational

Logs:
ERROR Pod my-app-7f9c8b restarted multiple times
Warning BackOff restarting failed container
```

**✅ Expected Output:**

```
Symptoms
- Pod is restarting repeatedly
- Kubernetes is reporting BackOff for container restarts

Likely Root Cause
- Application is failing during startup
- Possible causes: misconfiguration, missing environment variables, or application crash

Impact
- Application is unavailable or degraded
- Active requests may be failing or dropped

Recommended Remediation
- Inspect container logs: kubectl logs <pod-name>
- Validate environment variables and ConfigMaps
- Check resource limits and application startup dependencies
```

- ✅ Matches SRE reasoning patterns
- ✅ Structured, readable, and actionable
- ✅ Safe for production incident documentation

---

#### 🛠️ Task 2 — Same Prompt, JSON Output (Automation-Ready)

Add this constraint to the prompt above:

```
Constraints: Output JSON only — no additional text, no explanation.
```

**✅ Expected Output:**

```json
{
  "symptoms": [
    "Pod restarting repeatedly",
    "BackOff warning from Kubernetes"
  ],
  "likely_root_cause": "Application crashing during startup",
  "impact": "Service instability or downtime",
  "recommended_actions": [
    "Check container logs with kubectl logs",
    "Verify configuration and environment variables",
    "Validate resource limits and startup dependencies"
  ]
}
```

**✅ Perfect for:**
- CI/CD pipeline integrations
- Slack or Webex alert bots
- Automated ticket creation
- Monitoring system webhooks

---

### ✅ End-of-Day Checklist

- [ ] Write a role prompt appropriate for an SRE or incident response scenario
- [ ] Use chain-of-thought structure in a log analysis prompt
- [ ] Apply constraints to produce JSON output from a Kubernetes log
- [ ] Combine role + structured reasoning + constraints in a single production-grade prompt

---
---
