# 🏷️ Tags and Execution Strategies

## 1. 🏷️ Tags in Ansible

**Tags** allow you to run or skip **specific parts** of a playbook without running the entire thing.

### 1.1 Adding Tags

```yaml
tasks:
  - name: Install packages
    apt:
      name: nginx
      state: present
    tags:
      - install
      - packages

  - name: Configure Nginx
    template:
      src: nginx.conf.j2
      dest: /etc/nginx/nginx.conf
    tags:
      - configure
      - nginx

  - name: Start Nginx
    service:
      name: nginx
      state: started
    tags:
      - start
      - services
```

### 1.2 Using Tags When Running Playbooks

```bash
# Run only tasks tagged 'install':
ansible-playbook playbook.yml --tags "install"

# Run multiple tags:
ansible-playbook playbook.yml --tags "install,configure"

# Skip specific tags:
ansible-playbook playbook.yml --skip-tags "start"

# List all tags in a playbook:
ansible-playbook playbook.yml --list-tags
```

### 1.3 Special Tags

```bash
# Run all tasks (including those with 'never' tag):
ansible-playbook playbook.yml --tags "all"

# Always run (even with --tags):
tags: always

# Never run (unless explicitly called):
tags: never
```

---

## 2. 🚀 Ansible Execution Strategies

### 2.1 Serial Execution (Rolling Updates)

```yaml
- name: Rolling update of web servers
  hosts: webservers
  serial: 2          # Update 2 hosts at a time (safe rolling update)
  tasks:
    - name: Remove from load balancer
      uri:
        url: "{{ lb_url }}/remove/{{ inventory_hostname }}"

    - name: Update application
      apt:
        name: myapp
        state: latest

    - name: Re-add to load balancer
      uri:
        url: "{{ lb_url }}/add/{{ inventory_hostname }}"
```

```yaml
serial: "30%"    # Update 30% of hosts at a time
serial:
  - 1            # Update 1 host first (canary)
  - 5            # Then 5 hosts
  - "50%"        # Then 50% of remaining
```

### 2.2 Execution Strategy Plugin

```yaml
- name: Faster playbook
  hosts: all
  strategy: free          # Each host runs independently (faster)
  # strategy: linear      # Default: all hosts complete each task before next
  tasks:
    - name: Update packages
      apt:
        upgrade: dist
```

### 2.3 Async Tasks

Run long-running tasks asynchronously:

```yaml
- name: Start long backup job
  command: /opt/backup.sh
  async: 3600        # Max time (seconds) to wait
  poll: 30           # Check every 30 seconds (0 = fire and forget)
  register: backup_job

- name: Wait for backup to complete
  async_status:
    jid: "{{ backup_job.ansible_job_id }}"
  register: job_result
  until: job_result.finished
  retries: 60
  delay: 30
```

---
