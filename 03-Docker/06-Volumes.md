# 🗂️ Docker Volumes

## 1. 🗂️ Docker Volumes

Containers are **ephemeral** — data inside them is lost when the container is removed. **Volumes** provide **persistent storage** that survives container restarts and deletions.

### 1.1 Types of Storage in Docker

| Type | Description | Use Case |
|------|-------------|---------|
| 🗂️ **Volume** | Managed by Docker, stored in `/var/lib/docker/volumes/` | Databases, persistent app data |
| 📁 **Bind Mount** | Mount a host directory into the container | Development (live code editing) |
| 💾 **tmpfs Mount** | Stored in host memory only (not on disk) | Sensitive/temporary data |

```
Docker Volume:    /var/lib/docker/volumes/myvolume/_data ↔ /app/data (in container)
Bind Mount:       /home/user/project/ ↔ /app/ (in container)
tmpfs:            RAM ↔ /tmp/ (in container)
```

### 1.2 Volume Commands

```bash
# Create a named volume:
docker volume create mydata
docker volume create myvol

# List volumes:
docker volume ls

# Inspect a volume (shows mount path, driver, creation date):
docker volume inspect mydata
docker volume inspect myvol
# Output shows: Mountpoint → /var/lib/docker/volumes/myvol/_data

# Remove a volume:
docker volume rm mydata

# Remove all unused volumes:
docker volume prune
```

### 1.3 Using Volumes with Containers

```bash
# Named volume:
docker run -d -v mydata:/var/lib/mysql mysql:8.0

# Bind mount (host path):
docker run -d -v /home/user/app:/app myapp
docker run -d -v $(pwd):/app myapp         # Current directory

# Read-only bind mount:
docker run -d -v $(pwd)/config:/app/config:ro myapp

# tmpfs mount:
docker run -d --tmpfs /tmp myapp

# Multiple volumes:
docker run -d \
  -v mydata:/var/lib/mysql \
  -v myconfig:/etc/mysql/conf.d:ro \
  mysql:8.0
```

### 1.4 🔌 Practical Volume Workflow — Attach and Inspect

```bash
# Create a volume and attach it to a container:
docker volume create myvol
docker run -d --name conZ -v myvol:/app nginx

# Attach to the running container:
docker attach conZ
# Inside container:
df -kh             # 💽 Shows disk space — myvol is mounted at /app

# Detach safely (without stopping): Ctrl + P + Q

# Inspect the volume on the HOST:
docker volume inspect myvol
# Shows: Mountpoint → /var/lib/docker/volumes/myvol/_data
# You can also access this path directly on the host as root

# Cleanup:
docker kill conZ
docker rm conZ
docker volume inspect myvol   # Volume still exists even after container removal!
docker volume rm myvol        # Now explicitly remove the volume
```

> 💡 **Key insight:** Volumes persist **independently** of containers. Removing a container does **NOT** remove its associated named volume — you must explicitly run `docker volume rm` or `docker volume prune`.

### 1.5 Volume Backup and Restore

```bash
# Backup a volume:
docker run --rm -v mydata:/data -v $(pwd):/backup ubuntu \
  tar czf /backup/mydata_backup.tar.gz /data

# Restore a volume:
docker run --rm -v mydata:/data -v $(pwd):/backup ubuntu \
  tar xzf /backup/mydata_backup.tar.gz -C /
```

---
