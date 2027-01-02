# 🧩 Docker Compose

## 1. 🧩 Docker Compose

**Docker Compose** is a tool for defining and running **multi-container applications** using a single YAML file (`docker-compose.yml`).

### 1.1 Why Docker Compose?

```bash
# Without Compose — manual multi-container setup:
docker network create app-net
docker volume create db-data
docker run -d --name db --network app-net -v db-data:/var/lib/mysql -e MYSQL_ROOT_PASSWORD=secret mysql:8.0
docker run -d --name web --network app-net -p 8080:80 -e DB_HOST=db myapp

# With Compose — one command:
docker compose up -d
```

### 1.2 docker-compose.yml Structure

```yaml
version: "3.9"           # Compose file version

services:
  # Web Application:
  web:
    image: myapp:latest
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8080:80"
    environment:
      - DB_HOST=db
      - DB_PORT=3306
      - DB_NAME=appdb
    env_file:
      - .env
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - ./app:/app
    networks:
      - app-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          cpus: "0.5"
          memory: 512M

  # Database:
  db:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: ${DB_ROOT_PASS}
      MYSQL_DATABASE: appdb
    volumes:
      - db-data:/var/lib/mysql
    networks:
      - app-network
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  # Reverse Proxy:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/ssl/certs:ro
    depends_on:
      - web
    networks:
      - app-network

volumes:
  db-data:               # Named volume for database persistence
    driver: local

networks:
  app-network:           # Custom bridge network
    driver: bridge
```

### 1.3 Docker Compose Commands

```bash
# Start all services (detached):
docker compose up -d

# Build images and start:
docker compose up -d --build

# Stop all services:
docker compose down

# Stop and remove volumes too:
docker compose down -v

# View running services:
docker compose ps

# View logs:
docker compose logs
docker compose logs -f web           # Follow web service logs

# Scale a service:
docker compose up -d --scale web=3  # Run 3 web instances

# Execute command in a service container:
docker compose exec web bash
docker compose exec db mysql -u root -p

# Rebuild a specific service:
docker compose build web

# Restart a service:
docker compose restart web

# Pull latest images:
docker compose pull
```

### 1.4 restart Policies

| Policy | Behavior |
|--------|---------|
| `no` | Never restart (default) |
| `always` | Always restart regardless of exit code |
| `on-failure` | Restart only on non-zero exit code |
| `unless-stopped` | Always restart unless manually stopped |

---
