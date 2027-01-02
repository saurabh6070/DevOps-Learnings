# 🐳 Docker Architecture and Installation

## 1. 🐳 What is Docker?

**Docker** is an open-source platform that makes it easy to **build, ship, and run** applications in containers. It was released in **2013** by Solomon Hykes / dotCloud and became the de facto standard for containerization.

### Docker Workflow

```
Developer
    ↓
Writes Application Code
    ↓
Creates a Dockerfile (environment definition)
    ↓
Builds a Docker Image (immutable snapshot)
    ↓
Runs a Docker Container (running instance of image)
    ↓
Pushes Image to Docker Hub / Registry (share & deploy)
```

### Why Docker?

| Without Docker | With Docker |
|----------------|------------|
| "Works on my machine" | ✅ Runs identically everywhere |
| Manual dependency installation | ✅ Dependencies bundled in image |
| Slow environment setup | ✅ `docker run` = instant environment |
| OS conflicts between apps | ✅ Isolated containers per app |
| Hard to scale | ✅ Spin up multiple containers instantly |

---

## 2. ⚙️ Docker Architecture

Docker uses a **client-server architecture** with three main components:

```
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Host                              │
│                                                                 │
│  ┌──────────────┐    REST API    ┌────────────────────────────┐ │
│  │  Docker CLI  │ ◄────────────► │      Docker Daemon         │ │
│  │  (Client)    │                │      (dockerd)             │ │
│  └──────────────┘                │                            │ │
│                                  │  ┌──────┐  ┌──────┐       │ │
│                                  │  │Image │  │Image │       │ │
│                                  │  └──────┘  └──────┘       │ │
│                                  │  ┌──────────────────────┐  │ │
│                                  │  │ Container 1          │  │ │
│                                  │  │ Container 2          │  │ │
│                                  │  └──────────────────────┘  │ │
│                                  └────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                              ↕  HTTPS
                                    ┌─────────────────────┐
                                    │    Docker Hub /     │
                                    │    Registry         │
                                    └─────────────────────┘
```

### 2.1 Core Components

| Component | Description |
|-----------|-------------|
| 🖥️ **Docker CLI** | Command-line interface — sends commands to Docker Daemon via REST API |
| ⚙️ **Docker Daemon (`dockerd`)** | Background service that receives CLI commands, manages images, containers, networks, and volumes |
| 🖼️ **Docker Images** | Read-only, immutable blueprint of a container (built from Dockerfile) |
| 📦 **Docker Containers** | Running instance of a Docker image |
| 🌐 **Docker Registry** | Storage for Docker images (e.g., Docker Hub, ECR, GCR) |
| 🔧 **containerd** | Container runtime used by Docker daemon to actually run containers |
| 🔩 **runc** | Low-level OCI runtime that creates and runs containers from OCI bundles |

### 2.2 How a `docker run` Works Internally

```
1. User runs:     docker run nginx
2. Docker CLI     → sends request to Docker Daemon (via UNIX socket)
3. Docker Daemon  → checks if 'nginx' image exists locally
4. If not found   → pulls from Docker Hub (registry)
5. containerd     → unpacks the image layers
6. runc           → creates the container using namespaces + cgroups
7. Container      → starts running!
```

---

## 3. 📥 Installing Docker

### 3.1 Ubuntu / Debian

```bash
# Update package index:
sudo apt update

# Install prerequisites:
sudo apt install -y apt-transport-https ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key:
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository:
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] \
  https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine:
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Verify installation:
docker --version
docker run hello-world
```

### 3.2 CentOS / RHEL

```bash
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo yum install -y docker-ce docker-ce-cli containerd.io
sudo systemctl start docker
sudo systemctl enable docker
```

### 3.3 Post-Installation (Run Docker Without sudo)

```bash
# Add your user to the docker group:
sudo usermod -aG docker $USER

# Reload group (or log out and back in):
newgrp docker

# Verify:
docker ps
```

### 3.4 Key Docker Paths

| Path | Purpose |
|------|---------|
| `/var/lib/docker/` | Docker data directory (images, containers, volumes) |
| `/etc/docker/daemon.json` | Docker daemon configuration |
| `/var/run/docker.sock` | Docker UNIX socket (CLI ↔ Daemon communication) |

---
