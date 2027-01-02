# 🔥 Firewall, NAT and Routing

## 🔥 1. Firewall Management

### 🔹 1.1 firewalld (RHEL/CentOS/Fedora)

```bash
# Service management:
systemctl start firewalld
systemctl enable firewalld
systemctl status firewalld

# Zone info:
firewall-cmd --get-default-zone          # Get default zone
firewall-cmd --get-active-zones          # Active zones + interfaces
firewall-cmd --list-all                  # All rules in default zone
firewall-cmd --list-all --zone=public    # Specific zone

# Allow/deny services:
firewall-cmd --permanent --add-service=http
firewall-cmd --permanent --add-service=https
firewall-cmd --permanent --add-service=ssh
firewall-cmd --permanent --remove-service=http

# Allow/deny ports:
firewall-cmd --permanent --add-port=8080/tcp
firewall-cmd --permanent --add-port=9000-9100/tcp
firewall-cmd --permanent --remove-port=8080/tcp

# Rich rules (advanced):
firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="192.168.1.0/24" service name="http" accept'
firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="10.0.0.5" drop'

# Apply changes and reload:
firewall-cmd --reload

# Temporary rules (no --permanent — lost on reload):
firewall-cmd --add-port=8080/tcp         # Temporary (for testing)

# List everything:
firewall-cmd --permanent --list-all
firewall-cmd --list-services
firewall-cmd --list-ports
```

### 🔹 1.2 ufw — Uncomplicated Firewall (Ubuntu)

```bash
# Enable / Disable:
ufw enable
ufw disable
ufw status                         # Status and rules
ufw status verbose                 # Detailed status
ufw status numbered                # Numbered rules

# Default policies:
ufw default deny incoming          # Block all incoming by default
ufw default allow outgoing         # Allow all outgoing by default

# Allow rules:
ufw allow ssh                      # Allow SSH (port 22)
ufw allow 22                       # Same — by port number
ufw allow 80/tcp                   # Allow HTTP
ufw allow 443                      # Allow HTTPS
ufw allow 8080:8090/tcp            # Allow port range
ufw allow from 192.168.1.0/24     # Allow from subnet
ufw allow from 192.168.1.100 to any port 22   # Specific source to SSH

# Deny rules:
ufw deny 23                        # Deny telnet
ufw deny from 10.0.0.5             # Block IP

# Delete rules:
ufw delete allow 80                # Delete by rule
ufw delete 3                       # Delete rule #3 (from numbered status)

# Reset:
ufw reset                          # Reset all rules
```

### 🔹 1.3 iptables — Low-Level Firewall

```bash
# View rules:
iptables -L                        # List all rules
iptables -L -v -n                  # Verbose with packet counts, no DNS
iptables -L INPUT                  # Only INPUT chain

# Basic rules:
iptables -A INPUT -p tcp --dport 22 -j ACCEPT     # Allow SSH
iptables -A INPUT -p tcp --dport 80 -j ACCEPT     # Allow HTTP
iptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT  # Allow established
iptables -A INPUT -j DROP                          # Drop everything else

# Block IP:
iptables -A INPUT -s 10.0.0.5 -j DROP

# Delete rule:
iptables -D INPUT -p tcp --dport 80 -j ACCEPT

# Save/restore rules:
iptables-save > /etc/iptables/rules.v4             # Save
iptables-restore < /etc/iptables/rules.v4          # Restore

# Flush (clear) all rules:
iptables -F                        # Flush all chains
```

---

## 🔥 2. Firewall — SNAT, DNAT, Source-Based Routing

### 🔹 2.1 NAT — Network Address Translation

```
SNAT (Source NAT):     Change SOURCE IP      → Used for internet access from LAN
DNAT (Destination NAT): Change DESTINATION IP → Used for port forwarding / load balancing
```

**SNAT — Share one public IP across a LAN:**
```
LAN clients (192.168.1.x) → [Linux Router] SNAT → Internet
All outgoing traffic appears to come from ONE public IP
```

```bash
# SNAT with iptables (static public IP):
iptables -t nat -A POSTROUTING -o eth0 -s 192.168.1.0/24 -j SNAT --to-source 203.0.113.1

# SNAT with MASQUERADE (dynamic IP — changes, e.g., PPPoE/DHCP):
iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE

# Enable IP forwarding (REQUIRED for routing/NAT):
echo 1 > /proc/sys/net/ipv4/ip_forward          # Temporary
echo 'net.ipv4.ip_forward = 1' >> /etc/sysctl.conf  # Permanent
sysctl -p                                        # Apply
```

**DNAT — Port Forwarding (expose internal service):**
```
Internet → [Linux Router] DNAT → 192.168.1.50:80
Public port 80 → forwards to internal web server
```

```bash
# DNAT — Forward port 80 to internal server:
iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 80 -j DNAT --to-destination 192.168.1.50:80
iptables -A FORWARD -p tcp -d 192.168.1.50 --dport 80 -j ACCEPT

# DNAT — Forward port 2222 to internal SSH port 22:
iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 2222 -j DNAT --to-destination 192.168.1.10:22
```

### 🔹 2.2 Source-Based Routing (Policy Routing)

Used when a server has **multiple network interfaces** and you need traffic from different sources to go through different gateways.

```bash
# Scenario: Server has eth0 (ISP1: 203.0.113.0/24) and eth1 (ISP2: 198.51.100.0/24)
# Traffic from eth0 clients should return via eth0, and eth1 via eth1

# Step 1: Create routing tables:
echo "200 isp1table" >> /etc/iproute2/rt_tables
echo "201 isp2table" >> /etc/iproute2/rt_tables

# Step 2: Add routes to each table:
ip route add default via 203.0.113.1 table isp1table
ip route add default via 198.51.100.1 table isp2table

# Step 3: Add routing rules (policy):
ip rule add from 203.0.113.0/24 table isp1table priority 100
ip rule add from 198.51.100.0/24 table isp2table priority 101

# Step 4: View rules:
ip rule list
ip route show table isp1table
```

### 🔹 2.3 sysctl.conf — IP Forwarding and Kernel Network Parameters

```bash
cat /etc/sysctl.conf
```

```ini
# IP Forwarding — MUST enable for routing/NAT between interfaces:
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1

# Why enable IP forwarding?
# Without it: Linux drops packets NOT destined for itself
# With it: Linux ROUTES packets between interfaces (acts as router/NAT gateway)
# Required for: Docker, VMs, VPN servers, NAT routers, Kubernetes nodes

# TCP security settings:
net.ipv4.tcp_syncookies = 1              # SYN flood protection
net.ipv4.icmp_echo_ignore_broadcasts = 1 # Ignore broadcast pings
net.ipv4.conf.all.rp_filter = 1         # Reverse path filtering
net.ipv4.conf.all.accept_redirects = 0  # Don't accept ICMP redirects
net.ipv4.conf.all.send_redirects = 0    # Don't send ICMP redirects

# Performance tuning:
net.core.somaxconn = 65535
net.ipv4.tcp_max_syn_backlog = 65535
fs.file-max = 2097152
```

```bash
# Apply sysctl changes:
sysctl -p                              # Apply from /etc/sysctl.conf
sysctl -p /etc/sysctl.d/99-custom.conf # Apply specific file
sysctl -w net.ipv4.ip_forward=1        # Temporary change (not persistent)

# View all kernel parameters:
sysctl -a                              # All parameters
sysctl net.ipv4.ip_forward             # Specific parameter
cat /proc/sys/net/ipv4/ip_forward      # Same via proc
```

---
