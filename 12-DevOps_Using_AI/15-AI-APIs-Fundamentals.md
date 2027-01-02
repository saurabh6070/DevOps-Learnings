# 📅 Day 15 — AI APIs Fundamentals

## 📅 Day 15 — AI APIs Fundamentals

### 🎯 Goal for Day 15

Understand how cloud AI APIs work — tokens, cost, rate limits, and the standard request/response structure — so you can build and operate AI-powered systems responsibly.

---

### 🧠 Learn

#### 1️⃣ What Are AI APIs?

AI APIs let you send prompts and receive model responses over HTTP.

```
Your App → API Request → AI Model → Response
```

Standard endpoint (OpenAI-style):

```http
POST /v1/chat/completions
```

---

#### 2️⃣ Core Concepts

##### 🧩 A. Tokens

Tokens are the fundamental unit of cost and context in LLMs — small chunks of text, not full words.

| Text | Approximate Tokens |
|---|---|
| `"Hello"` | 1 |
| `"AI is powerful"` | ~4 |
| 1 paragraph | 50–150 |

> 💡 **Rough rule:** 1 token ≈ 4 characters, or 0.75 words.

**Why tokens matter:**
- Cost is calculated per token used
- Both input (your prompt) and output (model response) consume tokens

---

##### 💰 B. Cost Calculation

Example pricing (simplified):

| Type | Cost |
|---|---|
| Input tokens | $0.001 / 1K tokens |
| Output tokens | $0.002 / 1K tokens |

**Example calculation:**

```
Prompt:   500 input tokens
Response: 1000 output tokens
Total:    1500 tokens

Cost = (0.5 × $0.001) + (1 × $0.002) = $0.0025
```

> 💡 **Key Insight:** Long, verbose prompts are expensive at scale. Compress prompts and cache responses wherever possible.

---

##### 🚦 C. Rate Limits

APIs restrict usage to prevent overload. Common limits:

- **RPM** — Requests per minute
- **TPM** — Tokens per minute

Exceeding limits returns `HTTP 429 — Too Many Requests`.

**Handling rate limits gracefully:**

```python
import time

for i in range(10):
    try:
        call_api()
    except Exception:
        time.sleep(2)  # wait and retry
```

> 💡 **DevOps angle:** Design API clients with retries, queues, and exponential backoff from the start.

---

#### 3️⃣ OpenAI-Style API (Industry Standard Format)

Most modern AI providers follow this request format.

**Example request (Python):**

```python
import requests

url = "https://api.openai.com/v1/chat/completions"

headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}

data = {
    "model": "gpt-4o-mini",
    "messages": [
        {"role": "system", "content": "You are a helpful DevOps assistant"},
        {"role": "user", "content": "Explain CI/CD"}
    ],
    "max_tokens": 200
}

response = requests.post(url, headers=headers, json=data)
print(response.json())
```

**Key parameters:**

| Parameter | Purpose |
|---|---|
| `model` | Which model to use |
| `messages` | Full conversation history |
| `temperature` | Controls creativity (0 = deterministic) |
| `max_tokens` | Caps response length and cost |

---

#### 4️⃣ Response Structure

```json
{
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "CI/CD is..."
      }
    }
  ],
  "usage": {
    "prompt_tokens": 50,
    "completion_tokens": 120,
    "total_tokens": 170
  }
}
```

> ✅ Always log `usage.total_tokens` — it's your cost tracking signal.

---

#### 5️⃣ DevOps Best Practices

**Cost control:**
- Always set `max_tokens`
- Compress and trim prompts before sending
- Cache repeated responses

**Observability:**
- Log latency, token counts, and error rates per request

**Error handling:**

```python
if response.status_code != 200:
    print("Retry or fall back to a cheaper model")
```

**Fallback strategy:**

```python
try:
    call_gpt4()
except Exception:
    call_cheaper_model()
```

**Security:**
- Never hardcode API keys in source code
- Always use environment variables:

```bash
export OPENAI_API_KEY=your_key_here
```

---

#### 6️⃣ Local Model vs API — Key Trade-offs

| Factor | Local Model | API Model |
|---|---|---|
| Cost | Free (compute only) | Pay per token |
| Speed | Medium | Fast |
| Accuracy | Lower | Higher |
| Privacy | 100% local | External |

---

### 🧪 Mini Practice Task

Build a minimal API caller:

```python
def ask_ai(prompt):
    # send request to API
    # return response text
    pass
```

Then enhance it to:
- Log token usage per call
- Add retry on failure
- Limit `max_tokens` to control cost

---

### ✅ End-of-Day Checklist

- [ ] Understand what tokens are and how they affect cost
- [ ] Calculate the approximate cost of a sample API call
- [ ] Make a successful API call from Python
- [ ] Implement basic retry and error handling
- [ ] Store the API key securely via environment variable

---
---
