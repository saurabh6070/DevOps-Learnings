# 📅 Day 10 — Ollama + Docker (Containerized AI)

## 📅 Day 10 — Ollama + Docker (Containerized AI)

### 🎯 Goal for Day 10

Run Ollama inside a Docker container and expose it as a portable, reproducible local AI API service.

---

### 🐳 Step-by-Step Guide

#### Step 1 — Pull the Ollama Docker Image

```bash
docker pull ollama/ollama
```

---

#### Step 2 — Run the Ollama Container

```bash
docker run -d \
  --name ollama \
  -p 11434:11434 \
  -v ollama_data:/root/.ollama \
  ollama/ollama
```

**What this does:**
- Runs Ollama as a background container
- Exposes the API on `localhost:11434`
- Persists downloaded models via a Docker volume

---

#### Step 3 — Download a Model Inside the Container

```bash
docker exec -it ollama ollama pull llama3
```

---

#### Step 4 — Test the Local API

```bash
curl http://localhost:11434/api/generate -d '{
  "model": "llama3",
  "prompt": "Explain a CI/CD pipeline",
  "stream": false
}'
```

> ✅ A valid JSON response confirms your containerized AI is running correctly.

---

#### Step 5 — Interactive Mode (Optional)

```bash
docker exec -it ollama ollama run llama3
```

---

#### Step 6 — Use in a CI/CD Pipeline

**Example GitHub Actions step:**

```yaml
- name: Query Local AI
  run: |
    curl http://localhost:11434/api/generate -d '{
      "model": "llama3",
      "prompt": "Generate a Dockerfile for a Python app",
      "stream": false
    }'
```

---

#### Step 7 — Docker Compose Setup (Recommended for Teams)

**`docker-compose.yml`:**

```yaml
version: '3'
services:
  ollama:
    image: ollama/ollama
    container_name: ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    restart: unless-stopped

volumes:
  ollama_data:
```

**Start:**

```bash
docker-compose up -d
```

---

## Step 8 — 🧠 Pro Tip — Try llama3.2:1b incase if VM is having less resources ( 80 GB Storage, 4 GB RAM )

### Step 8.1 : Installing Docker

```yaml
sudo su
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl status docker
```

### Step 8.2 : Docker Container with llama3.2:1b

```yaml
docker pull ollama/ollama

docker run -d --name ollama -p 11434:11434 -v ollama_data:/root/.ollama ollama/ollama

docker exec ollama ollama run llama3.2:1b

curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2:1b",
  "prompt": "Explain a CI/CD pipeline",
  "stream": false
}'
```

### Step 8.3 : Docker Container with llama3.2:1b

#### Use Docker-Compose file from above and run following commands for testing :-

```yaml
docker-compose up -d
docker ps -a

## This command means, container(name-ollama) which is running because of above command of docker compose
## in that container, we are running command - ollama pull llama3.2:1b


docker exec -it ollama ollama pull llama3.2:1b

docker ps -a

curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2:1b",
  "prompt": "Explain a CI/CD pipeline",
  "stream": false
}'

```

---
---


### 🏗️ Architecture Overview

```
┌──────────────────────────┐
│   DevOps Pipeline        │
│   (CI/CD / Scripts)      │
└──────────┬───────────────┘
           │  HTTP API (port 11434)
           ▼
┌──────────────────────────┐
│   Ollama Docker Container │
│   Local Model (Llama3)   │
└──────────────────────────┘
```

---

### ⚠️ Tips

- Allocate sufficient memory — models typically require 4–8 GB RAM
- Use a lighter model on constrained systems: `ollama pull mistral`
- Monitor container logs: `docker logs ollama`

---

### ✅ End-of-Day Checklist

- [ ] Run Ollama as a Docker container
- [ ] Successfully query the containerized AI via `curl`
- [ ] Set up the Docker Compose file and bring it up
- [ ] Understand how to integrate the API into a CI/CD step

---
---
