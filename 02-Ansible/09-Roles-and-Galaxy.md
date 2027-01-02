# 🎭 Roles and Galaxy

## 1. 🎭 Ansible Roles

**Roles** provide a way to organize playbooks into **reusable, shareable units** with a standardized directory structure.

### 1.1 Role Directory Structure

```
roles/
└── webserver/
    ├── tasks/
    │   └── main.yml        ← Main task list
    ├── handlers/
    │   └── main.yml        ← Event-driven handlers
    ├── templates/
    │   └── nginx.conf.j2   ← Jinja2 templates
    ├── files/
    │   └── index.html      ← Static files to copy
    ├── vars/
    │   └── main.yml        ← Role-specific variables (high precedence)
    ├── defaults/
    │   └── main.yml        ← Default variables (low precedence, overridable)
    ├── meta/
    │   └── main.yml        ← Role metadata, dependencies
    └── README.md
```

### 1.2 Create a Role

```bash
# Automatically creates the directory structure:
ansible-galaxy role init webserver
```

### 1.3 Role Tasks (tasks/main.yml)

```yaml
---
- name: Install Nginx
  apt:
    name: nginx
    state: present
    update_cache: yes

- name: Deploy Nginx config
  template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf
  notify: Restart Nginx

- name: Ensure Nginx is started
  service:
    name: nginx
    state: started
    enabled: yes
```

### 1.4 Role Defaults (defaults/main.yml)

```yaml
---
# Overridable defaults
http_port: 80
https_port: 443
server_name: localhost
web_root: /var/www/html
```

### 1.5 Role Handlers (handlers/main.yml)

```yaml
---
- name: Restart Nginx
  service:
    name: nginx
    state: restarted

- name: Reload Nginx
  service:
    name: nginx
    state: reloaded
```

### 1.6 Using Roles in a Playbook

```yaml
---
- name: Configure Web Servers
  hosts: webservers
  become: yes
  roles:
    - webserver           # Use the role
    - { role: ssl, when: enable_ssl }   # Conditional role

- name: Configure DB Servers
  hosts: dbservers
  become: yes
  roles:
    - common
    - mysql
```

### 1.7 Role Dependencies (meta/main.yml)

```yaml
---
dependencies:
  - role: common
  - role: firewall
    vars:
      allowed_ports:
        - 80
        - 443
```

---

## 2. 🌌 Ansible Galaxy

**Ansible Galaxy** is a community hub for sharing, downloading, and reusing Ansible roles and collections.

🔗 https://galaxy.ansible.com

### 2.1 Install a Role

```bash
# Install a role:
ansible-galaxy role install geerlingguy.nginx

# Install specific version:
ansible-galaxy role install geerlingguy.nginx,3.0.0

# Install to a custom path:
ansible-galaxy role install geerlingguy.nginx -p ./roles/

# List installed roles:
ansible-galaxy role list
```

### 2.2 Install from requirements.yml

```yaml
# requirements.yml
roles:
  - name: geerlingguy.nginx
    version: 3.0.0
  - name: geerlingguy.mysql
  - src: https://github.com/myorg/my-role

collections:
  - name: community.general
  - name: amazon.aws
    version: ">=2.0"
```

```bash
ansible-galaxy install -r requirements.yml
```

### 2.3 Collections (Modern Approach)

Collections are the newer format that packages roles, modules, plugins together.

```bash
# Install a collection:
ansible-galaxy collection install community.general
ansible-galaxy collection install amazon.aws

# Use in playbook:
collections:
  - community.general
  - amazon.aws
```

### 2.4 Create and Publish Your Own Role

```bash
# Initialize:
ansible-galaxy role init my_custom_role

# Build and publish to Galaxy:
ansible-galaxy role import github_user repo_name
```

---
