# ✅ Docker Best Practices and Cheat Sheet

## 1. ✅ Docker Best Practices

### 1.1 Dockerfile Best Practices

| Practice | Why |
|----------|-----|
| ✅ Use official, minimal base images | Security, smaller size |
| ✅ Use specific image tags (not `latest`) | Reproducible builds |
| ✅ Combine `RUN` commands with `&&` | Fewer layers, smaller image |
| ✅ Put frequently changing layers LAST | Better layer caching |
| ✅ Use `.dockerignore` | Faster builds, smaller context |
| ✅ Use multi-stage builds | Tiny production images |
| ✅ Run as non-root user | Security |
| ✅ Use `HEALTHCHECK` | Container self-healing |
| ✅ Don't store secrets in Dockerfile | Security — they end up in image history |

```dockerfile
# ❌ Bad — separate RUN commands, root user, no .dockerignore:
RUN apt-get update
RUN apt-get install -y curl
RUN apt-get install -y vim

# ✅ Good — combined, cleaned up in same layer:
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*
```

### 1.2 Tagging Strategy

```bash
# ❌ Bad — only 'latest' tag:
docker build -t myapp:latest .

# ✅ Good — semantic versioning + git SHA:
docker build -t myapp:2.1.0 -t myapp:latest .
docker build -t myapp:${GIT_SHA} .
```

### 1.3 Production Checklist

| Item | Command / Action |
|------|-----------------|
| ✅ Set memory limits | `--memory="512m"` |
| ✅ Set CPU limits | `--cpus="0.5"` |
| ✅ Enable health checks | `HEALTHCHECK` in Dockerfile |
| ✅ Use restart policy | `--restart unless-stopped` |
| ✅ Limit log size | `--log-opt max-size=10m` |
| ✅ Use named volumes | Not anonymous volumes |
| ✅ Scan for vulnerabilities | `docker scout` / `trivy` |
| ✅ Use secrets management | Docker secrets / Vault |
| ✅ Monitor with `docker stats` | Set up alerts |
| ✅ Regular `docker system prune` | Prevent disk fill |

### 1.4 Cleaning Up Docker Resources

```bash
# Remove stopped containers:
docker container prune

# Remove unused images:
docker image prune
docker image prune -a         # All unused (not just dangling)

# Remove unused volumes:
docker volume prune

# Remove unused networks:
docker network prune

# Remove EVERYTHING unused (containers, images, networks, build cache):
docker system prune
docker system prune -a        # Include all unused images

# Check disk usage:
docker system df
docker system df -v           # Verbose breakdown
```

---

## 2. ⚡ Quick Reference Cheat Sheet

### 🏗️ Build

| Command | Description |
|---------|-------------|
| `docker build -t name:tag .` | Build image from Dockerfile |
| `docker build -f Dockerfile.prod .` | Use specific Dockerfile |
| `docker build --no-cache .` | Build without layer cache |
| `docker history image` | Show image layers |

### 🖼️ Images

| Command | Description |
|---------|-------------|
| `docker images` | List local images |
| `docker pull nginx` | Pull image from registry |
| `docker push user/image:tag` | Push image to registry |
| `docker tag src:tag dest:tag` | Tag an image |
| `docker rmi image` | Remove an image |
| `docker image prune -a` | Remove all unused images |
| `docker inspect image` | Show image details |

### 📦 Containers

| Command | Description |
|---------|-------------|
| `docker run -d -p 8080:80 nginx` | Run container (detached, port mapped) |
| `docker run -it ubuntu bash` | Run interactively |
| `docker run --rm image cmd` | Run and auto-remove |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers |
| `docker stop name` | Stop a container |
| `docker rm name` | Remove a container |
| `docker rm -f name` | Force remove |
| `docker exec -it name bash` | Shell into container |
| `docker logs -f name` | Follow container logs |
| `docker stats` | Live resource usage |
| `docker inspect name` | Container details |
| `docker cp name:/path ./local` | Copy from container |

### 🗂️ Volumes

| Command | Description |
|---------|-------------|
| `docker volume create name` | Create named volume |
| `docker volume ls` | List volumes |
| `docker volume rm name` | Remove volume |
| `docker volume prune` | Remove unused volumes |
| `-v name:/path` | Mount named volume |
| `-v $(pwd):/path` | Mount bind (current dir) |

### 🌐 Networking

| Command | Description |
|---------|-------------|
| `docker network ls` | List networks |
| `docker network create name` | Create network |
| `docker network inspect name` | Network details |
| `docker network connect net container` | Connect container |
| `docker network prune` | Remove unused networks |

### 🧩 Docker Compose

| Command | Description |
|---------|-------------|
| `docker compose up -d` | Start all services |
| `docker compose down` | Stop and remove services |
| `docker compose down -v` | Remove services + volumes |
| `docker compose ps` | List services |
| `docker compose logs -f` | Follow all logs |
| `docker compose exec svc bash` | Shell into service |
| `docker compose build` | Build/rebuild images |
| `docker compose pull` | Pull latest images |

### 🧹 System

| Command | Description |
|---------|-------------|
| `docker system df` | Check disk usage |
| `docker system prune` | Clean unused resources |
| `docker system prune -a` | Clean everything unused |

---

> 💡 **Key Insight:** Containers share the host OS kernel using **Namespaces** (isolation) and **cgroups** (resource limits) — that's what makes them lightweight compared to VMs.

> 🌟 **Golden Rule:** Build images small, run containers stateless, persist data in volumes, and never store secrets in images.

---

*📘 Made with ❤️ for DevOps engineers and developers learning Docker — from fundamentals to production-ready containerization.*
