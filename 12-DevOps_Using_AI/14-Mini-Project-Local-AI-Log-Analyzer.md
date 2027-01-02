# 📅 Day 14 — Mini Project: Local AI Log Analyzer

## 📅 Day 14 — Mini Project: Local AI Log Analyzer

### 🎯 Goal for Day 14

Build a working AI-powered DevOps tool that reads a log file and returns an AI-generated issue summary using a local LLM — no API cost, no external services.

---

### 🏗️ Project Architecture

```
logs.txt  →  Python Script  →  Ollama (Local LLM)  →  Summary Output
```

---

### 📁 Project Structure

```
.
├── analyzer.py
├── logs.txt
├── requirements.txt
└── Dockerfile
```

---

### 🔧 Step-by-Step Build

#### Step 1 — Create Sample Logs (`logs.txt`)

```
2026-05-20 10:12:23 ERROR Failed to connect to database
2026-05-20 10:12:25 INFO  Retrying connection...
2026-05-20 10:12:30 ERROR Connection timeout
2026-05-20 10:13:00 WARN  High memory usage detected
2026-05-20 10:14:10 ERROR Service crashed unexpectedly
```

---

#### Step 2 — Design the Prompt

```
Analyze the following system logs and provide:
1. Key issues identified
2. Possible root causes
3. Recommended remediation actions

Logs:
{logs}
```

---

#### Step 3 — Python Script (`analyzer.py`)

```python
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3"

def read_logs(file_path):
    with open(file_path, "r") as f:
        return f.read()

def generate_summary(logs):
    prompt = f"""
Analyze the following logs and provide:
1. Key issues
2. Root causes
3. Fix suggestions

Logs:
{logs}
"""
    response = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    })
    return response.json()["response"]

if __name__ == "__main__":
    logs = read_logs("logs.txt")
    summary = generate_summary(logs)
    print("\n===== AI LOG SUMMARY =====\n")
    print(summary)
```

---

#### Step 4 — Run Locally

Start Ollama:

```bash
ollama run llama3
```

Run the analyzer:

```bash
python analyzer.py
```

**✅ Expected Output:**

```
Key Issues:
- Database connection failure
- Service crash
- High memory usage

Root Causes:
- Database unreachable or misconfigured
- Resource exhaustion leading to crash
- Timeout values too low

Recommended Actions:
- Verify DB credentials and network connectivity
- Increase connection timeout limits
- Set up memory usage alerting
```

---

### 📦 Dockerize the Project

**`requirements.txt`:**

```
requests
```

**`Dockerfile`:**

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
CMD ["python", "analyzer.py"]
```

**Build and run:**

```bash
docker build -t log-analyzer .
docker run --network=host log-analyzer
```

> `--network=host` allows the container to reach Ollama running on the host machine.

---

### 💡 Improvements to Level Up

**1. Add CLI input:**

```bash
python analyzer.py logs.txt
```

**2. Multi-model comparison — run against `llama3`, `mistral`, and `phi3` and compare summaries**

**3. Force structured JSON output — update the prompt:**

```
Return output in this JSON format only:
{
  "issues": [],
  "root_causes": [],
  "actions": []
}
```

**4. Streamlit dashboard (optional)** — upload logs, display AI analysis, visualize severity

**5. CI/CD integration** — run the analyzer automatically on pipeline failure logs and alert on critical findings

---

### ✅ End-of-Day Checklist

- [ ] Create `logs.txt` with sample log entries
- [ ] Write and run `analyzer.py` successfully against a local Ollama model
- [ ] Verify the AI-generated summary is accurate and structured
- [ ] Dockerize the project and run it as a container
- [ ] Try at least one improvement: JSON output, CLI args, or multi-model comparison

---
---
