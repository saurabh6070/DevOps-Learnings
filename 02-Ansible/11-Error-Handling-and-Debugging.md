# 💥 Error Handling and Debugging

## 1. 💥 Error Handling

Production playbooks need robust error handling to prevent partial failures and provide clear feedback.

### 1.1 ignore_errors

```yaml
- name: Try to stop a service (may not exist)
  service:
    name: old-service
    state: stopped
  ignore_errors: yes         # Continue even if this fails
```

### 1.2 failed_when

Define custom failure conditions:

```yaml
- name: Run deployment script
  command: /opt/deploy.sh
  register: deploy_result
  failed_when:
    - deploy_result.rc != 0
    - "'ERROR' in deploy_result.stdout"
```

### 1.3 changed_when

Control when a task is marked as "changed":

```yaml
- name: Check application version
  command: /opt/app --version
  register: app_version
  changed_when: false        # Never mark as changed (read-only operation)

- name: Run idempotent script
  command: /opt/setup.sh
  register: setup_out
  changed_when: "'already configured' not in setup_out.stdout"
```

### 1.4 block / rescue / always

Works like try/catch/finally:

```yaml
tasks:
  - block:
      - name: Try to deploy application
        command: /opt/deploy.sh

      - name: Run health check
        uri:
          url: http://localhost:8080/health
          status_code: 200

    rescue:
      - name: Deployment failed — rollback
        command: /opt/rollback.sh

      - name: Alert on failure
        uri:
          url: "{{ slack_webhook }}"
          method: POST
          body: '{"text": "⚠️ Deployment FAILED on {{ inventory_hostname }}"}'

    always:
      - name: Send completion notification (success or fail)
        debug:
          msg: "Deployment attempt finished on {{ inventory_hostname }}"
```

### 1.5 any_errors_fatal

Stop the entire play if any host fails:

```yaml
- name: Critical update
  hosts: all
  any_errors_fatal: true    # Stop ALL hosts if one fails
  tasks:
    - name: Update kernel
      apt:
        name: linux-image-generic
        state: latest
```

### 1.6 max_fail_percentage

```yaml
- name: Rolling update
  hosts: webservers
  max_fail_percentage: 25   # Stop if more than 25% of hosts fail
  serial: 2                  # Update 2 hosts at a time
  tasks:
    - name: Update application
      command: /opt/update.sh
```

---

## 2. 🔍 Debugging in Ansible

### 2.1 debug Module

```yaml
- name: Print a message
  debug:
    msg: "Deploying to {{ inventory_hostname }} in {{ environment }}"

- name: Print variable value
  debug:
    var: ansible_default_ipv4.address

- name: Print all variables
  debug:
    var: hostvars[inventory_hostname]
```

### 2.2 Verbosity Levels

```bash
ansible-playbook playbook.yml -v      # Basic output
ansible-playbook playbook.yml -vv     # More detail
ansible-playbook playbook.yml -vvv    # SSH-level debug
ansible-playbook playbook.yml -vvvv   # Connection debug
```

### 2.3 Check Mode (Dry Run)

```bash
# Preview what WOULD happen without making changes:
ansible-playbook playbook.yml --check
ansible-playbook playbook.yml --check --diff   # Show file changes
```

### 2.4 Step Mode

```bash
# Confirm each task before running:
ansible-playbook playbook.yml --step
```

### 2.5 assert Module

Validate conditions and fail with clear messages:

```yaml
- name: Validate variables are set
  assert:
    that:
      - app_version is defined
      - db_host | length > 0
      - http_port | int > 0
    fail_msg: "Required variables are missing!"
    success_msg: "All variables validated ✅"
```

---
