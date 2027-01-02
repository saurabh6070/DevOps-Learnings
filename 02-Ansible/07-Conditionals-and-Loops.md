# 🔀 Conditionals and Loops

## 1. 🔀 Conditionals

**Conditionals** control whether a task executes based on a condition using the `when` keyword.

### 1.1 Basic when

```yaml
- name: Install Apache on Debian systems
  apt:
    name: apache2
    state: present
  when: ansible_os_family == "Debian"

- name: Install Apache on RedHat systems
  yum:
    name: httpd
    state: present
  when: ansible_os_family == "RedHat"
```

### 1.2 Multiple Conditions

```yaml
# AND condition:
- name: Task runs only on Ubuntu 22.04
  debug:
    msg: "Ubuntu 22.04 detected"
  when:
    - ansible_distribution == "Ubuntu"
    - ansible_distribution_version == "22.04"

# OR condition:
- name: Task runs on Ubuntu or Debian
  apt:
    name: nginx
    state: present
  when: ansible_distribution == "Ubuntu" or ansible_distribution == "Debian"
```

### 1.3 Conditionals with Registered Variables

```yaml
- name: Check if Nginx is installed
  command: nginx -v
  register: nginx_check
  ignore_errors: yes

- name: Install Nginx only if not present
  apt:
    name: nginx
    state: present
  when: nginx_check.rc != 0
```

### 1.4 Conditionals with Variables

```yaml
vars:
  env: "production"
  deploy_app: true

tasks:
  - name: Deploy only in production
    copy:
      src: app.tar.gz
      dest: /opt/app/
    when: env == "production" and deploy_app

  - name: Run only if variable is defined
    debug:
      msg: "{{ my_var }}"
    when: my_var is defined

  - name: Run only if list is not empty
    debug:
      msg: "List has items"
    when: my_list | length > 0
```

---

## 2. 🔁 Loops

**Loops** allow you to repeat a task with different values, avoiding repetitive code.

### 2.1 Basic Loop (loop)

```yaml
# Install multiple packages:
- name: Install required packages
  apt:
    name: "{{ item }}"
    state: present
  loop:
    - nginx
    - git
    - curl
    - vim
    - python3
```

### 2.2 Loop with Dictionaries

```yaml
- name: Create multiple users
  user:
    name: "{{ item.name }}"
    shell: "{{ item.shell }}"
    groups: "{{ item.groups }}"
    state: present
  loop:
    - { name: "alice", shell: "/bin/bash", groups: "sudo" }
    - { name: "bob",   shell: "/bin/sh",   groups: "docker" }
    - { name: "carol", shell: "/bin/bash", groups: "www-data" }
```

### 2.3 Loop with Files

```yaml
- name: Copy multiple config files
  copy:
    src: "{{ item.src }}"
    dest: "{{ item.dest }}"
    mode: "{{ item.mode }}"
  loop:
    - { src: "nginx.conf",  dest: "/etc/nginx/nginx.conf",      mode: "0644" }
    - { src: "app.conf",    dest: "/etc/nginx/sites-available/", mode: "0644" }
```

### 2.4 Loop with Index

```yaml
- name: Print items with index
  debug:
    msg: "Item {{ index }}: {{ item }}"
  loop:
    - apple
    - banana
    - cherry
  loop_control:
    index_var: index
```

### 2.5 with_items (Legacy — still works)

```yaml
# Old syntax (still valid, use loop for new playbooks):
- name: Install packages
  apt:
    name: "{{ item }}"
    state: present
  with_items:
    - nginx
    - git
```

### 2.6 Looping over Registered Variable

```yaml
- name: Get list of files
  find:
    paths: /tmp
    patterns: "*.log"
  register: log_files

- name: Delete old log files
  file:
    path: "{{ item.path }}"
    state: absent
  loop: "{{ log_files.files }}"
```

---
