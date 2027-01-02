# 📊 Resources, Logging, and Troubleshooting

## 1. 📊 Docker Resource Management

### 1.1 Limit CPU

```bash
# Limit to 0.5 CPU cores:
docker run --cpus="0.5" nginx

# Set CPU shares (relative weight, default 1024):
docker run --cpu-shares=512 nginx

# Pin to specific CPU cores:
docker run --cpuset-cpus="0,1" nginx
```

### 1.2 Limit Memory

```bash
# Limit memory to 512MB:
docker run --memory="512m" nginx

# Limit memory + swap:
docker run --memory="512m" --memory-swap="1g" nginx

# Set memory reservation (soft limit):
docker run --memory-reservation="256m" nginx
```

### 1.3 Limit Disk I/O

```bash
# Limit read speed to 10MB/s:
docker run --device-read-bps /dev/sda:10mb nginx

# Limit write IOPS:
docker run --device-write-iops /dev/sda:100 nginx
```

### 1.4 Monitor Resource Usage

```bash
# Real-time stats for all containers:
docker stats

# Stats for specific container (no-stream):
docker stats --no-stream webserver

# Output:
# CONTAINER  CPU %   MEM USAGE / LIMIT   MEM %   NET I/O    BLOCK I/O
# webserver  0.1%    10MiB / 512MiB      1.95%   1.2kB / 0B 0B / 0B
```

---

## 2. 🔍 Docker Logging & Monitoring

### 2.1 Log Drivers

Docker supports multiple logging backends:

| Driver | Description |
|--------|-------------|
| `json-file` | Default — stores logs as JSON on the host |
| `syslog` | Sends logs to the syslog daemon |
| `journald` | Sends logs to systemd journal |
| `fluentd` | Sends logs to Fluentd |
| `awslogs` | Sends logs to AWS CloudWatch |
| `splunk` | Sends logs to Splunk |
| `none` | Disables logging |

```bash
# View container logs:
docker logs webserver
docker logs -f webserver             # Follow
docker logs --tail=50 webserver      # Last 50 lines
docker logs --since="2024-01-01" webserver

# Set log driver when running:
docker run -d --log-driver=syslog nginx

# Set max log size (prevent disk fill):
docker run -d \
  --log-opt max-size=10m \
  --log-opt max-file=3 \
  nginx
```

### 2.2 Global Logging Config (`/etc/docker/daemon.json`)

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

### 2.3 Health Checks

```dockerfile
# In Dockerfile:
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8080/health || exit 1
```

```yaml
# In docker-compose.yml:
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
  interval: 30s
  timeout: 10s
  start_period: 40s
  retries: 3
```

```bash
# Check container health status:
docker inspect --format='{{.State.Health.Status}}' webserver
```

---

## Miscelleneous

## ❌ 3. Docker `ps` Command Not Running

### 🔍 **Problem:**
When running `docker ps`, you get a **permission denied** error related to `/var/run/docker.sock`.

### 🖥️ **Explanation:**
- Docker communicates with its daemon via a Unix socket: `/var/run/docker.sock`.
- By default, this socket is owned by the `root` user and the `docker` group.
- If your user is **not in the `docker` group** or does not have the right permissions, you won't be able to interact with Docker.

### 📂 Also relevant:
- `/run/containerd/containerd.sock` is the default Unix socket for **containerd**, the container runtime used by Docker and Kubernetes.
- These `.sock` files act like APIs over Unix sockets.

---

### 🧪 **Example Output:**

```bash
ubuntu@ip-172-31-23-34:~$ docker -v
Docker version 24.0.7, build 24.0.7-0ubuntu4.1

ubuntu@ip-172-31-23-34:~$ docker ps
permission denied while trying to connect to the Docker daemon socket at unix:///var/run/docker.sock:
Get "http://%2Fvar%2Frun%2Fdocker.sock/v1.24/containers/json": dial unix /var/run/docker.sock: connect: permission denied

ubuntu@ip-172-31-23-34:/home/ubuntu# ps aux | grep -i docker
root     1722  0.1  8.4 1929248 82564 ? Ssl  07:20  0:02 /usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock
```

🧾 Check Docker Socket File:
```bash
ls -lrth /var/run/docker.sock
Output:
srw-rw---- 1 root docker 0 Sep  7 07:20 /var/run/docker.sock
```
This means the socket belongs to root and the docker group.

✅ Solution:
Use chown to assign ownership of the socket to your current user (in this case, ubuntu):
sudo chown ubuntu:ubuntu /var/run/docker.sock

🟢 Verify:
```bash
docker ps
Output:
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```
✅ Success! You now have permission to interact with Docker.

💡 Alternative (Best Practice): Instead of changing socket ownership manually every time, add your user to the docker group:

```bash
sudo usermod -aG docker $USER
newgrp docker   # or log out and log back in
```

## 4. 📁 More Info on `/run/containerd/containerd.sock`

When troubleshooting issues with **containerd** or attempting to connect to it via its Unix socket, here are some key steps to follow:

### ✅ What to Check:

- 🔐 **Permissions**  
  Ensure the user or process has access to the socket file.

  ```bash
  ls -l /run/containerd/containerd.sock
  ```
  
🟢 Containerd Status
Make sure the containerd service is active and running.

```bash
systemctl status containerd
```

📡 Socket Availability
Check if the socket file exists and is in use.

```bash
ss -x | grep containerd.sock
```

🧾 Logs
View containerd logs for any runtime issues.

```bash
journalctl -u containerd
```

## 📊 5. More Info on the ss Command (Advanced Version of netstat)
The ss (socket statistics) command is a powerful tool for viewing network connections and socket information. It is a modern replacement for netstat, offering faster performance and better filtering.

🔍 Key Benefits:
⚡ Faster than netstat (direct kernel access)

🧠 Supports advanced filtering

🛠️ Preferred for modern Linux systems

🔗 Common ss Usage Examples
List Active TCP Connections

```bash
ss -t
```

List Active UDP Connections

```bash
ss -u
```

Show Listening Ports (TCP & UDP)

```bash
ss -l
```

Detailed View (TCP, UDP, Listening)

```bash
ss -tuln
```

Filter by Destination Address

```bash
ss dst 192.168.1.1
```

Filter by Source Port

```bash
ss sport = :80
```

Show Active Unix Sockets

```bash
ss -x
```

📎 Useful for checking sockets like /run/containerd/containerd.sock.

Display Socket Statistics

```bash
ss -s
```

📈 Shows summary of TCP, UDP, and other active socket types.
