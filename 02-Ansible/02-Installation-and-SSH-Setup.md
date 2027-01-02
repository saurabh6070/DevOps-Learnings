# 📥 Installing Ansible and SSH Setup

## 1. ✅ Pre-Requisites

### Control Node Requirements
- Linux/macOS (Windows not supported as control node)
- Python 3.8+
- Ansible installed

### Managed Node Requirements
- Python 2.7+ or Python 3.5+
- SSH access (port 22)
- A user with `sudo` privileges

### Network Requirements

```bash
# Verify SSH connectivity from control node:
ssh user@slave_ip

# Check Python on slave:
python3 --version

# Check port 22 is open (if using AWS EC2, allow in Security Group):
# Inbound rule: TCP port 22 from Control Node IP
```

> 💡 **Windows Managed Nodes** are supported but require **WinRM** instead of SSH.

---

## 2. 📥 Installing Ansible

### 2.1 Ubuntu / Debian

```bash
sudo apt update
sudo apt install software-properties-common -y
sudo add-apt-repository --yes --update ppa:ansible/ansible
sudo apt install ansible -y

# Verify:
ansible --version
```

### 2.2 CentOS / RHEL

```bash
sudo yum install epel-release -y
sudo yum install ansible -y
```

### 2.3 macOS

```bash
brew install ansible
```

### 2.4 Using pip (Universal)

```bash
pip3 install ansible

# Install specific version:
pip3 install ansible==8.0.0
```

### 2.5 Ansible Configuration File

```bash
# Default config location:
/etc/ansible/ansible.cfg

# View active config:
ansible --version    # Shows "config file" path

# Key settings in ansible.cfg:
[defaults]
inventory       = /etc/ansible/hosts
remote_user     = ubuntu
private_key_file = ~/.ssh/id_rsa
host_key_checking = False       # Disable for first-time connections
forks           = 10            # Parallel execution threads
timeout         = 30

[privilege_escalation]
become          = True
become_method   = sudo
become_user     = root
```

---

## 3. 🔐 Password-less SSH Setup

Ansible relies on **SSH key-based authentication** to connect to managed nodes without a password prompt.

### Step 1 — Generate SSH Key Pair (Control Node)

```bash
ssh-keygen -t rsa -b 4096 -C "ansible-control"
# Press Enter for defaults (saves to ~/.ssh/id_rsa)
```

### Step 2 — Copy Public Key to Managed Node

```bash
ssh-copy-id user@slave_ip

# Example:
ssh-copy-id ubuntu@192.168.1.101
# Enter password once — after this, passwordless SSH works
```

### Step 3 — Verify Passwordless Login

```bash
ssh ubuntu@192.168.1.101
# Should log in without password prompt
```

### Step 4 — Test with Ansible

```bash
ansible all -m ping
# Expected output:
# 192.168.1.101 | SUCCESS => {"ping": "pong"}
```

### Manual Method (Without ssh-copy-id)

```bash
# Copy public key manually:
cat ~/.ssh/id_rsa.pub | ssh user@slave_ip "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"

# Set correct permissions on slave:
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

> 💡 For AWS EC2, use the `.pem` key file:
> ```bash
> ansible all -i inventory --private-key=~/.ssh/my-key.pem -m ping
> ```

---
