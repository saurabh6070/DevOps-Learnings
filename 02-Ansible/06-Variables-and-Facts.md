# 🔢 Variables and Facts

## 1. 🔢 Variables in Ansible

Variables make playbooks **dynamic and reusable**. Ansible supports multiple ways to define and use variables.

### 1.1 Inline Variables (in playbook)

```yaml
---
- name: Deploy Application
  hosts: webservers
  vars:
    app_name: "myapp"
    app_version: "2.1.0"
    app_dir: "/opt/{{ app_name }}"
    http_port: 8080

  tasks:
    - name: Create app directory
      file:
        path: "{{ app_dir }}"
        state: directory
```

### 1.2 External Variable Files

```yaml
# vars/app_vars.yml
app_name: myapp
db_host: 192.168.1.103
db_port: 5432
```

```yaml
# playbook.yml
---
- name: Deploy App
  hosts: webservers
  vars_files:
    - vars/app_vars.yml
  tasks:
    - name: Connect to DB at {{ db_host }}:{{ db_port }}
      debug:
        msg: "Connecting to {{ db_host }}"
```

### 1.3 Command-Line Variables (Extra Vars)

```bash
# Pass variables at runtime:
ansible-playbook playbook.yml -e "env=production version=2.1"
ansible-playbook playbook.yml --extra-vars "app_port=9090"

# From a JSON file:
ansible-playbook playbook.yml -e "@vars.json"
```

### 1.4 Registered Variables

Capture the output of a task for use in subsequent tasks.

```yaml
- name: Check disk space
  command: df -h
  register: disk_output

- name: Print disk info
  debug:
    msg: "{{ disk_output.stdout }}"

- name: Show return code
  debug:
    msg: "Exit code: {{ disk_output.rc }}"
```

### 1.5 Variable Precedence (Lowest to Highest)

```
1.  Command line values (e.g., -u user)
2.  Role defaults (defaults/main.yml)
3.  Inventory file variables
4.  Inventory group_vars/all
5.  Playbook group_vars/all
6.  Inventory host_vars
7.  Playbook host_vars
8.  Host facts (gathered by setup module)
9.  Play vars
10. Play vars_prompt
11. Play vars_files
12. Role vars (vars/main.yml)
13. Block vars
14. Task vars
15. include_vars
16. set_facts / registered vars
17. ✅ Extra vars (-e) — HIGHEST PRIORITY
```

---

## 2. 🔧 group_vars & host_vars

**group_vars** and **host_vars** are directories that store variables for groups and individual hosts, keeping variable definitions clean and organized.

### 2.1 Directory Structure

```
inventory/
├── hosts                     # Inventory file
├── group_vars/
│   ├── all.yml               # Variables for ALL hosts
│   ├── webservers.yml        # Variables for webservers group
│   ├── dbservers.yml         # Variables for dbservers group
│   └── webservers/           # Directory style (for large var sets)
│       ├── vars.yml
│       └── vault.yml         # Encrypted secrets for this group
└── host_vars/
    ├── web1.yml              # Variables specific to web1
    └── db1.yml               # Variables specific to db1
```

### 2.2 group_vars/all.yml

```yaml
# group_vars/all.yml — applies to every host
ntp_server: pool.ntp.org
timezone: UTC
admin_email: ops@company.com
log_level: info
```

### 2.3 group_vars/webservers.yml

```yaml
# group_vars/webservers.yml
http_port: 80
https_port: 443
web_root: /var/www/html
max_connections: 1000
```

### 2.4 host_vars/web1.yml

```yaml
# host_vars/web1.yml
ansible_host: 192.168.1.101
ansible_user: ubuntu
http_port: 8080      # Override group var for this specific host
server_role: primary
```

---

## 3. 🔍 Ansible Facts

**Facts** are system information automatically gathered by Ansible from managed nodes at the start of every playbook run using the `setup` module.

### 3.1 View All Facts

```bash
# Ad-hoc:
ansible all -m setup

# Filter facts:
ansible all -m setup -a "filter=ansible_distribution*"
ansible all -m setup -a "filter=ansible_memory_mb"
```

### 3.2 Common Facts

| Fact | Description | Example Value |
|------|-------------|--------------|
| `ansible_hostname` | Hostname of managed node | `web1` |
| `ansible_fqdn` | Fully qualified domain name | `web1.example.com` |
| `ansible_os_family` | OS family | `Debian`, `RedHat` |
| `ansible_distribution` | OS name | `Ubuntu`, `CentOS` |
| `ansible_distribution_version` | OS version | `22.04` |
| `ansible_architecture` | CPU architecture | `x86_64` |
| `ansible_processor_cores` | Number of CPU cores | `4` |
| `ansible_memtotal_mb` | Total RAM in MB | `8192` |
| `ansible_default_ipv4.address` | Primary IP address | `192.168.1.101` |
| `ansible_interfaces` | List of network interfaces | `['eth0', 'lo']` |
| `ansible_python_version` | Python version | `3.10.6` |

### 3.3 Using Facts in Playbooks

```yaml
- name: Print system info
  debug:
    msg: "Running {{ ansible_distribution }} {{ ansible_distribution_version }} on {{ ansible_hostname }}"

- name: Install correct package for OS
  package:
    name: "{{ 'apache2' if ansible_os_family == 'Debian' else 'httpd' }}"
    state: present
```

### 3.4 Custom Facts

You can create your own facts on managed nodes:

```bash
# On managed node, create a facts file:
mkdir -p /etc/ansible/facts.d
cat > /etc/ansible/facts.d/myapp.fact << EOF
[application]
version=2.1.0
environment=production
EOF
```

```yaml
# Access in playbook:
- debug:
    msg: "App version: {{ ansible_local.myapp.application.version }}"
```

### 3.5 Disabling Fact Gathering

```yaml
- name: Fast playbook (skip fact gathering)
  hosts: all
  gather_facts: no      # Speeds up playbook when facts not needed
  tasks:
    - name: Quick task
      command: echo "hello"
```

---
