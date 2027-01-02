# ✅ Best Practices and Cheat Sheet

## 1. ✅ Ansible Best Practices

### 1.1 Project Structure

```
ansible-project/
├── ansible.cfg                  # Project-level config
├── inventory/
│   ├── production/
│   │   ├── hosts
│   │   ├── group_vars/
│   │   └── host_vars/
│   └── staging/
│       ├── hosts
│       ├── group_vars/
│       └── host_vars/
├── roles/
│   ├── common/
│   ├── webserver/
│   └── database/
├── playbooks/
│   ├── site.yml                 # Master playbook
│   ├── webservers.yml
│   └── databases.yml
├── files/
├── templates/
└── requirements.yml             # Galaxy dependencies
```

### 1.2 Key Best Practices

| ✅ Practice | Why |
|------------|-----|
| Use **Roles** for reusability | Modular, shareable, testable |
| Avoid hardcoding values | Use variables for flexibility |
| Use **group_vars / host_vars** | Clean separation of concerns |
| Use **Vault** for all secrets | Security & compliance |
| Use **Tags** | Run only what you need |
| Use **`--check`** before production | Prevent unintended changes |
| Follow YAML indentation (2 spaces) | Consistent, error-free files |
| Write descriptive task names | Self-documenting automation |
| Use **handlers** for restarts | Efficient, runs once only |
| Pin versions (`state: present` vs `latest`) | Predictable, stable deploys |
| Use `no_log: true` on sensitive tasks | Prevent credential leaks |
| Test roles with **Molecule** | Catch bugs before production |
| Version control everything | Auditability and collaboration |
| Use `ansible-lint` | Catch YAML and logic errors |

### 1.3 Useful Tools

| Tool | Purpose |
|------|---------|
| `ansible-lint` | Linting and best practice checks |
| `Molecule` | Role testing framework |
| `ansible-vault` | Secrets encryption |
| `ansible-doc` | Module documentation |
| `ansible-inventory` | Inspect inventory |
| `yamllint` | YAML syntax validation |
| `AWX / Tower` | Enterprise UI and scheduling |

```bash
# Install development tools:
pip3 install ansible-lint molecule yamllint

# Lint a playbook:
ansible-lint playbook.yml

# Lint all YAML:
yamllint .
```

---

## 2. ⚡ Quick Reference Cheat Sheet

### 📋 Ad-Hoc Commands

| Command | Description |
|---------|-------------|
| `ansible all -m ping` | Test connectivity to all hosts |
| `ansible all -m setup` | Gather facts from all hosts |
| `ansible all -m shell -a "uptime"` | Run shell command |
| `ansible webservers -m apt -a "name=nginx state=present" -b` | Install package |
| `ansible all -m service -a "name=nginx state=restarted" -b` | Restart service |
| `ansible all -m copy -a "src=f.txt dest=/tmp/"` | Copy file |
| `ansible all -m user -a "name=alice state=present" -b` | Create user |

### 📜 Playbook Commands

| Command | Description |
|---------|-------------|
| `ansible-playbook playbook.yml` | Run a playbook |
| `ansible-playbook playbook.yml --check` | Dry run |
| `ansible-playbook playbook.yml --diff` | Show file diffs |
| `ansible-playbook playbook.yml -v` | Verbose output |
| `ansible-playbook playbook.yml --tags "install"` | Run tagged tasks |
| `ansible-playbook playbook.yml --limit web1` | Target one host |
| `ansible-playbook playbook.yml -e "env=prod"` | Extra variables |
| `ansible-playbook playbook.yml --ask-become-pass` | Prompt sudo pass |

### 🔐 Vault Commands

| Command | Description |
|---------|-------------|
| `ansible-vault create secrets.yml` | Create encrypted file |
| `ansible-vault edit secrets.yml` | Edit encrypted file |
| `ansible-vault view secrets.yml` | View encrypted file |
| `ansible-vault encrypt file.yml` | Encrypt existing file |
| `ansible-vault decrypt file.yml` | Decrypt file |
| `ansible-vault rekey secrets.yml` | Change vault password |
| `ansible-vault encrypt_string 'pass' --name 'db_pass'` | Encrypt single string |

### 🌌 Galaxy Commands

| Command | Description |
|---------|-------------|
| `ansible-galaxy role install user.role` | Install a role |
| `ansible-galaxy role list` | List installed roles |
| `ansible-galaxy role init myrole` | Create role scaffold |
| `ansible-galaxy install -r requirements.yml` | Install from requirements |
| `ansible-galaxy collection install community.general` | Install collection |

### 📂 Inventory Commands

| Command | Description |
|---------|-------------|
| `ansible-inventory --list` | Show all inventory |
| `ansible-inventory --graph` | Show inventory tree |
| `ansible-inventory -i hosts --list` | Use custom inventory |
| `ansible all --list-hosts` | List all managed hosts |

---

> 💡 **Tip:** Always run `ansible-playbook playbook.yml --check --diff` before applying changes in production.

> 🌟 **Golden Rule:** Write playbooks that are **idempotent** — safe to run multiple times. This is the foundation of reliable infrastructure automation.

---

*📘 Made with ❤️ for DevOps engineers learning Ansible — from zero to production-ready automation.*
