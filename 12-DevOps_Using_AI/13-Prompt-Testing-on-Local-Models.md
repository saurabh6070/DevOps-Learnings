# 📅 Day 13 — Prompt Testing on Local Models

## 📅 Day 13 — Prompt Testing on Local Models

### 🎯 Goal for Day 13

Build systematic model evaluation skills by comparing outputs across multiple local LLMs using the same prompts.

---

### 🔧 Setup

Pull 2–3 local models to compare:

```bash
ollama run llama3
ollama run mistral
ollama run phi3
```

| Model | Characteristic |
|---|---|
| `llama3` | Strong reasoning, more detailed |
| `mistral` | Fast and efficient |
| `phi3` | Lightweight, good for edge/dev |

---

### 🧪 Evaluation Process

#### Step 1 — Use the Same Prompt Across All Models

```
Explain how CI/CD pipelines work in DevOps.
Include real-world examples and best practices.
```

---

#### Step 2 — Capture and Compare Outputs

| Criteria | Llama 3 | Mistral | Phi-3 |
|---|---|---|---|
| Accuracy | ✅ High | ✅ Medium | ⚠️ Basic |
| Depth | ✅ Detailed | ⚠️ Moderate | ❌ Shallow |
| Clarity | ✅ Clear | ✅ Clear | ✅ Simple |
| Real-world examples | ✅ Included | ⚠️ Generic | ❌ Few |
| Hallucination risk | Low | Medium | High |

---

#### Step 3 — Evaluate Key Dimensions

Assess each output across five dimensions:

1. **Instruction following** — Did the model address all parts of the prompt?
2. **Depth vs brevity** — Is the answer appropriately detailed, or too shallow/verbose?
3. **Factual accuracy** — Are DevOps concepts correctly described?
4. **Hallucinations** — Any fabricated tools, commands, or claims?
5. **Consistency** — Run the same prompt twice; does the output vary significantly?

---

#### Step 4 — Identify Limitations

| Model | Typical Limitation |
|---|---|
| `phi3` | Lacks depth, skips edge cases |
| `mistral` | Sometimes misses nuanced details |
| `llama3` | Slower, occasionally verbose |

---

#### Step 5 — Refine Your Prompt and Re-Test

**Improved prompt (v2):**

```
Explain CI/CD pipelines in DevOps with:
1. A clear definition
2. A step-by-step workflow
3. Real-world tools (e.g., Jenkins, GitHub Actions, GitLab CI)
4. Three concrete best practices

Keep the explanation structured and under 200 words.
```

Re-run across all models and compare whether the structured prompt improves output quality.

---

#### 🚀 Bonus — Edge-Case Prompts

Test how models behave under pressure:

```
# Ambiguous prompt
Explain pipelines.

# Complex reasoning
Design a CI/CD pipeline for a microservices architecture using Kubernetes.

# Debugging task
Why is my GitHub Actions pipeline failing with a permission denied error?
```

---

### ✅ End-of-Day Checklist

- [ ] Run the same prompt across `llama3`, `mistral`, and `phi3`
- [ ] Build a comparison table with accuracy, depth, and hallucination scores
- [ ] Identify one clear limitation per model
- [ ] Refine the prompt and re-run to measure improvement
- [ ] Test at least one edge-case or ambiguous prompt

---
---
