# 📅 Day 23 — AI in CI/CD

## 📅 Day 23 — AI in CI/CD

### 🎯 Goal for Day 23

Integrate AI into CI/CD pipelines for automated security scan summarization, PR code review, and intelligent pipeline decision-making.

---

### 🛠️ Practice Use Cases

#### 🔐 Use Case 1 — AI Security Scan Summary

**Problem:** Security tools like Trivy, Snyk, and SonarQube produce large, noisy reports that are hard to act on quickly.

**Solution:** Use AI to summarize vulnerabilities, surface critical issues, and generate fix recommendations.

**Script (`security_ai.py`):**

```python
import requests
import os

API_KEY = os.getenv("API_KEY")

def summarize_report(report):
    prompt = f"""
You are a security expert.

Analyze this security scan report:
{report}

Provide:
- Critical vulnerabilities (list each)
- Overall risk level
- Specific fix recommendations per issue
"""
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}]
        }
    )
    return response.json()["choices"][0]["message"]["content"]
```

---

#### 🔍 Use Case 2 — PR Review Automation

AI can review code changes for quality, security, and correctness before they're merged.

**Prompt:**

```
Review this code change and provide feedback on:
- Security vulnerabilities
- Coding best practices
- Potential bugs or edge cases
- Performance concerns
```

---

#### ⚙️ Use Case 3 — GitHub Actions Integration

**`.github/workflows/ai-review.yml`:**

```yaml
name: AI PR Review

on:
  pull_request:

jobs:
  ai-review:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout Code
        uses: actions/checkout@v3

      - name: Run AI Security Review
        run: python security_ai.py
        env:
          API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

---

### 🔄 Full CI/CD + AI Flow

```
PR Created
→ Security scan runs (Trivy / Snyk)
→ Scan report sent to AI
→ AI generates human-readable summary
→ Summary posted as PR comment or Slack alert
→ Pipeline passes or fails based on severity
```

---

### 🧪 Practice Tasks

**Task 1 — Security summary:**
1. Paste a sample Trivy or Snyk scan output into AI
2. Prompt for critical issues, risk level, and fixes
3. Validate the summary is actionable

**Task 2 — PR review:**
1. Take a sample code diff
2. Ask AI to review for security and best practices
3. Compare AI suggestions with what a human reviewer would catch

**Task 3 — Pipeline integration:**
1. Add a step to an existing GitHub Actions workflow
2. Trigger on pull request events
3. Output AI summary to the pipeline log

---

### 💡 Pro Tips

- Use structured JSON output so summaries can trigger automated pass/fail decisions
- Chunk large scan reports — don't exceed token limits
- Cache AI results per commit SHA to avoid repeat API calls
- Combine security summaries with Slack alerts for team visibility

---

### ✅ End-of-Day Checklist

- [ ] Write `security_ai.py` and test it with a sample vulnerability report
- [ ] Build a PR review prompt and validate the AI's suggestions
- [ ] Add an AI review step to a GitHub Actions workflow
- [ ] Test the full pipeline: scan → AI summary → log output

---
---
