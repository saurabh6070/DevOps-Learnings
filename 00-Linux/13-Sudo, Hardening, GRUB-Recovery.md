# 🔒 Security Hardening, Backup, Performance, and Scripting

Covers hardening, backup, performance tuning, and shell scripting in Linux.

## 🔒 1. sudo and visudo — Privilege Management

### 🔹 1.1 sudo — Superuser Do

```bash
# Run single command as root:
sudo command
sudo apt update

# Run as specific user:
sudo -u alice command
sudo -u www-data /opt/app/restart.sh

# Open root shell:
sudo -i                    # Login shell (sources root's profile)
sudo -s                    # Shell (inherits current environment)
sudo bash                  # Same as -s

# Run last command with sudo:
sudo !!

# Sudo without password (if configured):
sudo -n command            # Non-interactive (fail if password needed)

# List your sudo permissions:
sudo -l                    # What can current user sudo?
sudo -l -U alice           # What can alice sudo? (root only)

# Sudo timeout:
sudo -k                    # Invalidate cached credentials
sudo -v                    # Validate (refresh) cached credentials

# Switch to another user permanently:
su alice                   # Switch (needs alice's password)
su -                       # Switch to root (needs root password)
su - alice                 # Login shell as alice
```

### 🔹 1.2 visudo — Safe Sudoers Editor

```bash
# ALWAYS use visudo — it validates syntax before saving!
visudo                     # Edit /etc/sudoers
visudo -f /etc/sudoers.d/alice  # Edit a specific drop-in file
```

```bash
# /etc/sudoers syntax:
# user  HOST=(runas_user:runas_group)  [NOPASSWD:]  commands
#
# Aliases:
User_Alias    ADMINS = alice, bob, carol
Cmnd_Alias    NETWORKING = /sbin/ifconfig, /sbin/route, /sbin/ip
Cmnd_Alias    SERVICES = /usr/bin/systemctl start *, /usr/bin/systemctl stop *

# Allow full root access:
alice   ALL=(ALL:ALL) ALL
%sudo   ALL=(ALL:ALL) ALL              # Group sudo

# Allow without password:
alice   ALL=(ALL) NOPASSWD: ALL        # Everything, no password
bob     ALL=(ALL) NOPASSWD: /sbin/reboot   # Only reboot

# Allow specific commands:
carol   ALL=(ALL) /usr/bin/apt install, /usr/bin/apt update
deploy  ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart nginx

# Allow aliases:
ADMINS  ALL=(ALL) NETWORKING, SERVICES

# Secure defaults:
Defaults env_reset                     # Clean environment
Defaults mail_badpass                  # Email on bad password
Defaults secure_path="..."             # Secure PATH for sudo
Defaults timestamp_timeout=5          # Cache credentials for 5 min
Defaults requiretty                    # Must have TTY (prevents remote sudo)
```

```bash
# Drop-in files (preferred over editing main sudoers):
ls /etc/sudoers.d/
cat > /etc/sudoers.d/alice << 'EOF'
alice ALL=(ALL) NOPASSWD: /sbin/reboot, /sbin/shutdown
EOF
chmod 440 /etc/sudoers.d/alice
```

---

## 🔒 2. Linux Security & Hardening

Security hardening is the process of reducing risk by tightening access, monitoring activity, and limiting attack surfaces. These practices help protect Linux systems from misconfiguration, abuse, and common threats.

### 🔹 2.1 Security Audit Tools

```bash
# lynis — security auditing:
lynis audit system              # Full system audit
lynis audit system --quick      # Quick scan

# chkrootkit — rootkit detection:
chkrootkit                      # Scan for rootkits

# rkhunter — rootkit hunter:
rkhunter --check                # Scan system
rkhunter --update               # Update database

# auditd — kernel audit system:
systemctl start auditd
auditctl -l                     # List active audit rules
auditctl -a always,exit -F path=/etc/passwd -F perm=wa  # Audit passwd changes
ausearch -f /etc/passwd         # Search audit logs for file

# fail2ban — brute force protection:
systemctl status fail2ban
fail2ban-client status          # Overview of all jails
fail2ban-client status sshd     # SSH jail status
fail2ban-client set sshd unbanip 10.0.0.5  # Unban IP
```

### 🔹 2.2 SELinux (RHEL/CentOS)

```bash
# SELinux status:
getenforce                      # Enforcing / Permissive / Disabled
sestatus                        # Detailed status

# Modes:
setenforce 1                    # Set Enforcing (temporary)
setenforce 0                    # Set Permissive (temporary)

# Permanent change (/etc/selinux/config):
# SELINUX=enforcing
# SELINUX=permissive
# SELINUX=disabled

# Context:
ls -Z file.txt                  # View SELinux context
ps -eZ | grep nginx             # Process context
chcon -t httpd_sys_content_t /var/www/html/  # Change context
restorecon -Rv /var/www/html/   # Restore default context

# Boolean settings:
getsebool -a                    # All booleans
setsebool -P httpd_can_network_connect on   # Allow nginx to connect to network

# Troubleshooting:
ausearch -m avc -ts recent      # Recent SELinux denials
sealert -a /var/log/audit/audit.log  # Analyze and suggest fixes
```

### 🔹 2.3 AppArmor (Ubuntu/Debian)

```bash
# AppArmor status:
aa-status                       # Status and loaded profiles
apparmor_status                 # Same

# Profile modes:
aa-enforce /etc/apparmor.d/usr.sbin.nginx   # Enforce mode
aa-complain /etc/apparmor.d/usr.sbin.nginx  # Complain mode (log only)
aa-disable /etc/apparmor.d/usr.sbin.nginx   # Disable profile

# Reload:
apparmor_parser -r /etc/apparmor.d/usr.sbin.nginx
```

### 🔹 2.4 System Hardening Checklist

> 🔗 **Where these sections are now:** SSH is in [lesson 09](09-SSH.md) and the firewall in [lesson 10](10-Firewall-and-Routing.md). The section numbers in the comments below come from an older version of the notes.

```bash
# 1. Keep system updated:
apt update && apt upgrade -y

# 2. Disable unnecessary services:
systemctl disable bluetooth
systemctl disable cups         # Printing service

# 3. Secure SSH (see section 13.4)

# 4. Configure firewall (see section 12)

# 5. Secure kernel parameters (/etc/sysctl.conf):
# Disable IP forwarding (if not a router):
net.ipv4.ip_forward = 0
# Ignore ICMP broadcasts:
net.ipv4.icmp_echo_ignore_broadcasts = 1
# Enable SYN flood protection:
net.ipv4.tcp_syncookies = 1
# Ignore bogus ICMP responses:
net.ipv4.icmp_ignore_bogus_error_responses = 1
# Apply changes:
sysctl -p

# 6. Remove unnecessary packages:
apt autoremove --purge

# 7. Set correct file permissions:
chmod 644 /etc/passwd
chmod 640 /etc/shadow
chmod 644 /etc/group

# 8. Check for SUID/SGID files:
find / -perm /4000 -type f 2>/dev/null   # SUID files
find / -perm /2000 -type f 2>/dev/null   # SGID files

# 9. Lock unused user accounts:
passwd -l sync
passwd -l news
# Or remove login shell:
usermod -s /sbin/nologin sync

# 10. Enable auditd:
systemctl enable --now auditd
```
---

## 🔐 3. GRUB2 Password — Recovery When Password Forgotten

### 🔹 3.1 Reset Root Password via GRUB

```bash
# When you forget root password:

# Step 1: Reboot the system
# Step 2: At GRUB menu, press 'e' to edit the selected entry
# Step 3: Find the line starting with 'linux' or 'linux16'
# Step 4: At end of that line, remove 'rhgb quiet' and add:
#         rd.break        (RHEL/CentOS)
#         init=/bin/bash  (Ubuntu/Debian)
# Step 5: Press Ctrl+X or F10 to boot
```

**For RHEL/CentOS (rd.break method):**
```bash
# Now in emergency shell — root filesystem mounted read-only at /sysroot
mount -o remount,rw /sysroot    # Remount as read-write
chroot /sysroot                 # Change root to actual system
passwd root                     # Set new root password
touch /.autorelabel             # Relabel SELinux contexts
exit                            # Exit chroot
exit                            # Exit shell → system reboots
```

**For Ubuntu/Debian:**
```bash
# Add to GRUB: rw init=/bin/bash
# After boot:
mount -o remount,rw /           # Already rw
passwd root
exec /sbin/init                 # Or just reboot -f
```

### 🔹 3.2 GRUB2 Password Protection

```bash
# Protect GRUB menu from editing:
grub2-setpassword                          # Set GRUB password (RHEL)
# Ubuntu:
grub-mkpasswd-pbkdf2                       # Generate hash

# Add to /etc/grub.d/40_custom:
cat >> /etc/grub.d/40_custom << 'EOF'
set superusers="admin"
password_pbkdf2 admin <HASH FROM ABOVE>
EOF

# Regenerate GRUB config:
grub2-mkconfig -o /boot/grub2/grub.cfg    # RHEL (BIOS)
grub2-mkconfig -o /boot/efi/EFI/centos/grub.cfg  # RHEL (UEFI)
update-grub                                # Ubuntu
```

### 🔹 3.3 /etc/rc.local — Legacy Startup Scripts

```bash
# /etc/rc.local runs at end of boot process (all targets reached):
cat /etc/rc.local
```

```bash
#!/bin/bash
# /etc/rc.local — Commands run after system startup

# Mount additional drives:
mount /dev/sdb1 /mnt/data

# Start custom service:
/opt/myapp/start.sh &

# Set kernel parameters:
echo 1 > /proc/sys/net/ipv4/ip_forward

# Custom network rules:
iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE

exit 0
```

```bash
# Enable rc.local (it's disabled by default on modern systemd):
chmod +x /etc/rc.local
systemctl enable rc-local
systemctl start rc-local
systemctl status rc-local
```


> 💡 **Modern alternative:** Create a proper systemd service unit file instead of using rc.local. rc.local is legacy and may not work on all distributions.


---
