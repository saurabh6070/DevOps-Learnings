# 📅 Day 2 — Prompt Engineering Basics

## 📅 Day 2 — Prompt Engineering Basics

### 🎯 Goal for Day 2

By the end of Day 2, you should be able to:

- ✅ Understand the four-part anatomy of a strong prompt
- ✅ Write zero-shot prompts that produce clear, repeatable outputs
- ✅ Apply structured prompting to real DevOps tasks

---

### 🧠 Learn

#### 1️⃣ Prompt Anatomy

A well-structured prompt has four parts that work together to eliminate ambiguity:

| Part | Purpose | Example |
|---|---|---|
| **Role** | Who the AI should act as | `"Act as a DevOps engineer…"` |
| **Task** | What you want done | `"Explain CrashLoopBackOff"` |
| **Context** | Background or target audience | `"For a beginner with basic Docker knowledge"` |
| **Constraints** | Format, depth, tone, limits | `"Simple language, no jargon, under 5 sentences"` |

> 💡 **Key Insight:** Using all four parts consistently produces outputs that are clear, repeatable, and deterministic — critical for DevOps automation.

---

#### 2️⃣ Zero-Shot Prompting

**Zero-shot** means providing no examples — the model relies entirely on prompt clarity.

```
"Explain Kubernetes CrashLoopBackOff in simple terms."
```

**When to use zero-shot in DevOps:**
- Generating scripts quickly
- Explaining errors or concepts
- Creating config templates on the fly

---

### 🧪 Hands-On Tasks

#### 🛠️ Task 1 — Explain Kubernetes CrashLoopBackOff

**Prompt:**

```
Role: You are a DevOps engineer
Task: Explain CrashLoopBackOff
Context: To a beginner
Constraints: Simple language, no Kubernetes jargon, under 5 sentences
```

**✅ Example Output:**

> CrashLoopBackOff means a container in Kubernetes keeps starting and crashing repeatedly. Kubernetes tries to restart it, but since the application fails each time, it waits progressively longer between retries. This usually happens due to configuration errors, missing environment variables, or the app crashing at startup. Fixing the root cause stops the loop.

- ✅ Clear, short, beginner-friendly
- ✅ Zero-shot — no examples needed
- ✅ Deterministic and repeatable

---

#### 🛠️ Task 2 — Generate a Dockerfile for a Python Flask App

**Prompt:**

```
Role: Act as a DevOps engineer
Task: Generate a Dockerfile
Context: Python Flask application
Constraints: Lightweight, production-ready, expose port 5000
```

**✅ Resulting Dockerfile:**

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

- ✅ Lightweight and production-ready
- ✅ Deterministic output
- ✅ Easily pluggable into CI/CD pipelines

---

### ✅ End-of-Day Checklist

- [ ] Understand the four components of a strong prompt
- [ ] Write a zero-shot prompt for a DevOps concept explanation
- [ ] Use structured prompts to generate a working Dockerfile
- [ ] Recognize when zero-shot is sufficient vs when examples are needed

---
---
