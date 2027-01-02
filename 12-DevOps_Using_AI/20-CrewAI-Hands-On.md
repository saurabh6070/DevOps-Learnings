# 📅 Day 20 — CrewAI Hands-On

## 📅 Day 20 — CrewAI Hands-On

### 🎯 Goal for Day 20

Build your first AI agent using CrewAI, define roles and tasks, and run a working multi-agent workflow.

---

### 🔧 Step-by-Step Build

#### Step 1 — Install CrewAI

```bash
pip install crewai
```

---

#### Step 2 — Single Agent Example (`agent.py`)

```python
from crewai import Agent, Task, Crew

# Define the agent
devops_agent = Agent(
    role="DevOps Engineer",
    goal="Help automate deployment tasks",
    backstory="Expert in CI/CD, Docker, and Kubernetes"
)

# Define the task
task = Task(
    description="Write a Dockerfile for a Python Flask app",
    agent=devops_agent
)

# Assemble the crew and run
crew = Crew(
    agents=[devops_agent],
    tasks=[task]
)

result = crew.kickoff()
print(result)
```

---

#### Step 3 — Try Different Tasks

```python
Task(description="Generate a Kubernetes Deployment YAML for a Flask app")
```

```python
Task(description="Write a GitHub Actions CI pipeline for a Python project")
```

---

#### Step 4 — Add a Second Agent (Reviewer)

```python
reviewer = Agent(
    role="Code Reviewer",
    goal="Review DevOps configurations for correctness and best practices",
    backstory="Expert in Kubernetes, Docker security, and CI/CD quality"
)
```

---

#### Step 5 — Multi-Agent Workflow

```python
from crewai import Agent, Task, Crew

devops_agent = Agent(
    role="DevOps Engineer",
    goal="Generate deployment configurations",
    backstory="Expert in Docker and Kubernetes"
)

reviewer = Agent(
    role="Code Reviewer",
    goal="Review and improve DevOps configs",
    backstory="Expert in best practices and security"
)

task1 = Task(
    description="Write a Dockerfile for a Python Flask app",
    agent=devops_agent
)

task2 = Task(
    description="Review the Dockerfile for security and best practices",
    agent=reviewer
)

crew = Crew(
    agents=[devops_agent, reviewer],
    tasks=[task1, task2]
)

result = crew.kickoff()
print(result)
```

---

### 💡 Pro Tips

- Keep agent roles specific — vague roles produce vague outputs
- Write task descriptions as clear, action-oriented instructions
- Start with a single agent, then scale to multi-agent as needed
- The internal prompt CrewAI sends combines `role + goal + backstory + task`

---

### ✅ End-of-Day Checklist

- [ ] Install CrewAI and run the single-agent example
- [ ] Modify the task description and observe how output changes
- [ ] Create a second reviewer agent
- [ ] Build and run a two-agent workflow with sequential tasks

---
---
