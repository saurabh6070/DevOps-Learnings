# 📅 Day 16 — Python + AI API

## 📅 Day 16 — Python + AI API

### 🎯 Goal for Day 16

Build Python automation that calls an AI API, parses structured JSON output, and integrates into real DevOps workflows.

---

### 🏗️ Architecture

```
Python Script → AI API → JSON Response → Parsed Output → Automation Logic
```

---

### 🔧 Step-by-Step Build

#### Step 1 — Basic API Client (`ai_client.py`)

```python
import requests
import os

API_KEY = os.getenv("OPENAI_API_KEY")
URL = "https://api.openai.com/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def ask_ai(prompt):
    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are a DevOps assistant"},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 200
    }
    response = requests.post(URL, headers=headers, json=data)
    return response.json()

if __name__ == "__main__":
    result = ask_ai("Analyze this error: Kubernetes pod crash loop")
    print(result)
```

---

#### Step 2 — Clean Response Parsing

```python
def get_clean_output(response_json):
    return response_json["choices"][0]["message"]["content"]

if __name__ == "__main__":
    result = ask_ai("Why does CPU spike in containers?")
    answer = get_clean_output(result)
    print("\n=== AI RESPONSE ===\n")
    print(answer)
```

---

#### Step 3 — Force Structured JSON Output

**Prompt:**

```
Analyze this log error and return JSON only:

{
  "issue": "...",
  "cause": "...",
  "solution": "..."
}

Error: disk space full
```

**Parse the response:**

```python
import json

def parse_structured_output(text):
    try:
        return json.loads(text)
    except Exception:
        return {"error": "Invalid JSON", "raw": text}
```

---

#### Step 4 — Full Working Example

```python
import requests
import os
import json

API_KEY = os.getenv("OPENAI_API_KEY")

def ask_ai(prompt):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }
    response = requests.post(url, headers=headers, json=data)
    return response.json()

def extract_json(response):
    text = response["choices"][0]["message"]["content"]
    try:
        return json.loads(text)
    except Exception:
        return {"fallback": text}

# Run
prompt = """
Analyze and return JSON only:

{
  "issue": "",
  "cause": "",
  "solution": ""
}

Error: service unavailable 503
"""

result = ask_ai(prompt)
parsed = extract_json(result)

print("\n=== PARSED OUTPUT ===\n")
print(parsed)
```

---

#### Step 5 — Add Automation Logic

**Trigger an alert based on parsed output:**

```python
if "disk" in parsed.get("issue", "").lower():
    print("⚠️ CRITICAL: Disk issue detected!")
```

**Save output to file:**

```python
with open("report.json", "w") as f:
    json.dump(parsed, f, indent=2)
```

---

#### Step 6 — Production Error Handling

```python
try:
    response = ask_ai(prompt)
    if "choices" not in response:
        raise ValueError("Unexpected API response structure")
except Exception as e:
    print("API call failed:", e)
```

---

### 💡 Real DevOps Use Cases

With this pattern you can now automate:
- Log analysis (upgrade from Day 14's local model project)
- CI/CD failure explanation
- Incident summarization
- Alert classification
- Automated ticket generation

---

### ✅ End-of-Day Checklist

- [ ] Build a working `ask_ai()` function with clean response extraction
- [ ] Force structured JSON output from an AI prompt
- [ ] Parse and act on the structured response programmatically
- [ ] Add error handling for failed or malformed API responses
- [ ] Save AI output to a JSON report file

---
---
