# 📅 Day 3 — One-Shot & Few-Shot Prompting

## 📅 Day 3 — One-Shot & Few-Shot Prompting

### 🎯 Goal for Day 3

Learn how to embed examples directly in prompts to get structured, consistent, and reliable outputs — especially for logs, alerts, and automation pipelines.

---

### 🧠 Learn

#### 1️⃣ One-Shot vs Few-Shot Prompting

| Type | Meaning | When to Use |
|---|---|---|
| **Zero-Shot** | No examples provided | Task is simple or widely understood |
| **One-Shot** | One example provided | Output format needs to be matched exactly |
| **Few-Shot (n-shot)** | 2–5 examples provided | Pattern recognition or consistency is required |

> 💡 **Key Insight:** Examples reduce ambiguity. They're extremely useful in DevOps automation when working with logs, JSON, YAML, and CI reports.

---

#### 2️⃣ When to Use Examples

Reach for one-shot or few-shot prompting when:

- You need structured output: JSON, YAML, tables
- Log formats are inconsistent or noisy
- You want the AI to match your exact output format
- Previous zero-shot outputs were too variable

---

### 🧪 Hands-On Tasks

#### 🛠️ Task 1 — One-Shot Log Analysis

**Prompt:**

```
Role: Act as a DevOps incident analyst
Task: Analyze application logs
Context: Production Kubernetes environment

Example:
  Input:
  ERROR [2026-04-14 10:21:30] Connection timeout while connecting to database
  
  Output:
  Root cause: Database unreachable.
  Suggested action: Check network policy and database service status.

Now analyze the following log:
ERROR [2026-04-15 09:11:02] Authentication failed for service account
```

**✅ Expected Output:**

```
Root cause: Invalid or expired service account credentials.
Suggested action: Verify credentials and rotate secrets if needed.
```

- ✅ Output structure matches the example exactly
- ✅ One example was sufficient — classic one-shot

---

#### 🛠️ Task 2 — Few-Shot Log Severity Classification

**Prompt:**

```
Role: Act as a DevOps log classification system
Task: Classify logs into severity levels

Examples:
  Log: INFO Server started successfully
  Severity: LOW

  Log: WARN Disk usage above 80%
  Severity: MEDIUM

  Log: ERROR Pod OOMKilled
  Severity: HIGH

Now classify:
ERROR Image pull failed due to unauthorized access
```

**✅ Expected Output:**

```
Severity: HIGH
```

- ✅ Few examples teach pattern recognition effectively
- ✅ Classification is consistent and predictable

---

#### 🛠️ Task 3 — Force JSON-Structured Output

**Prompt:**

```
Role: Act as a DevOps automation assistant
Task: Analyze the following log entry
Constraints: Return output ONLY in JSON format — no additional text

Log: ERROR Container restarted 5 times due to CrashLoopBackOff
```

**✅ Expected Output:**

```json
{
  "severity": "HIGH",
  "issue": "CrashLoopBackOff",
  "possible_cause": "Application crashing on startup",
  "recommended_action": "Check application logs and configuration"
}
```

- ✅ Machine-readable and CI/CD-friendly
- ✅ Directly usable in Slack bots, Jenkins pipelines, or auto-ticketing systems

---

### ✅ End-of-Day Checklist

- [ ] Explain the difference between zero-shot, one-shot, and few-shot prompting
- [ ] Use a one-shot prompt to get consistently structured log analysis
- [ ] Apply few-shot prompting for log severity classification
- [ ] Force JSON output from a log analysis prompt

---
---
