# 🔐 Vault and Security

## 1. 🔐 Ansible Vault

**Ansible Vault** encrypts sensitive data (passwords, API keys, certificates) stored in YAML files, keeping secrets out of version control.

### 1.1 Create an Encrypted File

```bash
ansible-vault create secrets.yml
# Prompts for vault password, then opens editor
# Add your secrets:
# db_password: SuperSecret123
# api_key: abc123xyz
```

### 1.2 Edit Encrypted File

```bash
ansible-vault edit secrets.yml
```

### 1.3 View Encrypted File

```bash
ansible-vault view secrets.yml
```

### 1.4 Encrypt / Decrypt Existing Files

```bash
# Encrypt an existing file:
ansible-vault encrypt vars/secrets.yml

# Decrypt a file:
ansible-vault decrypt vars/secrets.yml

# Re-key (change vault password):
ansible-vault rekey secrets.yml
```

### 1.5 Encrypt a Single String

```bash
ansible-vault encrypt_string 'MySecretPassword' --name 'db_password'
# Output:
# db_password: !vault |
#   $ANSIBLE_VAULT;1.1;AES256
#   38633...
```

### 1.6 Using Vault in Playbooks

```yaml
# vars/secrets.yml (encrypted)
# db_password: !vault | ...

---
- name: Deploy with secrets
  hosts: dbservers
  vars_files:
    - vars/secrets.yml      # Encrypted file
    - vars/app_vars.yml     # Plain file

  tasks:
    - name: Configure DB password
      template:
        src: my.cnf.j2
        dest: /etc/mysql/my.cnf
```

### 1.7 Running Playbook with Vault

```bash
# Method 1: Prompt for password:
ansible-playbook playbook.yml --ask-vault-pass

# Method 2: Use a password file:
echo "MyVaultPassword" > ~/.vault_pass
chmod 600 ~/.vault_pass
ansible-playbook playbook.yml --vault-password-file ~/.vault_pass

# Method 3: Set in ansible.cfg:
[defaults]
vault_password_file = ~/.vault_pass
```

> 🔐 **Best Practice:** Never commit vault password files to Git. Add them to `.gitignore`.

---

## 2. 🔒 Security Best Practices

### 2.1 Always Use Vault for Secrets

```bash
# ❌ Bad — plaintext password in playbook
db_password: SuperSecret123

# ✅ Good — encrypted with Vault
db_password: !vault |
  $ANSIBLE_VAULT;1.1;AES256
  ...
```

### 2.2 Principle of Least Privilege

```yaml
# Only escalate when actually needed:
- name: Read application config (no sudo needed)
  slurp:
    src: /opt/myapp/config.yml
  become: no           # Explicitly no sudo

- name: Restart service (sudo needed)
  service:
    name: myapp
    state: restarted
  become: yes          # Only where required
```

### 2.3 Disable Host Key Checking Carefully

```ini
# ansible.cfg — only disable in trusted, controlled environments:
[defaults]
host_key_checking = False   # Only for dev/testing
```

### 2.4 Use no_log for Sensitive Tasks

```yaml
- name: Set database password
  mysql_user:
    name: appuser
    password: "{{ db_password }}"
  no_log: true         # Prevents password appearing in output/logs
```

### 2.5 Protect Sensitive Data in Output

```yaml
- name: Deploy with credentials
  command: /opt/deploy.sh --token {{ api_token }}
  no_log: true
```

---
