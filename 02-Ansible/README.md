# 🤖 Ansible Notes

All the Ansible notes in one folder, numbered in study order. Know the basics of [Linux](../00-Linux/README.md) and SSH first.

## 🧭 Part 1: Foundations

| # | Lesson | What it covers |
|---|---|---|
| 01 | [Ansible-Introduction-and-Architecture](01-Ansible-Introduction-and-Architecture.md) | Configuration management, what Ansible is and its architecture |
| 02 | [Installation-and-SSH-Setup](02-Installation-and-SSH-Setup.md) | Prerequisites, installation and password-less SSH |
| 03 | [Inventory-and-Ad-Hoc-Commands](03-Inventory-and-Ad-Hoc-Commands.md) | Listing hosts and running one-off commands |

## 📜 Part 2: Playbooks

| # | Lesson | What it covers |
|---|---|---|
| 04 | [Playbooks](04-Playbooks.md) | Structure of a playbook and how to run it |
| 05 | [Modules](05-Modules.md) | Common modules, with EC2 and configuration examples |
| 06 | [Variables-and-Facts](06-Variables-and-Facts.md) | Variables, `group_vars`, `host_vars` and facts |
| 07 | [Conditionals-and-Loops](07-Conditionals-and-Loops.md) | `when` conditions and loops |
| 08 | [Templates-and-Handlers](08-Templates-and-Handlers.md) | Jinja2 templates, and handlers that react to changes |

## 🎭 Part 3: Organising and controlling runs

| # | Lesson | What it covers |
|---|---|---|
| 09 | [Roles-and-Galaxy](09-Roles-and-Galaxy.md) | Reusable roles and sharing them through Galaxy |
| 10 | [Tags-and-Execution-Strategies](10-Tags-and-Execution-Strategies.md) | Running parts of a playbook and choosing a strategy |
| 11 | [Error-Handling-and-Debugging](11-Error-Handling-and-Debugging.md) | Handling failures and finding their cause |
| 12 | [Logging-Use-Cases](12-Logging-Use-Cases.md) | Logging by hand and with callback plugins |

## 🏭 Part 4: Production

| # | Lesson | What it covers |
|---|---|---|
| 13 | [Vault-and-Security](13-Vault-and-Security.md) | Encrypting secrets and security practices |
| 14 | [Dynamic-Inventory](14-Dynamic-Inventory.md) | Inventory from scripts and EC2 tags |
| 15 | [Tower-AWX, CI-CD, Containers](15-Tower-AWX%2C%20CI-CD%2C%20Containers.md) | Tower/AWX, CI/CD pipelines and containers |

## 🎯 Part 5: Revision

| # | Lesson | What it covers |
|---|---|---|
| 16 | [Best-Practices-and-Cheat-Sheet](16-Best-Practices-and-Cheat-Sheet.md) | Best practices and command cheat sheet |
| 17 | [Interview-Questions](17-Interview-Questions.md) | Questions and answers from beginner to scenario-based |

🧪 **Practice:** five [assignments](Assignments) with solutions.
