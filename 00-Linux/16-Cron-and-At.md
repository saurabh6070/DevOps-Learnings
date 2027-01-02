# ⏰ Scheduling with Cron and At

## 📌 ⏰ 46. Scheduling Tasks — Cron & At

### 🔹 46.1 cron — Recurring Jobs

```bash
# Edit crontab:
crontab -e              # Edit current user's crontab
crontab -l              # List current user's crontab
crontab -r              # Remove current user's crontab
crontab -u alice -e     # Edit alice's crontab (root only)
crontab -u alice -l     # View alice's crontab

# System crontabs:
cat /etc/crontab        # System crontab (includes username field)
ls /etc/cron.d/         # Drop-in cron files
ls /etc/cron.hourly/    # Scripts run hourly
ls /etc/cron.daily/     # Scripts run daily
ls /etc/cron.weekly/    # Scripts run weekly
ls /etc/cron.monthly/   # Scripts run monthly
```

**Crontab Syntax:**

```
* * * * * command
│ │ │ │ │
│ │ │ │ └── Day of week (0-7, 0=Sunday, 7=Sunday)
│ │ │ └──── Month (1-12)
│ │ └────── Day of month (1-31)
│ └──────── Hour (0-23)
└────────── Minute (0-59)

Special characters:
*  = every value
,  = list of values:  1,3,5
-  = range:           1-5
/  = step:            */5 (every 5 units)
```

```bash
# Crontab examples:
# Run every minute:
* * * * * /opt/check.sh

# Run every 5 minutes:
*/5 * * * * /opt/healthcheck.sh

# Run at 2:30 AM daily:
30 2 * * * /opt/backup.sh

# Run at 6 AM Monday-Friday:
0 6 * * 1-5 /opt/morning-report.sh

# Run on 1st of every month at midnight:
0 0 1 * * /opt/monthly-cleanup.sh

# Run every Sunday at 3 AM:
0 3 * * 0 /opt/weekly-backup.sh

# Redirect output:
*/5 * * * * /opt/check.sh >> /var/log/check.log 2>&1

# Special strings (instead of 5 asterisks):
@reboot   /opt/start.sh          # Run once at startup
@daily    /opt/daily.sh          # Same as 0 0 * * *
@weekly   /opt/weekly.sh         # Same as 0 0 * * 0
@monthly  /opt/monthly.sh        # Same as 0 0 1 * *
@hourly   /opt/hourly.sh         # Same as 0 * * * *
```

### 🔹 46.2 at — One-Time Scheduled Jobs

```bash
# Schedule a one-time command:
at 10:30                         # Type commands, Ctrl+D to save
at 10:30 tomorrow                # Tomorrow at 10:30
at 2:00 AM July 25               # Specific date
at now + 2 hours                 # Relative time
at now + 30 minutes

# Example:
echo "/opt/backup.sh" | at 2:00 AM
at midnight <<< "/opt/cleanup.sh"

# View/manage at jobs:
atq                              # List pending jobs
at -l                            # Same as atq
atrm 5                           # Remove job #5
at -c 5                          # Show contents of job #5

# Enable/disable at for users:
cat /etc/at.allow                # Users allowed to use at
cat /etc/at.deny                 # Users denied at access
```

### 🔹 46.3 systemd Timers (Modern Alternative)

```bash
# List timers:
systemctl list-timers            # All active timers
systemctl list-timers --all      # Including inactive

# Example timer unit (/etc/systemd/system/backup.timer):
# [Unit]
# Description=Daily Backup Timer
#
# [Timer]
# OnCalendar=daily
# Persistent=true
#
# [Install]
# WantedBy=timers.target

systemctl enable --now backup.timer
```
---
