# 📅 Day 5 — Prompt Testing & Refinement

## 📅 Day 5 — Prompt Testing & Refinement

### 🎯 Goal for Day 5

Develop prompt debugging skills so your prompts remain stable, repeatable, and safe for production use and automation pipelines.

---

### 🧠 Learn

#### 1️⃣ Why Prompts Break

Prompts fail for predictable, fixable reasons:

**a) Ambiguity**
- Vague verbs: *analyze*, *explain*, *fix* — without scope
- No definition of expected output format or depth

**b) Missing Constraints**
- No format specified → inconsistent, unpredictable outputs
- No scope defined → model fills gaps with hallucinations

**c) Context Drift**
- AI assumes details you didn't provide
- Environment not specified (prod vs staging vs dev)

**d) Overloaded Prompts**
- Too many tasks bundled into one prompt
- No prioritization — model picks what to focus on

> 💡 **Mental Model:** Treat prompts like API calls. Unclear inputs reliably produce unreliable outputs.

---

#### 2️⃣ Prompt Versioning

Treat prompts like code — version them, track changes, and change one thing at a time.

**Best practices:**
- Name versions clearly: `prompt-analyze-logs-v1`, `v2`, `v3`
- Change one variable per iteration
- Document *why* each version was updated

**Example changelog:**
```
prompt-analyze-logs-v3
- Added JSON output constraint
- Removed ambiguous verb "check"
- Added explicit instruction: do not assume missing information
```

> ✅ Especially important for CI/CD pipelines, alerting bots, and automated workflows.

---

#### 3️⃣ Reducing Hallucinations

Hallucinations occur when the AI fills knowledge gaps with plausible-sounding guesses.

**Techniques to reduce them:**
- Explicitly state: `"Do not assume missing information"`
- Instruct the model to flag unknowns: `"If data is missing, state 'insufficient data'"`
- Narrow the scope and specify the environment clearly

---

### 🧪 Hands-On Tasks

#### 🛠️ Task 1 — Compare Three Prompts, Measure Quality

**🔴 Prompt A — Weak**

```
Analyze this Kubernetes error and suggest a fix.
```

❌ Problems: No role, no context, no format, high hallucination risk

---

**🟡 Prompt B — Better**

```
Act as a DevOps engineer. Analyze this Kubernetes error and suggest a fix.
```

✅ Role added — but still vague, unstructured, and open-ended

---

**🟢 Prompt C — Production-Grade**

```
Role: Act as a Kubernetes SRE
Task: Analyze the following error
Context: Production Kubernetes cluster
Constraints:
  - Do not assume missing information
  - Separate output into: Symptoms, Root Cause, Remediation
  - Keep output concise and operational

Error: BackOff restarting failed container
```

✅ Clear scope, structured output, low hallucination risk, fully reusable

---

#### 📊 Output Quality Comparison

| Prompt | Consistency | Structure | Hallucination Safety |
|---|---|---|---|
| **Prompt A** | ❌ Low | ❌ None | ❌ Risky |
| **Prompt B** | ⚠️ Medium | ❌ Weak | ⚠️ Medium |
| **Prompt C** | ✅ High | ✅ Strong | ✅ Safe |

---

#### 🛠️ Task 2 — Rewrite a Weak Prompt

**❌ Original Prompt:**

```
Check this CI failure and explain what went wrong.
```

**✅ Refined Prompt (v2):**

```
Role: Act as a CI/CD reliability engineer
Task: Analyze the following CI pipeline failure
Context: Jenkins build on the production branch
Constraints:
  - Identify the stage where the failure occurred
  - Provide the most likely cause
  - Suggest the next concrete debugging step
  - Do not assume missing log data

Failure Log: <paste log here>
```

- ✅ Clear inputs → predictable outputs
- ✅ Minimal hallucination risk
- ✅ Directly reusable across pipeline failures

---

### ✅ End-of-Day Checklist

- [ ] Identify the four common reasons a prompt breaks
- [ ] Compare a weak, medium, and production-grade prompt for the same task
- [ ] Rewrite a vague prompt using role, task, context, and constraints
- [ ] Apply at least one hallucination-reduction technique
- [ ] Adopt a versioning habit for prompts used in automation

---

---
