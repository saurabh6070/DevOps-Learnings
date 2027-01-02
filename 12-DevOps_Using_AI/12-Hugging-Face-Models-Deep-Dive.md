# 📅 Day 12 — Hugging Face Models Deep Dive

## 📅 Day 12 — Hugging Face Models Deep Dive

### 🎯 Goal for Day 12

Understand Hugging Face model types, choose the right model for DevOps tasks, and run models locally.

---

### 🧠 Learn

#### 1️⃣ What Is Hugging Face?

Hugging Face is a platform for pretrained AI models, datasets, and ML tooling.

- Model hub: [https://huggingface.co/models](https://huggingface.co/models)
- 100k+ open-source models available
- Python `transformers` library for local usage

---

#### 2️⃣ Model Types

**🔹 Base Models**
- Raw pretrained LLMs, not optimized for following instructions
- Best for custom ML training and fine-tuning
- Examples: `bert`, `gpt2`

**🔹 Instruction Models**
- Fine-tuned to follow task-style prompts directly
- Best for DevOps automation (YAML, scripts, configs)
- Examples: `mistral-instruct`, `llama3-instruct`

**🔹 Chat Models**
- Designed for multi-turn conversation with context retention
- Best for interactive assistants and chatbots
- Examples: `llama3-chat`, `zephyr`

**⚖️ Quick Comparison:**

| Type | Best For | Example Use |
|---|---|---|
| Base | ML training / fine-tuning | Build your own model |
| Instruction | Tasks and automation | YAML generation, scripts |
| Chat | Conversational workflows | Internal chatbots |

---

#### 3️⃣ Running Models Locally

**Option 1 — Basic `transformers` pipeline:**

```bash
pip install transformers torch
```

```python
from transformers import pipeline

generator = pipeline("text-generation", model="gpt2")
print(generator("Explain Kubernetes", max_length=50))
```

**Option 2 — Instruction model:**

```python
from transformers import pipeline

pipe = pipeline("text-generation", model="mistralai/Mistral-7B-Instruct")
print(pipe("Write a Dockerfile for a Python Flask app"))
```

**Option 3 — Lightweight (recommended for DevOps):**

```bash
ollama run mistral
```

> For most DevOps tasks, Ollama with a quantized model is faster and simpler than raw `transformers`.

---

#### 4️⃣ Model Selection Strategy

**By task type:**

| Task | Model Type |
|---|---|
| YAML / Infra generation | Instruction model |
| Chat UI or assistant | Chat model |
| Custom ML pipeline | Base model |

**By available RAM:**

| RAM | Suitable Model Size |
|---|---|
| 8 GB | 3B – 7B parameters |
| 16 GB | 7B – 13B parameters |
| 32 GB+ | 13B+ parameters |

**Popular models to try:**

| Category | Models |
|---|---|
| Lightweight | `phi-2`, `mistral-7b` |
| Balanced | `llama3-8b` |
| Advanced | `mixtral`, `llama3-70b` |

---

### ✅ End-of-Day Checklist

- [ ] Navigate Hugging Face and find 3 DevOps-relevant models
- [ ] Run a basic `text-generation` pipeline locally
- [ ] Understand the difference between base, instruction, and chat models
- [ ] Select an appropriate model for a given task and RAM budget

---
---
