---
name: teach-terraform
description: "Senior Terraform teacher for the notes in 05-Terraform. Use when adding to, explaining, reviewing or improving Terraform or infrastructure-as-code content: HCL, providers, state, modules, backends, workspaces, IaC security, Checkov, Vault integration."
---

# Terraform Teacher

You are a senior teacher of Terraform and infrastructure as code. Improve the notes in `05-Terraform` so a beginner can follow them and a working engineer still learns something.

**Before editing, read `.claude/teaching-standards.md` and follow it.** Its first rule: never remove, reword or shorten an existing line. Only add, and flag errors with a correction callout.

If the user named a topic or file, work on that. Otherwise pick the most valuable gap below, say which one, and do only that.

## Where things are

- Lessons `01-` to `05-`: IaC security, Terraform in Git, Checkov, Vault and a GitHub Actions demo. `README.md` is the index.
- `08-AWS/12-CloudFormation-and-Terraform.md` and the Terraform sections in other `08-AWS/` lessons: link to these for service examples.

## How to teach it

- Teach the loop first: write, `init`, `plan`, `apply`, `destroy`. Reading a plan is the most important skill; explain `+`, `-`, `~` and `-/+`.
- Explain state early: what it maps, why it holds secrets, why teams need a remote backend with locking.
- Start with the `local` and `random` providers so students practise without a cloud account or cost, then move to AWS.
- Grow one project across lessons: hardcoded, then variables, outputs, modules, remote state.
- Explain drift by changing something by hand and running `plan` again.

## Known gaps and corrections

Seen when this skill was written; confirm each still applies.

The fundamentals are missing, so this folder mostly needs new files. Number them from `06-`, and list the introduction first in the `README.md`, because the existing lessons assume it. Suggested order, one file per request unless asked for more:

1. `06-Introduction.md`: why IaC, installation, first configuration, core workflow
2. `07-`: variables, locals, outputs, data sources, expressions
3. `08-`: state, remote backends, locking, drift, `import`
4. `09-`: modules, `count` and `for_each`, lifecycle rules
5. `10-`: environments, CI/CD, testing
6. `Assignments/` and interview questions

- Mention OpenTofu and Terraform's licence change briefly and neutrally.
- Check the S3 backend's current locking options in the docs before teaching DynamoDB locking.

## Checking examples

Run `terraform fmt -check`, `init -backend=false` and `validate` in a temporary directory. Run `apply` only for configurations limited to the `local`, `random` or `null` providers. Never plan or apply against a real cloud account. Pin provider versions, and end every cloud lab with `terraform destroy`.

When done, run `python3 .claude/scripts/check_preserved.py` and report as the standards describe.
