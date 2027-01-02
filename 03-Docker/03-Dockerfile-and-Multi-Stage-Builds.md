# 📄 Dockerfile and Multi-Stage Builds

## 1. 📄 Dockerfile

A **Dockerfile** is a plain-text file with instructions to build a Docker image. Each instruction creates a new **layer** in the image.

### 1.1 Basic Dockerfile Structure

```dockerfile
# Base image:
FROM ubuntu:22.04

# Maintainer info (optional):
LABEL maintainer="devops@company.com"

# Set environment variables:
ENV APP_HOME=/app \
    APP_PORT=8080 \
    PYTHONDONTWRITEBYTECODE=1

# Set working directory:
WORKDIR /app

# Copy files into the image:
COPY requirements.txt .
COPY . .

# Run commands during build:
RUN apt-get update && apt-get install -y python3 pip \
    && pip install -r requirements.txt \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Expose a port (documentation only — doesn't publish):
EXPOSE 8080

# Define a volume mount point:
VOLUME ["/app/data"]

# Switch to non-root user (security best practice):
RUN useradd -m appuser
USER appuser

# Default command when container starts:
CMD ["python3", "app.py"]
```

### 1.2 Dockerfile Instructions Reference

| Instruction | Purpose | Example |
|-------------|---------|---------|
| `FROM` | Base image (must be first) | `FROM python:3.11-slim` |
| `RUN` | Execute command during build | `RUN apt-get install -y curl` |
| `CMD` | Default command at container start (overridable) | `CMD ["nginx", "-g", "daemon off;"]` |
| `ENTRYPOINT` | Fixed command (CMD appended as args) | `ENTRYPOINT ["python3"]` |
| `COPY` | Copy files from host to image | `COPY app.py /app/` |
| `ADD` | Like COPY + supports URLs + auto-extracts tar | `ADD app.tar.gz /app/` |
| `WORKDIR` | Set working directory | `WORKDIR /app` |
| `ENV` | Set environment variables | `ENV PORT=8080` |
| `EXPOSE` | Document which port the app uses | `EXPOSE 8080` |
| `VOLUME` | Create a mount point for persistent data | `VOLUME ["/data"]` |
| `USER` | Set user for subsequent instructions | `USER appuser` |
| `ARG` | Build-time variable (not available at runtime) | `ARG VERSION=1.0` |
| `LABEL` | Add metadata | `LABEL version="1.0"` |
| `HEALTHCHECK` | Check container health | `HEALTHCHECK CMD curl -f http://localhost/` |
| `ONBUILD` | Trigger instruction in child image | `ONBUILD COPY . /app` |

### 1.3 CMD vs ENTRYPOINT

| | `CMD` | `ENTRYPOINT` |
|--|-------|-------------|
| **Purpose** | Default command (can be overridden) | Fixed executable (always runs) |
| **Override** | `docker run image <new-cmd>` replaces CMD | `docker run image <args>` appends to ENTRYPOINT |
| **Use together** | `ENTRYPOINT` = executable; `CMD` = default args | Flexible and powerful |

```dockerfile
# CMD only:
CMD ["python3", "app.py"]               # Can be overridden: docker run img bash

# ENTRYPOINT + CMD:
ENTRYPOINT ["python3"]
CMD ["app.py"]                          # docker run img → runs python3 app.py
                                        # docker run img test.py → runs python3 test.py
```

### 1.4 Docker Image Layers

Every `RUN`, `COPY`, `ADD` instruction creates a new **read-only layer**:

```
Layer 5: COPY app.py /app/           ← Top layer (latest change)
Layer 4: RUN pip install flask
Layer 3: COPY requirements.txt .
Layer 2: RUN apt-get install python3
Layer 1: FROM ubuntu:22.04           ← Base layer
```

> 💡 **Layer caching:** Docker caches layers. If a layer hasn't changed, it's reused → faster builds.
> Always copy `requirements.txt` BEFORE copying the rest of your code so the dependency layer is cached.

### 1.5 .dockerignore File

Like `.gitignore` — prevents unnecessary files from being sent to the Docker build context:

```dockerignore
.git
.gitignore
*.md
*.log
node_modules/
__pycache__/
.env
tests/
docs/
```

---

## 2. 🏗️ Multi-Stage Builds

**Multi-stage builds** produce smaller, more secure final images by using one stage to **build** and another to **run** the application.

### 2.1 Without Multi-Stage (Bad — Large Image)

```dockerfile
FROM node:18
WORKDIR /app
COPY . .
RUN npm install
RUN npm run build
# Final image includes node_modules, source code, build tools → ~1GB+
CMD ["node", "dist/server.js"]
```

### 2.2 With Multi-Stage Build (Good — Small Image)

```dockerfile
# Stage 1: Build
FROM node:18 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci                          # Install all deps (including devDependencies)
COPY . .
RUN npm run build                   # Compile TypeScript, bundle, etc.

# Stage 2: Production
FROM node:18-alpine AS production   # Tiny base image
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production        # Only production dependencies
COPY --from=builder /app/dist ./dist   # Copy ONLY built output

USER node                           # Non-root user
EXPOSE 3000
CMD ["node", "dist/server.js"]
# Final image: ~150MB instead of 1GB+
```

### 2.3 Multi-Stage for Go (Extreme Optimization)

```dockerfile
# Stage 1: Build (needs Go compiler ~800MB)
FROM golang:1.21 AS builder
WORKDIR /app
COPY go.* ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -o myapp .

# Stage 2: Run (just the binary!)
FROM scratch                        # Empty base image — 0MB!
COPY --from=builder /app/myapp /myapp
EXPOSE 8080
CMD ["/myapp"]
# Final image: ~10MB!
```

---
