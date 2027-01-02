# 📅 Day 17 — Bash + curl + AI

## 📅 Day 17 — Bash + curl + AI

### 🎯 Goal for Day 17

Integrate AI directly into shell scripts — making it usable inside CI/CD pipelines without any Python dependency.

---

### 🏗️ Architecture

```
logs.txt → Bash Script → curl → AI API → jq parsed output → Alert / Report
```

---

### 🔧 Step-by-Step Build

#### Step 1 — Basic curl API Call

```bash
curl https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {"role": "user", "content": "Explain CI/CD"}
    ]
  }'
```

---

#### Step 2 — Read Logs in Bash

```bash
LOGS=$(cat logs.txt)
```

---

#### Step 3 — Full Log Analyzer Script (`analyze_logs.sh`)

```bash
#!/bin/bash

API_KEY=$OPENAI_API_KEY
LOGS=$(cat logs.txt)

PROMPT="Analyze these logs and summarize issues:

$LOGS"

RESPONSE=$(curl -s https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{
    \"model\": \"gpt-4o-mini\",
    \"messages\": [
      {\"role\": \"user\", \"content\": \"$PROMPT\"}
    ],
    \"max_tokens\": 200
  }")

echo "=== RAW RESPONSE ==="
echo "$RESPONSE"
```

---

#### Step 4 — Parse Output with `jq`

**Install jq:**

```bash
sudo apt install jq
```

**Extract the AI response:**

```bash
SUMMARY=$(echo "$RESPONSE" | jq -r '.choices[0].message.content')

echo "=== AI SUMMARY ==="
echo "$SUMMARY"
```

---

#### Step 5 — Request Structured JSON Output

```bash
PROMPT="Analyze logs and return JSON only:

{
  \"issues\": [],
  \"root_causes\": [],
  \"actions\": []
}

Logs:
$LOGS"
```

**Parse and pretty-print the JSON response:**

```bash
echo "$SUMMARY" | jq
```

---

#### Step 6 — Full Production Script

```bash
#!/bin/bash

set -e

LOG_FILE="logs.txt"
API_KEY=$OPENAI_API_KEY
LOGS=$(cat "$LOG_FILE")

PROMPT="Analyze logs and return JSON only:

{
  \"issues\": [],
  \"root_causes\": [],
  \"actions\": []
}

Logs:
$LOGS"

RESPONSE=$(curl -s https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{
    \"model\": \"gpt-4o-mini\",
    \"messages\": [
      {\"role\": \"user\", \"content\": \"$PROMPT\"}
    ],
    \"temperature\": 0
  }")

SUMMARY=$(echo "$RESPONSE" | jq -r '.choices[0].message.content')

echo "=== AI OUTPUT ==="
echo "$SUMMARY"
```

---

#### Step 7 — GitHub Actions Integration

```yaml
name: AI Log Analyzer

on: [push]

jobs:
  analyze:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout
        uses: actions/checkout@v3

      - name: Install jq
        run: sudo apt-get install -y jq

      - name: Run AI Log Analysis
        run: |
          chmod +x analyze_logs.sh
          ./analyze_logs.sh
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

---

#### Step 8 — Add Alert Logic

```bash
if echo "$SUMMARY" | grep -iq "critical"; then
    echo "🚨 CRITICAL ISSUE DETECTED — failing pipeline"
    exit 1
fi
```

---

### ⚠️ Common Pitfalls

| Problem | Fix |
|---|---|
| Unescaped quotes in prompt | Use `\"` inside JSON strings |
| Large logs exceed token limit | Truncate input: `LOGS=$(tail -n 100 logs.txt)` |

---

### ✅ End-of-Day Checklist

- [ ] Make a successful `curl` API call from the terminal
- [ ] Read log file content into a bash variable and send it to AI
- [ ] Parse the AI response using `jq`
- [ ] Run the full production script end-to-end
- [ ] Integrate the script as a GitHub Actions step

---
---
