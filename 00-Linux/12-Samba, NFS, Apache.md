# 🗃️ Samba, NFS and Apache

## 🌐 1. Samba Server — Full Implementation

### 🔹 1.1 Samba Overview

Samba allows Linux to share files/printers with **Windows** clients using the **SMB/CIFS** protocol.

```bash
# Install:
yum install samba samba-client samba-common -y   # RHEL
apt install samba samba-common smbclient cifs-utils -y  # Ubuntu
```

### 🔹 1.2 Complete smb.conf

```bash
cat > /etc/samba/smb.conf << 'EOF'
[global]
    workgroup = WORKGROUP
    server string = Linux Samba Server %v
    netbios name = LINUXSERVER
    security = user                    # user, share, domain, ads
    map to guest = bad user            # Map unknown users to guest
    dns proxy = no
    log file = /var/log/samba/log.%m
    max log size = 1000
    logging = file

    # Performance:
    socket options = TCP_NODELAY IPTOS_LOWDELAY SO_RCVBUF=65536 SO_SNDBUF=65536
    read raw = yes
    write raw = yes

[homes]
    comment = Home Directories
    browseable = no
    writable = yes
    valid users = %S

[public]
    comment = Public Share (read-only)
    path = /opt/samba/public
    public = yes
    browseable = yes
    writable = no
    guest ok = yes

[shared]
    comment = Department Shared Folder
    path = /opt/samba/shared
    browseable = yes
    writable = yes
    valid users = @developers, alice, bob
    create mask = 0664
    directory mask = 0775
    force group = developers

[printers]
    comment = All Printers
    path = /var/spool/samba
    browseable = no
    printable = yes
EOF
```

### 🔹 1.3 Samba Setup Steps

```bash
# Step 1: Create directories:
mkdir -p /opt/samba/public /opt/samba/shared
chmod 755 /opt/samba/public
chmod 770 /opt/samba/shared
chown root:developers /opt/samba/shared

# Step 2: Create Linux users and Samba users:
useradd -M -s /sbin/nologin alice       # -M = no home dir
smbpasswd -a alice                      # Set Samba password
smbpasswd -e alice                      # Enable Samba user

# Step 3: Validate config:
testparm                                # Test smb.conf

# Step 4: Start Samba:
systemctl enable --now smbd nmbd

# Step 5: Firewall:
firewall-cmd --permanent --add-service=samba
firewall-cmd --reload

# Step 6: SELinux for Samba (RHEL):
setsebool -P samba_enable_home_dirs on
setsebool -P samba_export_all_rw on
chcon -R -t samba_share_t /opt/samba/

# Step 7: Test from Linux:
smbclient -L //192.168.1.100 -U alice    # List shares
smbclient //192.168.1.100/shared -U alice # Connect to share

# Mount Samba share:
mount -t cifs //192.168.1.100/shared /mnt/smb -o username=alice,password=pass
# In /etc/fstab:
# //192.168.1.100/shared /mnt/smb cifs credentials=/etc/samba/creds,_netdev 0 0
```

---

## 🗃️ 2. NFS & Samba (File Sharing)

### 🔹 2.1 NFS — Network File System

```bash
# NFS Server setup:
apt install nfs-kernel-server          # Install NFS server (Ubuntu)
yum install nfs-utils                  # Install NFS (RHEL)

# Configure exports (/etc/exports):
cat /etc/exports
# /opt/shared        192.168.1.0/24(rw,sync,no_subtree_check)
# /home/public       *(ro,sync,no_root_squash)
# /data              10.0.0.5(rw,sync,root_squash)

# Export options:
# rw           → read-write
# ro           → read-only
# sync         → write synchronously (safe)
# async        → write asynchronously (fast but risky)
# no_root_squash → root on client = root on server (careful!)
# root_squash  → root on client = nobody on server (safer)
# no_subtree_check → disable subtree checking (recommended)

# Apply exports:
exportfs -a             # Export all shares
exportfs -r             # Re-export all shares (refresh)
exportfs -v             # List current exports

# Start NFS:
systemctl enable --now nfs-server   # RHEL
systemctl enable --now nfs-kernel-server  # Ubuntu

# NFS Client:
showmount -e 192.168.1.10           # List exports from server
mount -t nfs 192.168.1.10:/opt/shared /mnt/nfs  # Mount
mount -t nfs4 192.168.1.10:/opt/shared /mnt/nfs  # NFSv4

# Add to /etc/fstab:
# 192.168.1.10:/opt/shared  /mnt/nfs  nfs  defaults,_netdev  0  0
```

### 🔹 2.2 Samba — SMB/CIFS (Windows-compatible sharing)

```bash
# Install:
apt install samba samba-common-bin   # Ubuntu
yum install samba samba-client       # RHEL

# Configuration (/etc/samba/smb.conf):
cat /etc/samba/smb.conf
```

```ini
[global]
    workgroup = WORKGROUP
    server string = Linux File Server
    security = user
    map to guest = bad user

[shared]
    comment = Shared Folder
    path = /opt/shared
    browseable = yes
    writable = yes
    valid users = alice, @developers
    create mask = 0664
    directory mask = 0775

[public]
    comment = Public Folder (no auth needed)
    path = /opt/public
    browseable = yes
    guest ok = yes
    read only = yes
```

```bash
# Add Samba user (must be existing Linux user):
smbpasswd -a alice             # Add alice with Samba password
smbpasswd -e alice             # Enable user
smbpasswd -d alice             # Disable user

# Test config:
testparm                       # Validate smb.conf

# Start Samba:
systemctl enable --now smbd nmbd

# Mount from Linux:
mount -t cifs //192.168.1.10/shared /mnt/smb -o username=alice
# Or in /etc/fstab:
# //192.168.1.10/shared /mnt/smb cifs credentials=/etc/samba/creds,_netdev 0 0
```

---

## 🌐 3. HTTP Server — Apache httpd.conf

### 🔹 3.1 Apache httpd Configuration

```bash
# Install:
yum install httpd -y              # RHEL
apt install apache2 -y            # Ubuntu

# Main config file:
/etc/httpd/conf/httpd.conf        # RHEL
/etc/apache2/apache2.conf         # Ubuntu

# Key directives:
cat /etc/httpd/conf/httpd.conf
```

```apache
# /etc/httpd/conf/httpd.conf — key settings:

ServerRoot "/etc/httpd"
Listen 80                          # Port to listen on
Listen 443                         # HTTPS

ServerAdmin webmaster@example.com
ServerName www.example.com:80      # FQDN of server

# Document root:
DocumentRoot "/var/www/html"

<Directory "/var/www/html">
    Options Indexes FollowSymLinks  # Indexes=dir listing, remove for security
    AllowOverride All               # Allow .htaccess files
    Require all granted
</Directory>

# Log files:
ErrorLog "/var/log/httpd/error_log"
CustomLog "/var/log/httpd/access_log" combined
LogLevel warn

# Virtual Hosts:
<VirtualHost *:80>
    ServerName site1.example.com
    DocumentRoot /var/www/site1
    ErrorLog /var/log/httpd/site1-error.log
    CustomLog /var/log/httpd/site1-access.log combined
</VirtualHost>

<VirtualHost *:443>
    ServerName site1.example.com
    SSLEngine on
    SSLCertificateFile /etc/ssl/certs/site1.crt
    SSLCertificateKeyFile /etc/ssl/private/site1.key
    DocumentRoot /var/www/site1
</VirtualHost>

# Security settings:
ServerTokens Prod                  # Hide detailed version
ServerSignature Off                # No version in error pages
TraceEnable Off                    # Disable TRACE method
```

```bash
# Apache management:
systemctl enable --now httpd
apachectl configtest               # Test config before restart
apachectl -t                       # Same
apachectl restart                  # Restart
apachectl graceful                 # Graceful restart (no connection drop)

# Ubuntu:
a2ensite site1.conf                # Enable virtual host
a2dissite site1.conf               # Disable virtual host
a2enmod ssl                        # Enable module
a2dismod ssl                       # Disable module
apache2ctl configtest
```


---
