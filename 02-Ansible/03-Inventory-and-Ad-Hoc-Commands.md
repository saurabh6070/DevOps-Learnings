# 📂 Inventory and Ad-Hoc Commands

## 1. 📂 Inventory File

The **inventory** is a file that lists all managed nodes (slaves). Ansible reads this to know which servers to target.

### 1.1 Default Location

```bash
cat /etc/ansible/hosts
```

### 1.2 Basic Inventory Structure

```ini
# Individual hosts:
192.168.1.10
web1.example.com

# Host groups:
[webservers]
web1 ansible_host=192.168.1.101
web2 ansible_host=192.168.1.102

[dbservers]
db1 ansible_host=192.168.1.103
db2 ansible_host=192.168.1.104

# Group of groups:
[all_servers:children]
webservers
dbservers

# Group variables:
[webservers:vars]
http_port=80
ansible_user=ubuntu
```

### 1.3 Host Variables in Inventory

```ini
[webservers]
web1 ansible_host=192.168.1.101 ansible_user=ubuntu ansible_port=22
web2 ansible_host=192.168.1.102 ansible_user=ec2-user
```

### 1.4 YAML Format Inventory

```yaml
all:
  children:
    webservers:
      hosts:
        web1:
          ansible_host: 192.168.1.101
        web2:
          ansible_host: 192.168.1.102
    dbservers:
      hosts:
        db1:
          ansible_host: 192.168.1.103
```

### 1.5 Common Inventory Variables

| Variable | Description |
|----------|-------------|
| `ansible_host` | IP or hostname of the managed node |
| `ansible_port` | SSH port (default: 22) |
| `ansible_user` | SSH user to connect as |
| `ansible_password` | SSH password (use Vault instead!) |
| `ansible_ssh_private_key_file` | Path to SSH private key |
| `ansible_python_interpreter` | Path to Python on remote |
| `ansible_become` | Enable privilege escalation |

### 1.6 Custom Inventory File

```bash
# Use a custom inventory file:
ansible all -i /path/to/my_inventory -m ping

# Or set in ansible.cfg:
[defaults]
inventory = ./inventory/hosts
```

---

## 2. ⚡ Ad-Hoc Commands

Ad-hoc commands let you run **one-off tasks instantly** without writing a playbook. Perfect for quick checks, tests, and simple operations.

### Syntax

```bash
ansible <target> -m <module> -a "<arguments>" [options]
```

### 2.1 Connectivity & Info

```bash
# Ping all hosts:
ansible all -m ping

# Ping a specific group:
ansible webservers -m ping

# Run shell command:
ansible all -m shell -a "uptime"
ansible all -m shell -a "df -h"
ansible all -m command -a "hostname"

# Gather facts:
ansible all -m setup
ansible all -m setup -a "filter=ansible_distribution*"
```

### 2.2 Package Management

```bash
# Install package (apt — Ubuntu/Debian):
ansible all -m apt -a "name=nginx state=present" --become

# Install package (yum — RHEL/CentOS):
ansible webservers -m yum -a "name=httpd state=present" --become

# Remove package:
ansible all -m apt -a "name=nginx state=absent" --become

# Update all packages:
ansible all -m apt -a "upgrade=dist update_cache=yes" --become
```

### 2.3 Service Management

```bash
# Start a service:
ansible all -m service -a "name=nginx state=started" --become

# Stop a service:
ansible all -m service -a "name=nginx state=stopped" --become

# Restart a service:
ansible all -m service -a "name=nginx state=restarted" --become

# Enable service on boot:
ansible all -m service -a "name=nginx enabled=yes" --become
```

### 2.4 File & Directory Operations

```bash
# Create a file:
ansible all -m file -a "path=/tmp/test.txt state=touch"

# Create a directory:
ansible all -m file -a "path=/opt/myapp state=directory mode=0755"

# Delete a file:
ansible all -m file -a "path=/tmp/test.txt state=absent"

# Copy a file to remote:
ansible all -m copy -a "src=/local/file.conf dest=/etc/file.conf" --become

# Fetch file from remote:
ansible all -m fetch -a "src=/etc/nginx/nginx.conf dest=/backup/"
```

### 2.5 User Management

```bash
# Create user:
ansible all -m user -a "name=devuser state=present shell=/bin/bash" --become

# Delete user:
ansible all -m user -a "name=devuser state=absent" --become
```

### 2.6 Common Options

| Option | Description |
|--------|-------------|
| `-i <inventory>` | Specify inventory file |
| `-m <module>` | Specify module |
| `-a <args>` | Module arguments |
| `--become` / `-b` | Run with sudo |
| `--become-user=root` | Become specific user |
| `-u <user>` | SSH user |
| `--private-key=<key>` | SSH private key |
| `-f <num>` | Number of parallel forks (default: 5) |
| `-v / -vv / -vvv` | Verbosity level |
| `--check` | Dry run (no actual changes) |
| `--diff` | Show file differences |

> 📌 **Ad-Hoc** = Quick one-time task | **Playbook** = Repeatable, complex automation

---
