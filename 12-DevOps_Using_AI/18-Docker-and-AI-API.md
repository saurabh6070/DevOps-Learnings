# 📅 Day 18 — Docker + AI API

## 📅 Day 18 — Docker + AI API

### 🎯 Goal for Day 18

Package a Python AI application into a Docker container, making it portable, reproducible, and deployment-ready.

---

### 🔧 Step-by-Step Build

#### Step 1 — Python AI App (`app.py`)

```python
import requests
import os

API_URL = "https://api.openai.com/v1/chat/completions"
API_KEY = os.getenv("API_KEY")

def ask_ai(prompt):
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
    user_input = input("Ask AI: ")
    answer = ask_ai(user_input)
    print("\nAI Response:\n", answer)
```

---

#### Step 2 — Requirements File (`requirements.txt`)

```
requests
```

---

#### Step 3 — Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app.py .

CMD ["python", "app.py"]
```

---

#### Step 4 — Build and Run

```bash
# Build the image
docker build -t ai-app .

# Run the container
docker run -it -e API_KEY=your_key_here ai-app
```

---

### 🧪 Practice Tasks

**Task 1 — Compare local vs containerized behavior:**
1. Run `app.py` locally with `python app.py`
2. Run the same app inside Docker
3. Verify identical behavior

**Task 2 — Extend the app:**
- Accept prompt as a CLI argument instead of interactive input
- Or expose a REST endpoint using Flask/FastAPI

---

### 🔐 Security Best Practice

Never hardcode API keys. Pass them at runtime:

```bash
docker run -it -e API_KEY=your_key ai-app
```

Or use a `.env` file:

```bash
docker run -it --env-file .env ai-app
```

---

### 💡 Pro Tips

- Use `.env` files for local development, secrets managers for production
- Add logging to `stdout` so Docker can capture it with `docker logs`
- For production, replace `CMD ["python", "app.py"]` with a Flask/FastAPI server

---

### ✅ End-of-Day Checklist

- [ ] Build a working Python AI app that reads `API_KEY` from environment
- [ ] Write a clean Dockerfile following best practices
- [ ] Build and run the Docker image successfully
- [ ] Pass API key at runtime via `-e` flag — never hardcoded
- [ ] Test the containerized app with 3 different DevOps prompts

---
---
