# 📅 Day 9 — Ollama Hands-On

## 📅 Day 9 — Ollama Hands-On

### 🎯 Goal for Day 9

Go deeper with Ollama — run models interactively, via CLI, via HTTP API, and understand how to integrate local AI into DevOps workflows.

---

### 🔧 Step-by-Step Guide

#### Step 1 — Install Ollama

```bash
# Linux / Mac
curl -fsSL https://ollama.com/install.sh | sh

# Verify installation
ollama --version
```

---

#### Step 2 — Pull a Model

```bash
ollama pull llama3
```

> This downloads the model locally — AI runs fully offline from this point.

---

#### Step 3 — Run Model Interactively

```bash
ollama run llama3
```

**Try these prompts inside the interactive session:**

```
Explain DevOps in simple terms
Write a Dockerfile for a Node.js app
Generate a CI/CD pipeline YAML for GitHub Actions
```

---

#### Step 4 — One-Shot CLI Prompt

```bash
ollama run llama3 "Write a Kubernetes deployment YAML"
```

---

#### Step 5 — Pipe Input from Script

```bash
echo "Generate Terraform config for an AWS EC2 instance" | ollama run llama3
```

---

#### Step 6 — Use the HTTP API

Ollama exposes a local REST API at `http://localhost:11434`.

```bash
curl http://localhost:11434/api/generate -d '{
  "model": "llama3",
  "prompt": "Write a GitHub Actions workflow for CI",
  "stream": false
}'
```

> This is how you integrate local AI with CI/CD pipelines, automation scripts, and internal tools.

---

#### Step 7 — Compare Ollama vs ChatGPT

| Feature | Ollama (Local) | ChatGPT (Cloud) |
|---|---|---|
| Internet required | ❌ Fully offline | ✅ Online |
| Data privacy | ✅ Stays local | ❌ Leaves your system |
| Response speed | ✅ Fast (no latency) | ✅ Fast API |
| Model capability | ⚠️ Smaller models | ✅ Stronger |
| Cost | ✅ Free | ❌ API usage cost |

---

### 🧠 Pro Tip — Try Multiple Models

```bash
ollama pull mistral
ollama run mistral
```

| Model | Characteristic | Requirements |
|---|---|---|
| `llama3` | Better reasoning, slightly slower | Min 80 GB Storage, 8 GB RAM |
| `mistral` | Faster and lightweight | Min 80 GB Storage, 8 GB RAM |

---

### 🧠 Pro Tip — Try llama3.2:1b incase if VM is having less resources ( 80 GB Storage, 4 GB RAM )

```bash
ollama pull llama3.2:1b
ollama run llama3.2:1b
ollama run llama3.2:1b "Write a Kubernetes deployment YAML"
echo "Generate Terraform config for an AWS EC2 instance" | ollama run llama3.2:1b

apt install net-tools

netstat -anp | grep 11434

curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2:1b",
  "prompt": "Write a GitHub Actions workflow for CI",
  "stream": false
}'
```


### ✅ End-of-Day Checklist

- [ ] Run `llama3` locally and test 3+ DevOps prompts
- [ ] Use the one-shot CLI prompt to generate a Kubernetes YAML
- [ ] Call the Ollama HTTP API from the terminal
- [ ] Pull `mistral` and compare its output to `llama3`

---
---
