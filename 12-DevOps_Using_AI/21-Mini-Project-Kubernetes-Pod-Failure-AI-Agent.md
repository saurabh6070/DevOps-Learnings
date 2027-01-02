# 📅 Day 21 — Mini Project: Kubernetes Pod Failure AI Agent

## 📅 Day 21 — Mini Project: Kubernetes Pod Failure AI Agent

### 🎯 Goal for Day 21

Build a real AI-powered DevOps assistant that reads Kubernetes pod logs, generates an RCA, and optionally sends a Slack alert.

---

### 🏗️ Project Architecture

```
Pod Logs (logs.txt) → Python AI Agent → RCA + Fix Suggestion → (Optional) Slack Alert
```

---

### 📁 Project Structure

```
k8s-ai-agent/
├── app.py
├── notifier.py
├── sample_logs.txt
├── requirements.txt
└── Dockerfile
```

---

### 🔧 Step-by-Step Build

#### Step 1 — Sample Logs (`sample_logs.txt`)

```
Error: CrashLoopBackOff
Back-off restarting failed container
Reason: environment variable DB_HOST not set
```

---

#### Step 2 — AI Agent Script (`app.py`)

```python
import os
import requests

API_KEY = os.getenv("API_KEY")
API_URL = "https://api.openai.com/v1/chat/completions"

def analyze_logs(logs):
    prompt = f"""
You are a Kubernetes expert.

Analyze the following pod logs:
{logs}

Provide:
1. Root cause
2. Fix suggestion
"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(API_URL, headers=headers, json=data)
    return response.json()["choices"][0]["message"]["content"]

if __name__ == "__main__":
    with open("sample_logs.txt") as f:
        logs = f.read()

    result = analyze_logs(logs)
    print("\n🔍 RCA + Fix:\n")
    print(result)
```

---

#### Step 3 — Slack Notification (`notifier.py`)

```python
import requests
import os

def send_slack(message):
    webhook = os.getenv("SLACK_WEBHOOK")
    data = {"text": message}
    requests.post(webhook, json=data)
```

**Use in `app.py`:**

```python
from notifier import send_slack

send_slack(result)
```

---

#### Step 4 — Requirements (`requirements.txt`)

```
requests
```

---

#### Step 5 — Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "app.py"]
```

---

#### Step 6 — Run the Project

**Local:**

```bash
export API_KEY=your_key
python app.py
```

**Docker:**

```bash
docker build -t k8s-ai-agent .
docker run -e API_KEY=your_key k8s-ai-agent
```

---

### ✅ Expected Output

```
Root Cause:
The container is failing due to missing environment variable DB_HOST.

Fix:
Update deployment.yaml to include DB_HOST as an environment variable
under the container spec.
```

---

### 💡 Enhancements to Level Up

**Use real Kubernetes logs:**

```bash
kubectl logs <pod-name> > sample_logs.txt
```

**Force structured JSON output** — update the prompt to return:

```json
{
  "root_cause": "",
  "fix": "",
  "severity": ""
}
```

**Multi-agent version with CrewAI:**
- Agent 1 → Log Analyzer
- Agent 2 → Fix Generator
- Agent 3 → Output Reviewer

**Production integrations:**
- Store logs and reports in S3
- Post to Slack or open a Jira ticket automatically
- Trigger from a CI/CD pipeline on pod failure

---

### ✅ End-of-Day Checklist

- [ ] Create `sample_logs.txt` with realistic pod failure entries
- [ ] Build and run `app.py` to generate an AI-powered RCA
- [ ] Dockerize the project and verify it runs correctly
- [ ] Add the Slack notifier and test with a webhook
- [ ] Implement structured JSON output from the prompt

---
---
