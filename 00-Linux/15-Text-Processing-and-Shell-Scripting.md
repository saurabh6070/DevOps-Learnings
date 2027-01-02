# 📜 Text Processing and Shell Scripting

## 📝 1. Text Processing — grep, awk, sed

### 🔹 1.1 grep — Search Text

```bash
grep "error" /var/log/syslog          # Basic search
grep -i "error" /var/log/syslog       # Case-insensitive
grep -r "password" /etc/              # Recursive search
grep -n "error" file.txt              # Show line numbers
grep -c "error" file.txt              # Count matching lines
grep -v "info" file.log               # Invert — lines NOT matching
grep -w "err" file.log                # Whole word match
grep -l "error" /var/log/*.log        # Only list filenames
grep -L "error" /var/log/*.log        # Files NOT containing match
grep -A 3 "ERROR" file.log            # 3 lines After match
grep -B 3 "ERROR" file.log            # 3 lines Before match
grep -C 3 "ERROR" file.log            # 3 lines Context (before + after)
grep -m 5 "error" file.log            # Only first 5 matches

# Extended regex:
grep -E "error|warning|critical" file.log      # OR
grep -E "^[0-9]{4}-[0-9]{2}" file.log          # Date pattern
egrep "error|warning" file.log                 # Same as grep -E

# Fixed strings (faster for plain text):
grep -F "exact.string" file.txt
fgrep "exact.string" file.txt
```

### 🔹 1.2 awk — Pattern Processing

```bash
# Basic usage:
awk '{print $1}' file.txt              # Print 1st column
awk '{print $1, $3}' file.txt          # Print 1st and 3rd columns
awk '{print NR, $0}' file.txt          # Print line number + line
awk 'NR==5' file.txt                   # Print line 5
awk 'NR>=5 && NR<=10' file.txt         # Print lines 5-10

# Field separator:
awk -F: '{print $1}' /etc/passwd       # Use : as separator
awk -F, '{print $2}' data.csv          # CSV column 2
awk -F'\t' '{print $3}' data.tsv       # Tab-separated

# Conditions:
awk '$3 > 1000' /etc/passwd            # UID > 1000
awk '/nginx/ {print}' /var/log/syslog  # Lines matching pattern
awk '$5 == "root"' file.txt            # Exact match on field 5

# Math and calculations:
awk '{sum += $3} END {print "Total:", sum}' data.txt   # Sum column
awk 'END {print NR}' file.txt          # Count lines
awk '{count++} END {print count}' file.txt

# Built-in variables:
# NR = current record (line) number
# NF = number of fields in current record
# FS = field separator (default: whitespace)
# OFS = output field separator
# $0 = entire line, $1 = field 1, $NF = last field

# Formatting:
awk '{printf "%-10s %5.2f\n", $1, $2}' data.txt  # Formatted output

# Practical examples:
awk -F: '$3 >= 1000 {print $1}' /etc/passwd        # List regular users
awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -rn | head  # Top IPs
df -h | awk 'NR>1 {print $5, $6}' | sort -rn      # Disk usage sorted
```

### 🔹 1.3 sed — Stream Editor

```bash
# Basic substitution:
sed 's/old/new/' file.txt              # Replace first occurrence per line
sed 's/old/new/g' file.txt            # Replace ALL occurrences
sed 's/old/new/gi' file.txt           # Global, case-insensitive
sed 's/old/new/2' file.txt            # Replace 2nd occurrence only

# In-place editing:
sed -i 's/old/new/g' file.txt         # Edit file in place
sed -i.bak 's/old/new/g' file.txt     # Edit + create .bak backup

# Delete lines:
sed '/pattern/d' file.txt             # Delete lines matching pattern
sed '5d' file.txt                     # Delete line 5
sed '5,10d' file.txt                  # Delete lines 5-10
sed '/^$/d' file.txt                  # Delete empty lines
sed '/^#/d' file.txt                  # Delete comment lines

# Print specific lines:
sed -n '5p' file.txt                  # Print line 5
sed -n '5,10p' file.txt               # Print lines 5-10
sed -n '/pattern/p' file.txt          # Print matching lines

# Insert/append lines:
sed '5i\New line here' file.txt       # Insert before line 5
sed '5a\New line here' file.txt       # Append after line 5
sed '/pattern/a\New text' file.txt    # Append after matching line

# Practical examples:
sed -i 's/PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
sed '/^#/d;/^$/d' /etc/nginx/nginx.conf    # Remove comments and blank lines
sed 's/[[:space:]]*$//' file.txt            # Remove trailing whitespace
```

### 🔹 1.4 Other Text Tools

```bash
# sort:
sort file.txt                         # Alphabetical sort
sort -r file.txt                      # Reverse sort
sort -n file.txt                      # Numeric sort
sort -k2 file.txt                     # Sort by 2nd column
sort -t: -k3 -n /etc/passwd           # Sort passwd by UID (3rd field)
sort -u file.txt                      # Sort + remove duplicates

# uniq:
uniq file.txt                         # Remove consecutive duplicates
uniq -c file.txt                      # Count occurrences
uniq -d file.txt                      # Only show duplicates
sort file.txt | uniq -c | sort -rn    # Word/line frequency

# cut:
cut -d: -f1 /etc/passwd               # Field 1 with : delimiter
cut -d, -f2,4 data.csv                # Fields 2 and 4
cut -c1-10 file.txt                   # Characters 1-10

# tr:
echo "Hello" | tr 'a-z' 'A-Z'         # Lowercase to uppercase
cat file.txt | tr -d '\r'             # Remove carriage returns
cat file.txt | tr -s ' '             # Squeeze multiple spaces

# wc:
wc -l file.txt                        # Line count
wc -w file.txt                        # Word count
wc -c file.txt                        # Byte count
wc -m file.txt                        # Character count

# xargs:
find . -name "*.log" | xargs rm -f           # Delete found files
cat hosts.txt | xargs -I{} ping -c1 {}       # Ping each host
ls *.txt | xargs -P 4 gzip                   # Parallel gzip (4 jobs)
```

---

## 📜 2. Shell Scripting

### 🔹 2.1 Script Basics

```bash
#!/bin/bash
# Shebang line — tells OS which interpreter to use
# #!/bin/sh   → POSIX sh (more portable)
# #!/bin/bash → bash (more features)
# #!/usr/bin/env bash → finds bash in PATH (portable)

# Make script executable:
chmod +x script.sh
./script.sh              # Run script

# Run without execute permission:
bash script.sh
sh script.sh
source script.sh         # Run in current shell (shares variables)
```

### 🔹 2.2 Variables and Input

```bash
#!/bin/bash

# Variables:
name="Alice"
age=30
echo "Name: $name, Age: $age"

# Command substitution:
today=$(date +%Y-%m-%d)
files=$(ls /etc/*.conf | wc -l)
echo "Today: $today, Config files: $files"

# User input:
read -p "Enter your name: " username
read -s -p "Enter password: " pass   # -s = silent (no echo)
echo ""
echo "Hello, $username!"

# Script arguments:
echo "Script: $0"
echo "First arg: $1"
echo "All args: $@"
echo "Arg count: $#"
```

### 🔹 2.3 Conditionals

```bash
#!/bin/bash

# if/elif/else:
if [ $age -gt 18 ]; then
    echo "Adult"
elif [ $age -eq 18 ]; then
    echo "Just turned adult"
else
    echo "Minor"
fi

# Test operators:
# -eq  equal           -ne  not equal
# -lt  less than       -le  less or equal
# -gt  greater than    -ge  greater or equal
# -z   empty string    -n   non-empty string
# =    string equal    !=   string not equal
# -f   file exists     -d   directory exists
# -e   path exists     -r   readable
# -w   writable        -x   executable
# -s   file not empty  -L   is symbolic link

# File tests:
if [ -f "/etc/nginx/nginx.conf" ]; then
    echo "Nginx config exists"
fi

if [ -d "/opt/app" ]; then
    echo "App directory exists"
else
    mkdir -p /opt/app
fi

# String tests:
if [ "$name" = "Alice" ]; then
    echo "Hello Alice!"
fi

if [ -z "$name" ]; then
    echo "Name is empty!"
fi

# [[ ]] — bash extended test (supports regex, &&, ||):
if [[ "$name" == Al* ]]; then
    echo "Name starts with Al"
fi

if [[ $age -gt 18 && $name == "Alice" ]]; then
    echo "Adult Alice!"
fi

# Ternary-style:
[ $age -gt 18 ] && echo "Adult" || echo "Minor"
```

### 🔹 2.4 Loops

```bash
#!/bin/bash

# for loop:
for i in 1 2 3 4 5; do
    echo "Number: $i"
done

for i in {1..10}; do
    echo "Item $i"
done

for i in $(seq 1 5 100); do   # seq start step end
    echo "Step: $i"
done

for file in /etc/*.conf; do
    echo "Processing: $file"
done

# C-style for loop:
for ((i=0; i<10; i++)); do
    echo "i = $i"
done

# while loop:
count=0
while [ $count -lt 5 ]; do
    echo "Count: $count"
    ((count++))
done

# Read file line by line:
while IFS= read -r line; do
    echo "Line: $line"
done < /etc/hosts

# until loop:
until [ $count -ge 5 ]; do
    echo "Count: $count"
    ((count++))
done
```

### 🔹 2.5 Functions

```bash
#!/bin/bash

# Define function:
greet() {
    local name=$1              # local = function-scoped variable
    echo "Hello, $name!"
    return 0
}

# Call function:
greet "Alice"
greet "Bob"

# Function with return value:
get_users() {
    cat /etc/passwd | cut -d: -f1
}
users=$(get_users)

# More complex function:
check_service() {
    local service=$1
    if systemctl is-active --quiet "$service"; then
        echo "✅ $service is running"
        return 0
    else
        echo "❌ $service is not running"
        return 1
    fi
}

check_service nginx
check_service mysql
```

### 🔹 2.6 Error Handling

```bash
#!/bin/bash

# Exit on error:
set -e              # Exit script if any command fails
set -u              # Exit on undefined variable
set -o pipefail     # Catch errors in pipes
set -euo pipefail   # All three combined (recommended for scripts)

# Check exit status:
if ! cp /etc/hosts /backup/; then
    echo "ERROR: Failed to backup hosts file" >&2
    exit 1
fi

# Trap errors:
trap 'echo "Error on line $LINENO"' ERR
trap 'cleanup' EXIT        # Run cleanup function on exit

cleanup() {
    rm -f /tmp/tmpfile
    echo "Cleanup done"
}

# Error message and exit:
error_exit() {
    echo "ERROR: $1" >&2
    exit 1
}

[ -f "/etc/nginx/nginx.conf" ] || error_exit "Nginx config not found!"
```

### 🔹 2.7 Practical Script Examples

```bash
#!/bin/bash
# System Health Check Script

set -euo pipefail

THRESHOLD_CPU=80
THRESHOLD_MEM=85
THRESHOLD_DISK=90
LOG="/var/log/health-check.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG"
}

check_cpu() {
    local cpu_usage
    cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)
    if (( $(echo "$cpu_usage > $THRESHOLD_CPU" | bc -l) )); then
        log "WARNING: CPU usage is ${cpu_usage}%"
    else
        log "OK: CPU usage is ${cpu_usage}%"
    fi
}

check_memory() {
    local mem_usage
    mem_usage=$(free | awk '/^Mem/ {printf "%.0f", $3/$2 * 100}')
    if [ "$mem_usage" -gt "$THRESHOLD_MEM" ]; then
        log "WARNING: Memory usage is ${mem_usage}%"
    else
        log "OK: Memory usage is ${mem_usage}%"
    fi
}

check_disk() {
    while IFS= read -r line; do
        local usage mount
        usage=$(echo "$line" | awk '{print $5}' | tr -d '%')
        mount=$(echo "$line" | awk '{print $6}')
        if [ "$usage" -gt "$THRESHOLD_DISK" ]; then
            log "WARNING: Disk $mount is ${usage}% full"
        fi
    done < <(df -h | tail -n +2)
}

check_services() {
    for service in nginx mysql sshd; do
        if systemctl is-active --quiet "$service"; then
            log "OK: $service is running"
        else
            log "CRITICAL: $service is not running!"
        fi
    done
}

log "=== Health Check Started ==="
check_cpu
check_memory
check_disk
check_services
log "=== Health Check Complete ==="
```
---

---
