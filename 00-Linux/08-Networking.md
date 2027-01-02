# 🌐 Networking, SSH, Firewall, and Routing

Covers networking basics, SSH, routing, and firewall concepts in Linux.

## 🌐 1. Networking in Linux

Networking is what allows a Linux system to communicate with other machines, services, and the internet. A strong foundation in IP addressing, routing, and DNS is necessary for both troubleshooting and system design.

### 🔹 1.1 Network Interfaces

```bash
# View interfaces:
ip addr                          # All interfaces with IPs (modern)
ip addr show eth0                # Specific interface
ip link show                     # Link layer info
ifconfig                         # Older tool (net-tools package)
ifconfig eth0                    # Specific interface

# Interface management:
ip link set eth0 up              # Bring interface up
ip link set eth0 down            # Bring interface down
ip addr add 192.168.1.100/24 dev eth0    # Add IP address
ip addr del 192.168.1.100/24 dev eth0   # Remove IP address
ip addr flush dev eth0           # Remove all IPs from interface

# Rename interface:
ip link set eth0 name lan0
```

### 🔹 1.2 Routing

```bash
# View routing table:
ip route                         # Current routes
ip route show                    # Same
route -n                         # Older command (shows numeric IPs)
netstat -rn                      # Routing table (older)

# Add/remove routes:
ip route add 192.168.2.0/24 via 192.168.1.1    # Add route
ip route add default via 192.168.1.1            # Add default gateway
ip route del 192.168.2.0/24                     # Delete route
ip route replace default via 192.168.1.254      # Change default gateway
```

### 🔹 1.3 DNS Configuration

```bash
# DNS resolution:
cat /etc/resolv.conf             # DNS servers
cat /etc/hosts                   # Local hostname resolution

# Edit DNS (modern — NetworkManager):
nmcli con mod eth0 ipv4.dns "8.8.8.8 8.8.4.4"
nmcli con mod eth0 ipv4.ignore-auto-dns yes

# Test DNS:
nslookup google.com              # Basic DNS lookup
nslookup google.com 8.8.8.8     # Use specific DNS server
dig google.com                   # Detailed DNS lookup
dig google.com @8.8.8.8          # Use specific DNS server
dig MX gmail.com                 # Look up MX records
host google.com                  # Simple DNS lookup
```

### 🔹 1.4 Network Diagnostics

```bash
# Connectivity tests:
ping google.com                  # ICMP ping
ping -c 4 google.com             # Ping 4 times
ping -i 0.5 google.com           # Ping every 0.5 seconds
ping6 google.com                 # IPv6 ping
ping -I eth0 google.com          # Ping via specific interface

# Traceroute — path to destination:
traceroute google.com            # Show hops to destination
tracepath google.com             # traceroute alternative (no root needed)
mtr google.com                   # Real-time traceroute + ping stats

# Port testing:
telnet 192.168.1.10 80           # Test TCP port (Ctrl+] to exit)
nc -zv 192.168.1.10 80           # Netcat port test
nc -zv 192.168.1.10 1-1000       # Scan port range

# Connection info:
ss -tuln                         # All listening ports (modern)
ss -tulnp                        # Include process name
ss -s                            # Summary statistics
netstat -tuln                    # Same (older)
netstat -tulnp                   # With process (older)

# Network statistics:
ip -s link                       # Interface stats (bytes/packets)
ip -s link show eth0             # Specific interface stats
sar -n DEV 1 5                   # Network I/O per second
nethogs                          # Bandwidth per process (install needed)
iftop                            # Real-time bandwidth monitor
```

### 🔹 1.5 NetworkManager

```bash
# nmcli — NetworkManager CLI:
nmcli general status             # Overall status
nmcli device status              # All devices
nmcli con show                   # All connections
nmcli con show --active          # Active connections
nmcli con up eth0                # Activate connection
nmcli con down eth0              # Deactivate connection
nmcli con reload                 # Reload all connections

# Configure static IP:
nmcli con mod "Wired connection 1" ipv4.addresses "192.168.1.100/24"
nmcli con mod "Wired connection 1" ipv4.gateway "192.168.1.1"
nmcli con mod "Wired connection 1" ipv4.dns "8.8.8.8"
nmcli con mod "Wired connection 1" ipv4.method manual
nmcli con up "Wired connection 1"

# Configure DHCP:
nmcli con mod "Wired connection 1" ipv4.method auto
nmcli con up "Wired connection 1"

# Hostname:
hostnamectl                      # View hostname and info
hostnamectl set-hostname myserver.example.com
```

### 🔹 1.6 Network Config Files

```bash
# Ubuntu/Debian — Netplan:
cat /etc/netplan/*.yaml
netplan apply                    # Apply netplan config

# Example netplan config:
# /etc/netplan/01-netcfg.yaml
# network:
#   version: 2
#   ethernets:
#     eth0:
#       addresses: [192.168.1.100/24]
#       gateway4: 192.168.1.1
#       nameservers:
#         addresses: [8.8.8.8]

# RHEL/CentOS — ifcfg files:
ls /etc/sysconfig/network-scripts/
cat /etc/sysconfig/network-scripts/ifcfg-eth0
# TYPE=Ethernet
# BOOTPROTO=static
# IPADDR=192.168.1.100
# NETMASK=255.255.255.0
# GATEWAY=192.168.1.1
# DNS1=8.8.8.8
# ONBOOT=yes
```

---

## 🌐 2. Networking in Linux — LAN, WAN, OSI, and Configuration Files

### 🔹 2.1 LAN vs WAN

| Type | Full Name | Description | Range |
|------|-----------|-------------|-------|
| **LAN** | Local Area Network | Devices on the same physical/logical network | Room, building, campus |
| **WAN** | Wide Area Network | Networks connected across large distances | City, country, internet |
| **MAN** | Metropolitan Area Network | City-wide network | City |
| **VLAN** | Virtual LAN | Logical segmentation of LAN | Software-defined |

### 🔹 2.2 OSI Model — 7 Layers

```
7 │ Application  │ HTTP, FTP, SSH, DNS, SMTP, SNMP
  ├──────────────┤
6 │ Presentation │ SSL/TLS, encryption, compression, encoding
  ├──────────────┤
5 │ Session      │ Manages sessions, authentication
  ├──────────────┤
4 │ Transport    │ TCP, UDP — ports, flow control, error correction
  ├──────────────┤
3 │ Network      │ IP, ICMP, routing — logical addressing
  ├──────────────┤
2 │ Data Link    │ Ethernet, MAC addresses, switches, ARP
  ├──────────────┤
1 │ Physical     │ Cables, hubs, bits, NIC, signals
```

**Remember:** "**A**ll **P**eople **S**eem **T**o **N**eed **D**ata **P**rocessing" (top-down)

| Layer | Protocol Examples | Linux Tools |
|-------|------------------|-------------|
| 7 Application | HTTP, DNS, SSH | curl, dig, ssh |
| 4 Transport | TCP, UDP | ss, netstat |
| 3 Network | IP, ICMP | ip, ping, traceroute |
| 2 Data Link | Ethernet, ARP | arp, ip link |
| 1 Physical | Ethernet cable | ethtool, mii-tool |

### 🔹 2.3 Types of Casting (Communication Modes)

| Type | Description | Example |
|------|-------------|---------|
| **Unicast** | One-to-One | SSH, HTTP, HTTPS |
| **Broadcast** | One-to-All (same subnet) | ARP requests, DHCP discover |
| **Multicast** | One-to-Many (subscribed group) | Streaming, routing protocols (OSPF) |
| **Anycast** | One-to-Nearest (from a group) | DNS root servers, CDN |

```bash
# Broadcast address: last address in subnet
# 192.168.1.0/24 → broadcast: 192.168.1.255

# Send broadcast message to all logged-in users:
wall "System will reboot in 5 minutes!"
broadcast -a "Maintenance window starting now"
```

### 🔹 2.4 RHEL Network Config Files — /etc/sysconfig/network-scripts/

```bash
# RHEL 7 and older — ifcfg files:
ls /etc/sysconfig/network-scripts/
cat /etc/sysconfig/network-scripts/ifcfg-eth0
```

```ini
TYPE=Ethernet
BOOTPROTO=static          # static, dhcp, or none
NAME=eth0
DEVICE=eth0
ONBOOT=yes                # ← KEY: yes=activate at boot, no=don't activate
IPADDR=192.168.1.100
NETMASK=255.255.255.0
GATEWAY=192.168.1.1
DNS1=8.8.8.8
DNS2=8.8.4.4
IPV6INIT=no
NM_CONTROLLED=yes         # Managed by NetworkManager

# For DHCP:
# BOOTPROTO=dhcp
# Remove IPADDR, NETMASK, GATEWAY lines
```

```bash
# Restart network interface after changes:
ifdown eth0 && ifup eth0        # RHEL 7 and older
nmcli con reload && nmcli con up eth0   # With NetworkManager
```

### 🔹 2.5 NetworkManager in RHEL

```bash
# NetworkManager manages network connections dynamically:
systemctl status NetworkManager       # Status
systemctl enable --now NetworkManager # Enable + start

# nmcli — NetworkManager CLI:
nmcli general status                  # Overall status
nmcli device status                   # All interfaces
nmcli con show                        # All connections
nmcli con show --active               # Active connections
nmcli device show eth0                # Detailed interface info

# Create a static IP connection:
nmcli con add type ethernet con-name static-eth0 ifname eth0
nmcli con mod static-eth0 ipv4.addresses "192.168.1.100/24"
nmcli con mod static-eth0 ipv4.gateway "192.168.1.1"
nmcli con mod static-eth0 ipv4.dns "8.8.8.8 8.8.4.4"
nmcli con mod static-eth0 ipv4.method manual
nmcli con up static-eth0

# Switch to DHCP:
nmcli con mod eth0 ipv4.method auto
nmcli con up eth0

# View/edit connection profiles:
ls /etc/NetworkManager/system-connections/
nmcli con edit eth0

# Disable NetworkManager for an interface (use ifcfg instead):
# Add to ifcfg file:  NM_CONTROLLED=no
```

### 🔹 2.6 /etc/network/interfaces — Debian/Ubuntu (Older)

```bash
cat /etc/network/interfaces
```

```ini
# Loopback:
auto lo
iface lo inet loopback

# Static IP:
auto eth0
iface eth0 inet static
    address 192.168.1.100
    netmask 255.255.255.0
    gateway 192.168.1.1
    dns-nameservers 8.8.8.8 8.8.4.4

# DHCP:
auto eth0
iface eth0 inet dhcp
```

```bash
# Apply changes:
ifdown eth0 && ifup eth0
/etc/init.d/networking restart
```

### 🔹 2.7 Changing Hostname

```bash
# View current hostname:
hostname                              # Short hostname
hostname -f                           # FQDN (fully qualified domain name)
hostnamectl                           # Detailed info

# Change hostname:
hostnamectl set-hostname myserver.example.com   # Permanent (survives reboot)
hostname newname                                # Temporary (lost on reboot)

# Update /etc/hosts to reflect new name:
echo "127.0.1.1 myserver.example.com myserver" >> /etc/hosts

# Three types of hostname:
hostnamectl set-hostname myserver              # Static hostname
hostnamectl set-hostname "My Production Server" --pretty  # Pretty name
# Transient hostname (set by DHCP/mDNS, temporary)
```

### 🔹 2.8 /etc/hosts — Local Name Resolution

```bash
cat /etc/hosts
```

```
127.0.0.1     localhost
127.0.1.1     myserver.example.com myserver
192.168.1.101 web1.example.com web1
192.168.1.102 web2.example.com web2
192.168.1.103 db1.example.com db1

# Format: IP_address  canonical_name  [aliases...]
```

```bash
# Resolution order (checked in /etc/nsswitch.conf):
cat /etc/nsswitch.conf | grep hosts
# hosts: files dns        ← 'files' = /etc/hosts, then 'dns'
```

### 🔹 2.9 /etc/hosts.deny and /etc/hosts.allow — TCP Wrappers

```bash
# TCP Wrappers control access to services that support libwrap
cat /etc/hosts.allow       # Whitelist — checked FIRST
cat /etc/hosts.deny        # Blacklist — checked SECOND

# /etc/hosts.allow:
# sshd: 192.168.1.0/24           # Allow SSH from subnet
# ALL: LOCAL                      # Allow all local connections
# sshd: 10.0.0.5                  # Allow specific IP

# /etc/hosts.deny:
# ALL: ALL                         # Deny everything not explicitly allowed
# sshd: 10.0.0.100                # Block specific IP from SSH
# in.ftpd: ALL                    # Block all FTP access

# Rule: if in hosts.allow → ALLOW. Else if in hosts.deny → DENY. Else → ALLOW
```
---
