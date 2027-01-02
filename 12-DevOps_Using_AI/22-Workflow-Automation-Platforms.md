# 📅 Day 22 — Workflow Automation Platforms

## 📅 Day 22 — Workflow Automation Platforms

### 🎯 Goal for Day 22

Understand event-driven workflow automation and build a pipeline that connects Kubernetes events, AI analysis, and Slack alerts using n8n.

---

### 🧠 Learn

#### 1️⃣ What Is Workflow Automation?

Workflow automation connects systems and services so that when event X occurs, action Y happens automatically — without manual intervention.

**DevOps example:**

```
Event: Kubernetes pod fails
→ Fetch pod logs
→ Send logs to AI for analysis
→ Post AI summary to Slack
```

---

#### 2️⃣ Tool Overview

**n8n (Recommended)**
- Open-source, self-hosted workflow automation
- Drag-and-drop visual builder
- Supports webhooks, schedules, and 350+ integrations
- Privacy-friendly (runs on your infra)

**Similar tools:** Zapier, Make (formerly Integromat) — cloud-based, lower DevOps flexibility

---

#### 3️⃣ Event Types

| Event Type | Example |
|---|---|
| GitHub Event | Code push to main branch |
| Kubernetes | Pod failure or OOMKilled |
| API Webhook | External service trigger |
| Schedule (Cron) | Nightly log analysis job |

---

### 🛠️ Hands-On: n8n

#### Step 1 — Run n8n with Docker

```bash
docker run -it --rm \
  -p 5678:5678 \
  n8nio/n8n
```

Open the UI at: `http://localhost:5678`

---

#### Step 2 — Build a DevOps Workflow

Create a workflow with these nodes in sequence:

1. **Trigger Node** — Webhook or cron schedule
2. **HTTP Request Node** — Fetch logs or external data
3. **Function Node** — Process or transform data
4. **Slack Node** — Send alert or summary

---

### 🧪 Practice Tasks

**Task 1 — Simple automation:**
```
Trigger: Manual webhook
→ Send prompt to AI API
→ Log the response
```

**Task 2 — DevOps incident workflow:**
```
Trigger: Simulated pod failure webhook
→ Read logs from file or API
→ Send to AI for analysis
→ Post summary to Slack channel
```

**Task 3 — CI/CD trigger:**
```
Trigger: GitHub push event
→ Build Docker image
→ Deploy to staging
→ Notify team on Slack
```

---

### 💡 Pro Tips

- Start with one trigger → one action before adding complexity
- Use webhooks for real-time event-driven workflows
- Combine n8n with AI agents for intelligent, autonomous pipelines
- Log every workflow execution for debugging

---

### ✅ End-of-Day Checklist

- [ ] Run n8n locally via Docker and access the UI
- [ ] Build a simple 2-node workflow (trigger → action)
- [ ] Create a 4-node DevOps workflow: trigger → logs → AI → Slack
- [ ] Test the workflow end-to-end with sample data

---
---
