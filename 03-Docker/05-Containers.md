# 📦 Docker Containers

## 1. 📦 Docker Containers

A **container** is a **running instance of a Docker image**. You can have many containers from the same image.

### 1.1 Container Lifecycle

```
Created → Running → Paused → Running → Stopped → Removed
                     ↑                   ↑
              docker pause          docker stop
```

### 1.2 Container Commands

```bash
# Run a container:
docker run nginx                              # Runs in foreground
docker run -d nginx                           # Detached (background)
docker run -d -p 8080:80 nginx               # Map host:container port
docker run -d --name webserver nginx         # Named container
docker run -it ubuntu bash                   # Interactive terminal
docker run --rm ubuntu echo "hello"          # Auto-remove after exit

# Run with environment variables:
docker run -d -e DB_HOST=localhost -e DB_PORT=5432 myapp

# Run with resource limits:
docker run -d --memory="512m" --cpus="0.5" nginx

# List containers:
docker ps                    # Running containers
docker ps -a                 # All containers (including stopped)

# Stop / Start / Restart:
docker stop webserver
docker start webserver
docker restart webserver

# Pause / Unpause:
docker pause webserver
docker unpause webserver

# Remove container:
docker rm webserver           # Must be stopped first
docker rm -f webserver        # Force remove (even if running)

# Remove all stopped containers:
docker container prune

# Execute command in running container:
docker exec -it webserver bash         # Open shell
docker exec webserver cat /etc/nginx/nginx.conf

# View container logs:
docker logs webserver
docker logs -f webserver               # Follow (tail) logs
docker logs --tail 100 webserver       # Last 100 lines

# View container resource usage:
docker stats
docker stats webserver

# Inspect container:
docker inspect webserver

# Copy files between host and container:
docker cp webserver:/etc/nginx/nginx.conf ./nginx.conf   # From container
docker cp ./index.html webserver:/var/www/html/          # To container

# View running processes inside container:
docker top webserver

# View port mappings:
docker port webserver
```

### 1.3 Port Mapping

```bash
# -p <host_port>:<container_port>
docker run -d -p 8080:80 nginx     # Access nginx via localhost:8080

# Map all ports automatically:
docker run -d -P nginx             # Docker assigns random host ports

# Map to specific host IP:
docker run -d -p 127.0.0.1:8080:80 nginx   # Only accessible from localhost
```

### 1.4 Container States Explained

| State | Description |
|-------|-------------|
| `created` | Container created but not started |
| `running` | Container is actively running |
| `paused` | Container processes are paused (frozen in memory) |
| `stopped` | Container has exited (filesystem preserved) |
| `dead` | Container failed to stop properly |
| `restarting` | Container is being restarted |

### 1.5 🧠 Containers ARE OS-Level Processes — Proof

This is a fundamental concept: **a Docker container is simply an isolated Linux process running on the host**.

```bash
# Step 1: Run an nginx container in the background
docker run -d nginx

# Step 2: Check running containers
docker ps
# Output: container ID, image=nginx, STATUS=Up ...

# Step 3: Check the same process from Linux's perspective on the HOST
ps -aux
ps -aux | grep -i nginx
# Output: shows nginx master and worker processes running on the host OS!

# Step 4: Kill the nginx process directly using its Linux PID (requires root)
sudo su -
ps -aux | grep nginx
kill -9 <pid>

# Step 5: Check Docker again
docker ps
# ❌ Container is GONE — because the underlying OS process was killed!
```

> ✅ **This proves that containers are OS-level processes. They behave like lightweight standalone environments thanks to Linux Namespaces (isolation) and cgroups (resource limits) — but to the kernel, they are just processes.**

### 1.6 🔄 Complete Container Lifecycle — Practical Walkthrough

```bash
# Best practice: run as root for Docker operations
sudo su -

# 1. Start a new nginx container (detached/background):
docker run -d nginx

# 2. List running containers (Docker processes):
docker ps

# 3. Force-stop a container immediately:
docker kill <CONTAINER_ID>

# 4. Container is stopped but NOT removed — still in docker ps -a:
docker ps -a

# Show last N containers (e.g., last 5):
docker ps -n 5

# 5. Restart a stopped container:
docker start <CONTAINER_ID>

# 6. Confirm it's running again:
docker ps

# 7. Enter the container shell interactively:
docker exec -it <CONTAINER_ID> bash

# Inside the container — install tools:
apt update -y && apt install -y vim python3

# Write and run a Python script inside the container:
vim hello.py        # Add: print("Hello World")
python3 hello.py    # Output: Hello World

# Detach WITHOUT stopping the container:  Ctrl + P + Q
# Exit and stop container:                exit  or  Ctrl + D
```

### 1.6a 🗑️ Stop and Delete Commands — Full Reference

```bash
docker ps                         # Show running containers (processes)
docker ps -a                      # Show ALL containers including stopped
docker ps -n 5                    # Show last 5 containers

docker stop <CONTAINER_NAME>      # Gracefully stop a container
docker rm   <CONTAINER_NAME>      # Delete stopped container (removes context)
docker rm -f <CONTAINER_NAME>     # Force: STOP + DELETE in one command (running container)

docker images                     # List all local Docker images
docker rmi <IMAGE_ID>             # Remove an image from local storage
```

> 💡 **`docker rm -f`** is the same as `docker stop` followed by `docker rm` — it stops and deletes a running container in a single command.

> 🔑 **Important:** Any command starting with `docker` runs **on the Host only** (outside the container). Commands inside a container are run after `docker exec -it <id> bash` or `docker attach`.

### 1.6b 🔄 Re-Run a Previously Removed Container's Image

If a container was removed with `docker rm`, its **image still exists**. You can re-create a fresh container from that image:

```bash
# List available images:
docker images

# Run a fresh container from the image (same environment):
docker run -it <IMAGE_NAME> bash

# Example:
docker run -it myapp-backup:v1 bash
ls    # ← same files/environment as before!
```

> 📝 The container is gone, but the **image** (snapshot) persists until you run `docker rmi`.

### 1.7 💾 `docker commit` — Save Container State as Image (Backup)

When you make changes inside a container (install packages, edit configs, write code), those changes live only in the running container and are **lost when the container is removed**. `docker commit` saves the container's current state as a **new Docker image** — a portable, shareable backup.

```bash
# Commit the container — creates a new image from it:
docker commit <CONTAINER_NAME_OR_ID>
# Output: sha256:abc123def456...  (the new image ID)

# View the new image:
docker images

# Give the image a meaningful name and tag:
docker tag <IMAGE_ID> myapp-backup:v1

# Or commit with name directly in one step:
docker commit <CONTAINER_ID> myapp-backup:v1

# Run the saved image anytime (same environment restored):
docker run -it myapp-backup:v1 bash
ls    # ← you'll see the same files you created inside the container
```

**The image stores the changes as additional layers on top of the base image:**

```bash
# Inspect layers of a committed image:
docker inspect myapp-backup:v1
# Scroll to "Layers" at the bottom →
# You'll see the base image layers + your new layer on top

# View layer history:
docker history myapp-backup:v1
```

> 💡 **What gets committed:** All filesystem changes (installed packages, new/edited files). The image stores a **diff** — only your changes, not the entire base image again.

> ⚠️ **Sharing images:** The committed image can be pushed to Docker Hub and shared with anyone. It contains your changes layered on top of the base image.

> ✅ **Best practice:** Use `docker commit` for quick backups and exploration. For reproducible production builds, always encode changes in a `Dockerfile` instead.

### 1.8 🏷️ `docker rename` — Rename a Container

```bash
# Rename an existing container:
docker rename <OLD_NAME> <NEW_NAME>

# Example:
docker rename festive_newton mywebserver
docker ps   # Now shows 'mywebserver'
```

> 📝 Renaming a container does **not** affect images previously committed from it, and doesn't interrupt the running process.

### 1.9 📋 `docker attach` — Attach to a Running Container

```bash
# Attach your terminal to a running container's STDIN/STDOUT:
docker attach <CONTAINER_NAME_OR_ID>

# ⚠️ IMPORTANT: Pressing Ctrl+C will STOP the container!
# To safely DETACH without stopping: Ctrl + P + Q
```

> 💡 Prefer `docker exec -it <container> bash` over `attach` — it opens a **new** shell session and exiting it won't stop the container.

### 1.10 📜 `docker history` — View Command History

```bash
# View the layer history of an image (commands run during build):
docker history nginx
docker history myapp-backup:v1

# Output shows each layer: size, created date, and the command that created it
```

> 📝 `docker history` shows the **image build history**, not the commands run inside the container.

### 1.11 🧹 System-Wide Cleanup

```bash
# Stop a specific container:
docker stop <CONTAINER_ID>

# Remove a stopped container:
docker rm <CONTAINER_ID>

# Force-remove a running container (stop + remove in one):
docker rm -f <CONTAINER_ID>

# Remove all stopped containers:
docker container prune

# Nuclear option — clean EVERYTHING unused
# (stopped containers, dangling images, unused networks, build cache):
docker system prune

# Include ALL unused images (not just dangling):
docker system prune --all

# Check disk usage before cleaning:
docker system df
docker system df -v      # Verbose breakdown per image/container/volume
```

---

## 🐳 Common Docker and Linux Commands

### 📦 1. Docker Container Commands

```bash
docker ps
docker run -d nginx
docker ps      # 📝 Shows running Docker containers (processes)
```
<br>

### 🧠 2. Linux Process Commands

```bash
ps -aux
ps -aux | grep -i nginx
kill -9 <pid>  # 🔒 Terminate a process (requires root)
```

Then check:

```bash
docker ps      # ❌ The container is gone now.
```

✅ This proves that containers are OS-level processes,
but they behave like lightweight VMs or standalone environments.

<br>


### 🛠️ 3. Additional Docker Commands


```bash
docker ps -a                   # 📋 List all containers (including stopped)
docker stop <psId>            # 🛑 Stop a container
docker ps
docker ps -a
docker images                 # 🖼️ List all Docker images
docker rm <psId>              # 🗑️ Remove a container
docker ps -a
docker rmi <imgId>            # 🧼 Remove an image
```

<br>


### 🔁 4. Container Lifecycle Commands


```bash
docker run -d nginx           # 🚀 Start new nginx container (detached)
docker ps
docker kill <psId>           # ❌ Force stop container
docker ps -a
docker start <psId>          # 🔄 Restart a stopped container
docker ps
docker exec -it <psId> bash  # 🧭 Enter container shell (exit: Ctrl+p+q)
```

<br>


### 🧹 5. System Cleanup


```bash
docker system prune --all     # 🧼 Clean up unused containers, images, volumes
```

<br>


### 🏗️ 6. Docker Image Build Process


```bash
docker build -t hpsaurabh2022/samplewebimage .
```

🧱 Docker builds an image by creating temporary containers at each step in the Dockerfile.
You may see multiple image IDs during the build process.

<br>


### 📂 7. Docker Volumes


```bash
docker volume ls                      # 📋 List volumes
docker volume create myvol           # ➕ Create named volume
docker run -d --name conZ -v myvol:/app nginx
docker attach conZ                   # 🔌 Attach to container
# Inside container:
df -kh                               # 💽 Show disk space
```

<br>


🧼 8. Clean-Up Commands


```bash
docker ps
docker kill conZ
docker rm conZ
docker volume inspect myvol          # 🔍 Inspect volume details
```
<br>
