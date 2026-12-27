---
name: find-missing-topics
description: "Finds important topics missing from a tool's notes and returns a prioritised list of 10 to 15. Use when asked what is missing, left out, not covered or still to be added for Linux, Git, Ansible, Docker, Kubernetes, Terraform, AWS or AI for DevOps, or for a gap analysis or syllabus check. Reports only; never edits notes."
---

# Find Missing Topics

Compare a tool's notes with what a working DevOps engineer needs, and list the important topics that are missing. This skill only reports: don't create or edit notes.

If the user names no tool, ask which one. For "all tools", give each its own list. For Kubernetes, check `10-K8s` and `04-K8s` together.

## 1. Learn what exists

Read every heading in the folder, and the text of any section whose heading is vague. Also read "Known gaps" in the matching `teach-*` skill; treat it as a hint to verify, because notes change.

## 2. List candidates

Collect 25 to 40 candidate topics before judging any. Draw on:

- the tool's official documentation contents page, and recent release notes for features that are now standard
- the current objectives of its main certification, such as CKA, Terraform Associate, RHCSA or AWS Solutions Architect Associate
- daily work: debugging, security, upgrades, backup, cost, CI/CD, team workflow
- common interview questions

Check docs and exam objectives online; they change. If you can't, say the list is from general knowledge.

## 3. Check each candidate against the notes

```bash
python3 .claude/skills/find-missing-topics/scripts/topic_coverage.py 03-Docker \
  "BuildKit|buildx" "Docker contexts|docker context" "Compose profiles|profiles:"
```

Each argument is one topic; `|` separates other names for it. Include the command, config key and abbreviation, since a topic may be present under another name.

| Result | Meaning |
|---|---|
| `HEADING` | Probably taught. Open it; a heading with two lines under it is still a gap. |
| `MENTIONED` | Appears in text only. Read the lines given: often used but never explained. |
| `ABSENT` | Not found. Try one more synonym before calling it missing. |

It matches text, not meaning, so open the matches before deciding. `elsewhere` shows other folders that mention the topic; if one teaches it, suggest a link instead of a new lesson.

## 4. Choose

Keep 10 to 15, ranked by how much a student loses without them.

- **Must have:** needed at work, in interviews, or to understand later topics
- **Should have:** common in real teams
- **Good to know:** useful, but can wait

Each entry must be a topic that fits one lesson or section, not "advanced networking" or a single flag. Leave out deprecated features unless students will meet them in older systems. If fewer than 10 real gaps exist, fill up with thinly covered topics and label them so; never list something the notes already teach well.

## 5. Report

One line on how complete the notes are, then:

| # | Topic | Priority | Status in notes | Why it matters | Where it should go |
|---|---|---|---|---|---|

- **Status** is Missing, or Thin with the `file:line` where it is mentioned.
- **Why it matters** is one plain sentence a student would understand.
- **Where it should go** is an existing file, or a new `NN-Title.md` using a free number.

After the table, give:

1. The three to write first, and why.
2. Topics you considered but found already covered, in one line, so the user can trust the list.
3. The next step: `/teach-<tool> add <topic>` for each one the user picks.

Don't write any topic until the user chooses.
