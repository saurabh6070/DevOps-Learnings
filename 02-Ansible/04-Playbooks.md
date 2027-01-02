# 📜 Ansible Playbooks

## 1. 📜 Ansible Playbooks

A **Playbook** is a YAML file that defines a set of automation tasks to be executed on managed nodes. It's the heart of Ansible automation.

### 1.1 Playbook Structure

```yaml
---
- name: Configure Web Server          # Play name (human readable)
  hosts: webservers                   # Target group from inventory
  become: yes                         # Privilege escalation (sudo)
  become_user: root                   # Become this user

  vars:
    http_port: 80
    app_dir: /var/www/html

  tasks:
    - name: Install Nginx             # Task name
      apt:                            # Module
        name: nginx
        state: present
        update_cache: yes

    - name: Start and enable Nginx
      service:
        name: nginx
        state: started
        enabled: yes

    - name: Copy website files
      copy:
        src: ./files/index.html
        dest: /var/www/html/index.html
        mode: '0644'
```

### 1.2 Running a Playbook

```bash
# Basic run:
ansible-playbook playbook.yml

# With custom inventory:
ansible-playbook -i inventory/hosts playbook.yml

# Dry run (check mode):
ansible-playbook playbook.yml --check

# Show file diffs:
ansible-playbook playbook.yml --diff

# Verbose output:
ansible-playbook playbook.yml -v       # level 1
ansible-playbook playbook.yml -vvv     # level 3 (very detailed)

# Run specific tags only:
ansible-playbook playbook.yml --tags "install"

# Skip specific tags:
ansible-playbook playbook.yml --skip-tags "deploy"

# Limit to specific hosts:
ansible-playbook playbook.yml --limit web1

# Ask for sudo password:
ansible-playbook playbook.yml --ask-become-pass
```

### 1.3 Multi-Play Playbook

```yaml
---
- name: Install Web Servers
  hosts: webservers
  become: yes
  tasks:
    - name: Install Nginx
      apt:
        name: nginx
        state: present

- name: Configure Database Servers
  hosts: dbservers
  become: yes
  tasks:
    - name: Install MySQL
      apt:
        name: mysql-server
        state: present
```

### 1.4 Common Modules in Playbooks

| Module | Purpose | Example |
|--------|---------|---------|
| `apt` / `yum` | Package management | Install/remove packages |
| `service` | Service management | Start/stop/enable services |
| `copy` | Copy files | Copy local files to remote |
| `template` | Deploy Jinja2 templates | Dynamic config files |
| `file` | File/directory management | Create/delete files, set permissions |
| `user` | User management | Create/delete users |
| `lineinfile` | Edit file lines | Add/modify specific lines in files |
| `command` / `shell` | Run commands | Execute arbitrary commands |
| `git` | Git operations | Clone/pull repositories |
| `docker_container` | Docker management | Manage containers |
| `uri` | HTTP requests | API calls, health checks |
| `debug` | Print messages | Output variable values |
| `set_fact` | Set variables | Define computed variables |
| `include_tasks` | Include task files | Modular task files |

---
