# 🖼️ Docker Images and Registries

## 1. 🖼️ Docker Images

A Docker **image** is a **read-only, immutable blueprint** used to create containers. It contains:
- Application code
- Runtime (Python, Node.js, Java, etc.)
- System libraries and dependencies
- Configuration files

### 1.1 Image Commands

```bash
# Pull an image from Docker Hub:
docker pull nginx
docker pull python:3.11-slim
docker pull ubuntu:22.04

# List local images:
docker images
docker image ls

# Build an image from Dockerfile:
docker build -t myapp:1.0 .
docker build -t myapp:latest -f Dockerfile.prod .

# Tag an image:
docker tag myapp:1.0 myrepo/myapp:1.0

# Push an image to registry:
docker push myrepo/myapp:1.0

# Remove an image:
docker rmi nginx
docker image rm myapp:1.0

# Remove all unused images:
docker image prune
docker image prune -a           # Remove ALL unused images

# Inspect image details:
docker inspect nginx
docker image inspect python:3.11

# Show image layers:
docker history nginx

# Save image to tar file:
docker save -o myapp.tar myapp:1.0

# Load image from tar file:
docker load -i myapp.tar
```

### 1.2 Image Naming Convention

```
[registry/][username/]image-name[:tag]

Examples:
nginx                          ← Official image, latest tag
nginx:1.25                     ← Specific version
python:3.11-slim               ← Slim variant
ubuntu:22.04
myuser/myapp:v1.0              ← User image on Docker Hub
gcr.io/myproject/myapp:prod    ← Google Container Registry
123456789.dkr.ecr.us-east-1.amazonaws.com/myapp:latest  ← AWS ECR
```

### 1.3 Official Image Variants

| Variant | Description | Size |
|---------|-------------|------|
| `ubuntu` / `debian` | Full OS base | ~70–100 MB |
| `slim` | Minimal packages removed | ~50–70 MB |
| `alpine` | Ultra-minimal Linux (musl libc) | ~5 MB |
| `scratch` | Empty base — for static binaries | 0 MB |
| `distroless` | No shell, no package manager — just runtime | ~20 MB |

> ✅ **Use `alpine` or `slim` variants** in production to minimize image size and attack surface.

---

## 2. 🗃️ Docker Registry & Docker Hub

A **Docker Registry** is a storage and distribution system for Docker images.

### 2.1 Docker Hub — Full Push Walkthrough

🔗 https://hub.docker.com — The default public registry.

**Setup (one-time):**
1. Sign up at https://hub.docker.com using your email
2. Confirm your email address
3. Choose a unique Docker ID (username) — **must be all lowercase**
4. ⚠️ Do **not** download Docker Desktop — use CLI only

**Image naming rule for Docker Hub:**

```
ImageName format:  username/image-name:tag
                   ↑ must be lowercase   ↑ also lowercase
```

```bash
# Login to Docker Hub from terminal:
docker login
# Prompts for username and password

# Tag your local image with the correct Docker Hub format:
docker tag <IMAGE_ID> yourusername/myapp:v1
# Example:
docker tag abc123def456 hpsaurabh2022/samplewebimage:latest

# Push the image to Docker Hub:
docker push hpsaurabh2022/samplewebimage:latest

# View the pushed image at: hub.docker.com/r/hpsaurabh2022/samplewebimage

# Pull the image (public repo — no login needed):
docker pull hpsaurabh2022/samplewebimage:latest

# Pull from private repo (login required first):
docker login
docker pull hpsaurabh2022/private-repo:latest

# Run someone else's public image:
docker run -it hpsaurabh2022/samplewebimage bash

# Logout:
docker logout
```

> ⚠️ **NEVER push company code or secrets to Docker Hub.** Public repositories are visible to everyone on the internet. Use a **private registry** (ECR, GCR, ACR) for production workloads.

### 2.2 🧱 Understanding Docker Image Layers

Every Docker image is built from **multiple read-only layers**. When you push an image, Docker only pushes the **layers that don't already exist** in the registry — saving time and bandwidth.

```bash
# Build an image:
docker build -t hpsaurabh2022/samplewebimage .

# During build, you'll see multiple intermediate image IDs — one per layer
# Example output:
# Step 1/4 : FROM ubuntu:22.04         → pulls/uses base layer
# Step 2/4 : RUN apt-get install ...   → new layer created
# Step 3/4 : COPY app.py /app/         → new layer created
# Step 4/4 : CMD ["python3", "app.py"] → metadata only

# View all layers of an image:
docker history hpsaurabh2022/samplewebimage

# Inspect layers (SHA256 hashes):
docker inspect hpsaurabh2022/samplewebimage
# Scroll to "Layers" section — each hash is one layer

# Compare base image layers vs your image:
docker inspect ubuntu:22.04         # Base layers only
docker inspect hpsaurabh2022/samplewebimage  # Base layers + YOUR new layer on top
# All base layers are IDENTICAL — only the last layer differs!
```

**What happens during `docker push`:**

```
Pushing hpsaurabh2022/samplewebimage:latest
  Layer 1 (ubuntu base):    "Layer already exists" / "Mounted from library/ubuntu"
  Layer 2 (apt install):    "Layer already exists" / "Mounted from library/ubuntu"
  Layer 3 (your changes):   PUSHED  ← only this is uploaded!
```

> 💡 **Key insight:** Docker stores images as layered diffs. Your image only adds the delta on top of the base image. This is why images are efficient to store, transfer, and share.

### 2.3 📁 Where are Images Stored on the Host?

Docker stores all image data in `/var/lib/docker/`:

```bash
# Docker's data directory:
ls /var/lib/docker/
# Directories: image/, overlay2/, containers/, volumes/, network/

# Find the location of a specific image layer:
docker inspect <IMAGE_NAME>
# Look at "Layers" section → get the layer SHA/ID (shown at the bottom)

# Find the layer directory on disk using the layer ID:
cd /var/lib/docker/
find . -name "<LAYER_ID>"
# Example: find . -name "abc123def456..."

# Navigate to the layer:
cd ./overlay2/<found_path>
# → You'll see the actual filesystem contents of that layer

# List all overlay layers (one directory per image layer):
ls /var/lib/docker/overlay2/
```

> 💡 **Key concepts about Docker storage:**
> - Container data (context + metadata) → `/var/lib/docker/containers/`
> - Image layers → `/var/lib/docker/overlay2/` (one folder per layer)
> - Volume data → `/var/lib/docker/volumes/`
> - When a container is **stopped** → like shutting down a VM; processes stop, state is saved to Container Context
> - When a container is **removed** (`docker rm`) → Container Context is permanently deleted
> - Images stay in `/var/lib/docker/image/` until explicitly removed with `docker rmi`
> - Behind every image there are **multiple layers** — each `RUN`, `COPY`, `ADD` creates one layer

### 2.3a 📋 Docker Daemon Logs

```bash
# Docker daemon logs location (system-level logs):
/var/log/messages          # CentOS / RHEL / older systems
/var/log/syslog            # Ubuntu / Debian

# View daemon logs via journald (most modern systems):
journalctl -u docker.service
journalctl -u docker.service -f       # Follow live
journalctl -u docker.service --since "1 hour ago"
```

> 💡 Daemon logs show Docker service startup, errors, and system-level events — different from `docker logs <container>` which shows application output inside the container.

### 2.4 Private Registry

```bash
# Run a local private registry:
docker run -d -p 5000:5000 --name registry registry:2

# Push to local registry:
docker tag myapp:1.0 localhost:5000/myapp:1.0
docker push localhost:5000/myapp:1.0

# Pull from local registry:
docker pull localhost:5000/myapp:1.0
```

### 2.5 Cloud Registries

| Registry | Provider | Command |
|----------|---------|---------|
| Docker Hub | Docker | `docker.io/username/image` |
| ECR | AWS | `aws ecr get-login-password \| docker login --username AWS ...` |
| GCR | Google Cloud | `gcloud auth configure-docker` |
| ACR | Azure | `az acr login --name myregistry` |
| GHCR | GitHub | `echo $TOKEN \| docker login ghcr.io` |

---
