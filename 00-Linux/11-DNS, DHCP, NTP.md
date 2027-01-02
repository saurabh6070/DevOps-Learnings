# 🛠️ DNS, DHCP, NTP, Samba, NFS, Apache, and sudo

Covers common Linux services and server roles used in real environments.

## 🌐 1. DNS Server Setup — named.conf, Record Types, Zones

Many Linux services depend on name resolution and centralized configuration. DNS is the service that translates human-readable names into addresses, making modern networked applications possible.

### 🔹 1.1 DNS Concepts

```
DNS Resolution order on Linux:
1. /etc/hosts           (local file)
2. /etc/resolv.conf     (DNS servers to query)
3. DNS Server           (recursive lookup)

# Check resolution order:
cat /etc/nsswitch.conf | grep hosts
# hosts: files dns myhostname
```

### 🔹 1.2 /etc/resolv.conf — Client DNS Config

```bash
cat /etc/resolv.conf
```

```
nameserver 8.8.8.8          # Primary DNS server
nameserver 8.8.4.4          # Secondary DNS server
search example.com          # Search domain (appended for short names)
domain example.com          # Local domain name
options ndots:5             # Try as FQDN only if 5+ dots
options timeout:2           # Timeout per query
options attempts:3          # Retry attempts
```

```bash
# DNS testing tools:
nslookup google.com                          # Basic lookup
nslookup google.com 8.8.8.8                 # Use specific server
nslookup -type=MX gmail.com                 # Query MX records

dig google.com                               # Detailed query
dig google.com @8.8.8.8                     # Use specific server
dig MX gmail.com                             # MX records
dig A www.example.com                        # A record
dig AAAA www.example.com                     # IPv6 record
dig PTR 100.1.168.192.in-addr.arpa          # Reverse lookup (PTR)
dig +short google.com                        # Just the answer
dig +trace google.com                        # Full resolution trace

host google.com                              # Simple lookup
host -t MX gmail.com                         # MX records
```

### 🔹 1.3 DNS Record Types

| Record | Purpose | Example |
|--------|---------|---------|
| **A** | Hostname → IPv4 address | `www.example.com → 93.184.216.34` |
| **AAAA** | Hostname → IPv6 address | `www.example.com → 2001:db8::1` |
| **CNAME** | Alias → canonical name | `ftp.example.com → web.example.com` |
| **MX** | Mail exchange server | `example.com → mail.example.com (priority 10)` |
| **NS** | Authoritative name servers | `example.com → ns1.example.com` |
| **PTR** | IP → Hostname (reverse DNS) | `34.216.184.93.in-addr.arpa → www.example.com` |
| **SOA** | Start of Authority | Zone info: primary NS, admin, serial, refresh timers |
| **TXT** | Text records | SPF, DKIM, domain verification |
| **SRV** | Service location | `_sip._tcp.example.com → priority weight port host` |
| **NAPTR** | Naming Authority Pointer | ENUM, VoIP, URI mapping |

### 🔹 1.4 Setting Up BIND DNS Server

```bash
# Install BIND:
yum install bind bind-utils -y         # RHEL
apt install bind9 bind9utils -y        # Ubuntu

# Main config file:
cat /etc/named.conf                    # RHEL location
cat /etc/bind/named.conf               # Ubuntu location
```

```bash
# /etc/named.conf — main BIND configuration:
cat > /etc/named.conf << 'EOF'
options {
    listen-on port 53 { 127.0.0.1; 192.168.1.100; };
    directory "/var/named";
    allow-query { localhost; 192.168.1.0/24; };
    recursion yes;                          # Allow recursive queries
    forwarders { 8.8.8.8; 8.8.4.4; };     # Forward unknown queries upstream
    forward only;                           # Only use forwarders (caching DNS)
};

// Forward lookup zone:
zone "example.com" IN {
    type master;
    file "/var/named/example.com.zone";
    allow-update { none; };
};

// Reverse lookup zone:
zone "1.168.192.in-addr.arpa" IN {
    type master;
    file "/var/named/192.168.1.rev";
};
EOF
```

**Forward Lookup Zone File:**
```bash
cat > /var/named/example.com.zone << 'EOF'
$TTL 86400
@       IN  SOA  ns1.example.com. admin.example.com. (
                  2025011501  ; Serial (YYYYMMDDnn)
                  3600        ; Refresh
                  1800        ; Retry
                  604800      ; Expire
                  86400 )     ; Minimum TTL

; Name servers:
@       IN  NS   ns1.example.com.
@       IN  NS   ns2.example.com.

; A records:
ns1     IN  A    192.168.1.100
ns2     IN  A    192.168.1.101
www     IN  A    192.168.1.200
ftp     IN  A    192.168.1.201
mail    IN  A    192.168.1.202
@       IN  A    192.168.1.200

; CNAME record:
webmail IN  CNAME mail

; MX records:
@       IN  MX   10  mail.example.com.

; SRV record:
_sip._tcp IN SRV 10 20 5060 sip.example.com.

; NAPTR record:
@       IN  NAPTR 100 10 "u" "E2U+sip" "!^.*$!sip:info@example.com!" .

; TXT record:
@       IN  TXT  "v=spf1 mx -all"
EOF
```

**Reverse Lookup Zone File:**
```bash
cat > /var/named/192.168.1.rev << 'EOF'
$TTL 86400
@       IN  SOA  ns1.example.com. admin.example.com. (
                  2025011501
                  3600
                  1800
                  604800
                  86400 )

@       IN  NS   ns1.example.com.

; PTR records (last octet only):
100     IN  PTR  ns1.example.com.
200     IN  PTR  www.example.com.
202     IN  PTR  mail.example.com.
EOF
```

```bash
# Set correct permissions:
chown root:named /var/named/example.com.zone
chmod 640 /var/named/example.com.zone

# Verify config files:
named-checkconf /etc/named.conf
named-checkzone example.com /var/named/example.com.zone
named-checkzone 1.168.192.in-addr.arpa /var/named/192.168.1.rev

# Start and enable BIND:
systemctl enable --now named

# Allow DNS through firewall:
firewall-cmd --permanent --add-service=dns
firewall-cmd --reload

# Test:
dig @192.168.1.100 www.example.com
dig @192.168.1.100 -x 192.168.1.200     # Reverse lookup
nslookup www.example.com 192.168.1.100
```

---

## 🖥️ 2. DHCP Server Setup

### 🔹 2.1 Installing and Configuring dhcpd

```bash
# Install:
yum install dhcp -y               # RHEL
apt install isc-dhcp-server -y    # Ubuntu

# Main config:
cat /etc/dhcp/dhcpd.conf
```

```bash
# /etc/dhcp/dhcpd.conf — complete example:
cat > /etc/dhcp/dhcpd.conf << 'EOF'
# Global settings:
default-lease-time 86400;        # 24 hours
max-lease-time 604800;           # 7 days
ddns-update-style none;
authoritative;                   # This is THE DHCP server for this network

# Options sent to all clients:
option domain-name "example.com";
option domain-name-servers 192.168.1.100, 8.8.8.8;
option ntp-servers 192.168.1.1;

# Subnet declaration:
subnet 192.168.1.0 netmask 255.255.255.0 {
    range 192.168.1.50 192.168.1.200;      # DHCP pool
    option routers 192.168.1.1;            # Default gateway
    option broadcast-address 192.168.1.255;
    default-lease-time 86400;
    max-lease-time 604800;
}

# Static reservation (fixed IP by MAC address):
host webserver {
    hardware ethernet aa:bb:cc:dd:ee:ff;
    fixed-address 192.168.1.10;
    option host-name "webserver.example.com";
}

host printer {
    hardware ethernet 11:22:33:44:55:66;
    fixed-address 192.168.1.20;
}
EOF
```

```bash
# Specify which interface to listen on (Ubuntu):
echo 'INTERFACESv4="eth0"' >> /etc/default/isc-dhcp-server

# Start DHCP server:
systemctl enable --now dhcpd         # RHEL
systemctl enable --now isc-dhcp-server  # Ubuntu

# Allow DHCP through firewall:
firewall-cmd --permanent --add-service=dhcp
firewall-cmd --reload

# View active leases:
cat /var/lib/dhcpd/dhcpd.leases
# or: cat /var/lib/dhcp/dhcpd.leases (Ubuntu)
```

---

## 🕐 3. NTP — Network Time Protocol

### 🔹 3.1 Importance of Time Sync

Accurate time is critical for: logs correlation, SSL certificates, Kerberos auth, cron jobs, distributed systems, databases.

### 🔹 3.2 chrony (Modern — RHEL 7+, Ubuntu 20.04+)

```bash
# Install:
yum install chrony -y     # RHEL
apt install chrony -y     # Ubuntu

# Configuration:
cat /etc/chrony.conf
```

```ini
# /etc/chrony.conf:
server pool.ntp.org iburst        # Public NTP server pool
server 0.centos.pool.ntp.org iburst
server 1.centos.pool.ntp.org iburst
server time.cloudflare.com iburst

# Allow local network to sync from this server (if acting as NTP server):
allow 192.168.1.0/24

driftfile /var/lib/chrony/drift
logfile /var/log/chrony/chrony.log
```

```bash
# Start and enable:
systemctl enable --now chronyd

# Check sync status:
chronyc tracking              # Current sync status
chronyc sources               # List NTP sources
chronyc sources -v            # Verbose sources
chronyc makestep              # Force immediate time sync

# Allow NTP through firewall:
firewall-cmd --permanent --add-service=ntp
```

### 🔹 3.3 ntpd (Older)

```bash
yum install ntp -y
cat /etc/ntp.conf
# server pool.ntp.org iburst
systemctl enable --now ntpd
ntpstat                       # Sync status
ntpq -p                       # Peer table
```

### 🔹 3.4 timedatectl (systemd time management)

```bash
timedatectl                           # Status
timedatectl set-time "2025-01-15 10:30:00"  # Set time manually
timedatectl set-timezone Asia/Kolkata        # Set timezone
timedatectl list-timezones                   # Available timezones
timedatectl set-ntp true                     # Enable NTP sync
timedatectl set-ntp false                    # Disable NTP sync
```


---
