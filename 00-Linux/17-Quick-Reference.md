# ⚡ Linux Quick Reference

## ⚡ 1. Quick Reference Cheat Sheet

### 📁 Files & Directories

| Command | Description |
|---------|-------------|
| `ls -lah` | List all files with details + human sizes |
| `find / -name "*.conf"` | Find files by name |
| `cp -r src/ dest/` | Copy directory recursively |
| `rm -rf dir/` | Force delete directory |
| `tar -czf a.tar.gz dir/` | Create compressed archive |
| `tar -xzf a.tar.gz` | Extract archive |
| `ln -s target link` | Create symbolic link |

### 🔐 Permissions

| Command | Description |
|---------|-------------|
| `chmod 755 file` | rwxr-xr-x |
| `chmod 644 file` | rw-r--r-- |
| `chmod +x script.sh` | Make executable |
| `chown user:group file` | Change owner and group |
| `chown -R user /dir` | Recursive ownership change |

### 👤 Users

| Command | Description |
|---------|-------------|
| `useradd -m -s /bin/bash alice` | Create user with home |
| `passwd alice` | Set password |
| `usermod -aG sudo alice` | Add to sudo group |
| `userdel -r alice` | Delete user + home |
| `id alice` | Show user info |

### ⚙️ Processes

| Command | Description |
|---------|-------------|
| `ps aux` | All running processes |
| `top` / `htop` | Live process monitor |
| `kill -9 <PID>` | Force kill |
| `killall nginx` | Kill by name |
| `jobs` | List background jobs |
| `nohup cmd &` | Run immune to hangup |

### 💾 Disk

| Command | Description |
|---------|-------------|
| `df -h` | Disk space usage |
| `du -sh dir/` | Directory size |
| `lsblk` | List block devices |
| `mount /dev/sdb1 /mnt` | Mount device |
| `fdisk -l` | List partitions |

### 🌐 Networking

| Command | Description |
|---------|-------------|
| `ip addr` | Show IP addresses |
| `ip route` | Show routing table |
| `ss -tuln` | All listening ports |
| `ping -c4 host` | Test connectivity |
| `dig google.com` | DNS lookup |
| `curl -I http://host` | HTTP headers |

### 📦 Packages

| APT (Debian) | YUM/DNF (RHEL) |
|-------------|----------------|
| `apt update` | `dnf update` |
| `apt install pkg` | `dnf install pkg` |
| `apt remove pkg` | `dnf remove pkg` |
| `apt search pkg` | `dnf search pkg` |
| `dpkg -l` | `rpm -qa` |

### 🔧 Services

| Command | Description |
|---------|-------------|
| `systemctl start nginx` | Start service |
| `systemctl stop nginx` | Stop service |
| `systemctl restart nginx` | Restart |
| `systemctl enable nginx` | Start at boot |
| `systemctl status nginx` | Check status |
| `journalctl -u nginx -f` | Follow logs |

### 📝 Text Processing

| Command | Description |
|---------|-------------|
| `grep -r "text" /dir` | Recursive search |
| `awk '{print $2}' f` | Print column 2 |
| `sed 's/old/new/g' f` | Replace text |
| `tail -f /var/log/syslog` | Follow log file |
| `sort \| uniq -c` | Count occurrences |
| `wc -l file` | Count lines |

### 🔒 Security

| Command | Description |
|---------|-------------|
| `ufw allow 22` | Allow SSH (Ubuntu) |
| `firewall-cmd --add-service=http --permanent` | Allow HTTP (RHEL) |
| `ssh-keygen -t ed25519` | Generate SSH key |
| `ssh-copy-id user@host` | Copy key to server |
| `fail2ban-client status sshd` | Check SSH jail |
| `lynis audit system` | Security audit |

### 🏥 Quick Health Check

```bash
# One-liner system health summary:
echo "=== CPU ===" && top -bn1 | grep "Cpu(s)"
echo "=== Memory ===" && free -h
echo "=== Disk ===" && df -h | grep -v tmpfs
echo "=== Load ===" && uptime
echo "=== Failed Services ===" && systemctl --failed
echo "=== Last Logins ===" && last | head -5
```

---

> 💡 **Study Tip:** Practice these commands on a live Linux system or VM. Theory without hands-on practice won't stick!

> 🌟 **Golden Rule:** Always test changes on non-production systems first. For critical changes, take snapshots/backups before starting.

> 🔑 **Admin Mindset:** Document everything you do. Future-you (and your teammates) will thank you.

---

*📘 Made with ❤️ for Linux learners and system administrators — from zero to production-ready administration.*
