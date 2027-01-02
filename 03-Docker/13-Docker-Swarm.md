# 🌊 Docker Swarm

## 1. 🌊 Docker Swarm

**Docker Swarm** is Docker's built-in container orchestration tool for managing a cluster of Docker nodes.

> 💡 For large-scale production, **Kubernetes** is generally preferred. Swarm is simpler and good for smaller teams or existing Docker setups.

### 1.1 Swarm Architecture

```
┌─────────────────────────────────────────┐
│           Docker Swarm Cluster           │
│                                         │
│  ┌──────────┐  ┌──────────┐            │
│  │ Manager  │  │ Manager  │  ← Raft    │
│  │ Node 1   │  │ Node 2   │    Consensus
│  └────┬─────┘  └──────────┘            │
│       │ Schedules tasks                  │
│  ┌────▼─────┐  ┌──────────┐            │
│  │ Worker   │  │ Worker   │            │
│  │ Node 1   │  │ Node 2   │            │
│  └──────────┘  └──────────┘            │
└─────────────────────────────────────────┘
```

### 1.2 Swarm Commands

```bash
# Initialize a swarm (on manager node):
docker swarm init --advertise-addr <MANAGER-IP>

# Get join token for workers:
docker swarm join-token worker

# Join as a worker (run on worker nodes):
docker swarm join --token <TOKEN> <MANAGER-IP>:2377

# List nodes:
docker node ls

# Deploy a stack:
docker stack deploy -c docker-compose.yml myapp

# List services:
docker service ls

# Scale a service:
docker service scale myapp_web=5

# Rolling update:
docker service update --image myapp:2.0 myapp_web

# Leave the swarm:
docker swarm leave
```

---
