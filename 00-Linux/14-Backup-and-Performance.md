# 🔄 Backup and Performance Tuning

## 🔄 1. Backup & Recovery

### 🔹 1.1 rsync — Efficient Backup

```bash
# Basic sync:
rsync -avz /source/ /destination/          # Local sync
rsync -avz /source/ user@remote:/dest/     # Remote backup
rsync -avz user@remote:/source/ /local/    # Remote to local

# Options:
# -a  = archive (recursive + preserve permissions/times/symlinks)
# -v  = verbose
# -z  = compress during transfer
# -P  = show progress + partial files
# --delete = delete extra files in destination (mirror)
# --exclude = exclude pattern
# -n / --dry-run = simulate without making changes
# --bwlimit = bandwidth limit (KB/s)

# Backup with exclusions:
rsync -avz --exclude='*.log' --exclude='/tmp/' /opt/app/ /backup/app/

# Mirror (exact copy — deletes extras in dest):
rsync -avz --delete /opt/app/ /backup/app/

# Show progress:
rsync -avzP /large/dir/ /backup/

# Incremental backup with hardlinks:
rsync -avz --link-dest=/backup/prev/ /source/ /backup/new/
```

### 🔹 1.2 tar for Backups

```bash
# Full backup with timestamp:
tar -czf /backup/home_$(date +%Y%m%d).tar.gz /home/

# Backup and verify:
tar -czf /backup/etc.tar.gz /etc/
tar -tzf /backup/etc.tar.gz            # List to verify

# Incremental backup:
tar -czf /backup/inc_$(date +%Y%m%d).tar.gz \
    --newer-mtime="1 week ago" /home/  # Files modified in last week

# Backup to remote via SSH:
tar -czf - /opt/app/ | ssh user@remote "cat > /backup/app_$(date +%Y%m%d).tar.gz"
```

### 🔹 1.3 dd — Disk Cloning

```bash
# Clone entire disk:
dd if=/dev/sda of=/dev/sdb bs=4M status=progress  # Clone sda to sdb

# Create disk image:
dd if=/dev/sda of=/backup/sda.img bs=4M status=progress

# Compressed disk image:
dd if=/dev/sda bs=4M | gzip > /backup/sda.img.gz

# Restore image to disk:
gunzip -c /backup/sda.img.gz | dd of=/dev/sda bs=4M status=progress

# Clone just a partition:
dd if=/dev/sda1 of=/backup/sda1.img bs=4M

# Wipe disk (overwrite with zeros):
dd if=/dev/zero of=/dev/sdb bs=4M status=progress
```

### 🔹 1.4 Backup Script Example

```bash
#!/bin/bash
# Automated Backup Script

BACKUP_DIR="/backup"
SOURCE_DIRS="/etc /home /opt/app"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30
LOG="/var/log/backup.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG"
}

mkdir -p "$BACKUP_DIR"

for dir in $SOURCE_DIRS; do
    name=$(echo "$dir" | tr '/' '_')
    backup_file="$BACKUP_DIR/${name}_${DATE}.tar.gz"
    
    log "Backing up $dir → $backup_file"
    if tar -czf "$backup_file" "$dir" 2>/dev/null; then
        log "SUCCESS: $backup_file ($(du -sh "$backup_file" | cut -f1))"
    else
        log "ERROR: Failed to backup $dir"
    fi
done

# Cleanup old backups:
log "Cleaning up backups older than $RETENTION_DAYS days"
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete
log "Backup complete"
```

---

## 🚀 2. Performance Tuning

### 🔹 2.1 CPU Performance

```bash
# CPU governor (affects power/performance balance):
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
# Options: performance, powersave, ondemand, conservative

# Set performance governor:
cpupower frequency-set -g performance
# Or:
echo performance | tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor

# Disable CPU power management (for high-perf servers):
tuned-adm profile throughput-performance    # RHEL
tuned-adm profile latency-performance
tuned-adm active                            # Current profile
```

### 🔹 2.2 Memory Performance

```bash
# Tune virtual memory:
echo 'vm.swappiness=10' >> /etc/sysctl.conf        # Reduce swap usage
echo 'vm.dirty_ratio=15' >> /etc/sysctl.conf       # Dirty pages threshold
echo 'vm.dirty_background_ratio=5' >> /etc/sysctl.conf

# Huge pages (for databases):
echo 'vm.nr_hugepages=1024' >> /etc/sysctl.conf
cat /proc/meminfo | grep Huge                      # Check huge pages

sysctl -p   # Apply all sysctl changes
```

### 🔹 2.3 Network Performance

```bash
# TCP tuning (/etc/sysctl.conf):
net.core.somaxconn = 65535
net.ipv4.tcp_max_syn_backlog = 65535
net.core.netdev_max_backlog = 65535
net.ipv4.tcp_fin_timeout = 15
net.ipv4.tcp_keepalive_time = 300
net.ipv4.tcp_max_tw_buckets = 400000
net.core.rmem_max = 16777216
net.core.wmem_max = 16777216
net.ipv4.tcp_rmem = 4096 87380 16777216
net.ipv4.tcp_wmem = 4096 65536 16777216

sysctl -p   # Apply
```

### 🔹 2.4 Disk I/O Performance

```bash
# Check I/O scheduler:
cat /sys/block/sda/queue/scheduler
# Options: none, mq-deadline, kyber, bfq

# Set I/O scheduler:
echo mq-deadline > /sys/block/sda/queue/scheduler

# Check disk read speed:
hdparm -t /dev/sda            # Read speed test
hdparm -Tt /dev/sda           # Buffered + cached read

# fio — professional disk benchmark:
fio --name=test --rw=randread --bs=4k --iodepth=32 --runtime=30 --filename=/dev/sda

# noatime mount option (reduce disk writes):
# /dev/sda1 /home ext4 defaults,noatime 0 2
```

### 🔹 2.5 ulimit — User Resource Limits

```bash
ulimit -a                      # Show all limits
ulimit -n 65535                # Max open files (temporary)
ulimit -u 65535                # Max user processes
ulimit -c unlimited            # Unlimited core dump size

# Permanent limits (/etc/security/limits.conf):
# Format: <domain> <type> <item> <value>
# * soft nofile 65535
# * hard nofile 65535
# * soft nproc  65535
# * hard nproc  65535
# www-data soft nofile 100000
# www-data hard nofile 100000

cat /proc/sys/fs/file-max      # System-wide max open files
echo 'fs.file-max = 2097152' >> /etc/sysctl.conf
```

---
