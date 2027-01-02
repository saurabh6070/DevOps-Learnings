# 🔒 SSH and Remote Access

## 🔒 1. SSH & Remote Access

### 🔹 1.1 SSH Client

```bash
# Basic connections:
ssh user@hostname                  # Connect to remote host
ssh -p 2222 user@hostname          # Non-default port
ssh user@192.168.1.100             # By IP address
ssh -v user@hostname               # Verbose (debug connection issues)
ssh -X user@hostname               # X11 forwarding (run GUI apps)

# SSH key authentication:
ssh-keygen -t rsa -b 4096          # Generate RSA key pair
ssh-keygen -t ed25519              # Generate Ed25519 key (recommended)
ssh-keygen -t ed25519 -C "alice@example.com"  # With comment
# Keys stored in: ~/.ssh/id_ed25519 (private), ~/.ssh/id_ed25519.pub (public)

# Copy public key to remote server:
ssh-copy-id user@hostname          # Copies ~/.ssh/id_rsa.pub
ssh-copy-id -i ~/.ssh/id_ed25519.pub user@hostname

# Manual method:
cat ~/.ssh/id_ed25519.pub | ssh user@host "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"

# SSH key permissions (CRITICAL):
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
chmod 600 ~/.ssh/id_ed25519        # Private key
chmod 644 ~/.ssh/id_ed25519.pub    # Public key
```

### 🔹 1.2 SSH Config File (~/.ssh/config)

```bash
# Create SSH client config for shortcuts:
cat ~/.ssh/config
```

```
Host myserver
    HostName 192.168.1.100
    User alice
    Port 2222
    IdentityFile ~/.ssh/id_ed25519

Host bastion
    HostName bastion.example.com
    User admin
    ForwardAgent yes

Host internal
    HostName 10.0.0.5
    User root
    ProxyJump bastion       # Jump through bastion host
```

```bash
# Now connect with shortcut:
ssh myserver               # Instead of: ssh -p 2222 alice@192.168.1.100
```

### 🔹 1.3 SCP and SFTP — Secure File Transfer

```bash
# SCP — Secure Copy:
scp file.txt user@host:/remote/path/      # Upload file
scp user@host:/remote/file.txt ./         # Download file
scp -r mydir/ user@host:/remote/          # Upload directory
scp -P 2222 file.txt user@host:/path/     # Non-default port

# SFTP — interactive:
sftp user@host
# Inside sftp:
# put localfile remotefile    → upload
# get remotefile localfile    → download
# ls, pwd, cd                 → navigate remote
# lls, lpwd, lcd              → navigate local
# quit                        → exit

# rsync — efficient sync:
rsync -avz localdir/ user@host:/remotedir/    # Sync local to remote
rsync -avz user@host:/remotedir/ localdir/    # Sync remote to local
rsync -avz --delete localdir/ user@host:/remotedir/  # Mirror (delete extras)
rsync -avzn localdir/ user@host:/remotedir/  # Dry run
```

### 🔹 1.4 SSH Server Configuration (/etc/ssh/sshd_config)

```bash
# Key sshd_config settings:
Port 22                              # Change to non-standard port
PermitRootLogin no                   # Disable root login (security!)
PasswordAuthentication no            # Disable password auth (key only)
PubkeyAuthentication yes             # Enable key auth
AllowUsers alice bob                 # Only allow specific users
DenyUsers nobody                     # Deny specific users
AllowGroups sshusers                 # Only allow group members
MaxAuthTries 3                       # Limit auth attempts
LoginGraceTime 60                    # Seconds to authenticate
ClientAliveInterval 300              # Timeout for idle connections
ClientAliveCountMax 2                # Max keepalive attempts
X11Forwarding no                     # Disable GUI forwarding (security)
Banner /etc/ssh/banner               # Show banner before login

# After changing sshd_config:
sshd -t                              # Test config (ALWAYS do this first!)
systemctl restart sshd               # Apply changes
```

### 🔹 1.5 SSH Tunneling

```bash
# Local port forwarding (access remote service locally):
ssh -L 8080:localhost:80 user@remote-host
# Now: curl http://localhost:8080 → accesses remote's port 80

# Remote port forwarding (expose local service remotely):
ssh -R 9090:localhost:3000 user@remote-host
# On remote: curl http://localhost:9090 → accesses your local port 3000

# Dynamic SOCKS proxy:
ssh -D 1080 user@remote-host
# Configure browser to use SOCKS5 proxy at localhost:1080
```

---

## 🔐 2. Password-less SSH Authentication — Complete Setup

### 🔹 2.1 How Key-Based Auth Works

```
1. Admin generates key pair:  private key (secret) + public key (shareable)
2. Public key is copied to remote server's ~/.ssh/authorized_keys
3. On SSH connect: server sends challenge encrypted with public key
4. Only the holder of the PRIVATE key can decrypt it → proves identity
5. No password needed!
```

### 🔹 2.2 Step-by-Step Setup

```bash
# Step 1: Generate key pair (on CLIENT):
ssh-keygen -t ed25519 -C "alice@workstation"
# -t ed25519  = Ed25519 algorithm (recommended, faster than RSA)
# -C          = comment (optional, for identification)
# Creates: ~/.ssh/id_ed25519 (private) and ~/.ssh/id_ed25519.pub (public)

# For RSA (older systems):
ssh-keygen -t rsa -b 4096 -C "alice@workstation"

# With custom filename:
ssh-keygen -t ed25519 -f ~/.ssh/myserver_key

# Step 2: Copy public key to remote server:
ssh-copy-id alice@192.168.1.100                     # Default key
ssh-copy-id -i ~/.ssh/id_ed25519.pub alice@192.168.1.100  # Specific key
ssh-copy-id -p 2222 alice@192.168.1.100             # Custom port

# Manual method (when ssh-copy-id not available):
cat ~/.ssh/id_ed25519.pub | ssh alice@192.168.1.100 \
    "mkdir -p ~/.ssh && chmod 700 ~/.ssh && \
     cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

# Step 3: Verify correct permissions (critical!):
# On REMOTE server:
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys

# Step 4: Test:
ssh alice@192.168.1.100   # Should connect WITHOUT password

# Step 5: Disable password auth (optional, highly recommended):
sudo vim /etc/ssh/sshd_config
# Set: PasswordAuthentication no
sudo systemctl restart sshd

# Step 6: Use SSH agent to avoid entering passphrase:
eval $(ssh-agent)          # Start SSH agent
ssh-add ~/.ssh/id_ed25519  # Add key to agent (asks passphrase once)
ssh-add -l                 # List loaded keys
ssh alice@192.168.1.100    # Now connects without passphrase prompt
```


---
