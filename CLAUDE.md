# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this is

Markdown notes that teach DevOps tools to students. There is no build, test suite or linter. The only application code is the mini project under `12-DevOps_Using_AI/Mini-Projects/`.

`README.md` is the student-facing index. Update it when you add, rename or move a topic, and update the `README.md` inside the topic folder, which lists its lessons in study order.

## Things the layout doesn't tell you

- **Every topic is one flat folder.** Lessons are numbered in study order, and the folder's `README.md` groups them into parts. Other content, such as `Assignments/`, `Manuscript/`, `Mini-Projects/` and `images/`, sits in subfolders. In `04-K8s` some topics have two notes that overlap: 01 with 02 and 09, 14 with 15, 16 with 17, and 22 with 19 to 21. Carry corrections across.
- **Some content exists twice.** `00-Linux/18-Complete-Reference.md` is the long source note that lessons 01 to 17 reorganise. Many `01-Git` lessons hold a detailed section followed by a shorter one on the same topic. Carry corrections across.
- **Empty placeholders.** The AKS, GKE and Kind setup files in `04-K8s` contain no content. `06-Jenkins`, `07-ArgoCD` and `09-Azure` have only their first two lessons; each teacher skill lists the planned order.
- **Don't renumber files.** Links depend on the names, so give a new lesson the next free number and place it in the right part of the `README.md`.
- **Misspelled names are the real paths**, such as `Inompleted` in `04-K8s`. Don't rename them unless asked.
- Many paths contain spaces, `&`, commas and parentheses. Quote them in the shell and percent-encode spaces and parentheses in Markdown links.
- `Manuscript/` folders hold Hinglish video scripts for the notes beside them. `00-Linux/Manuscript/` has the original prompt and samples. All other notes are in English.

## Never remove existing knowledge

Only add to the notes. Don't delete, shorten or reword existing lines, even outdated ones: keep them and put a correction callout before them. The full rules are in `.claude/teaching-standards.md`. After editing notes, run:

```bash
python3 .claude/scripts/check_preserved.py          # or pass a base branch: main
```

## Skills and agents

Each topic has a teacher skill in `.claude/skills/`; load it before working on that folder: `teach-linux`, `teach-git`, `teach-ansible`, `teach-docker`, `teach-kubernetes`, `teach-terraform`, `teach-jenkins`, `teach-argocd`, `teach-aws`, `teach-azure`, `teach-ai-devops`.

- `create-manuscript` skill: writes a Hinglish video script for any note.
- `add-visuals` skill: draws PNG diagrams and animated GIFs for a note. Flows are always GIFs. Images sit in `images/` beside the note, with their specs in `images/src/`; change the spec and render again rather than editing an image.
- `find-missing-topics` skill: lists 10 to 15 important topics a tool's notes lack. Reports only.
- `restructure-notes` skill: reorganises a folder into lessons, after the user approves a map. This is the only way to move, rename or renumber notes.
- `senior-devops-teacher` agent: writes larger additions to one topic.
- `notes-guardian` agent: read-only check for lost content and errors before a commit or PR.

When you add a topic folder, add a matching skill and list it here and in the `senior-devops-teacher` agent.

## Writing notes

- Write for a beginner: define the concept, say why it exists, show an example, then give the commands. AWS topics follow `08-AWS/19-Teaching-Playbook.md` (concept, diagram, manual lab, Terraform version, interview questions).
- Name files `NN-Title.md`, with a number that orders them within the folder.
- Use one `#` title, then numbered `##` sections. Headings carry an emoji, usually before the number: `## ⚙️ 2. How HPA Works`. Match the file you are editing where it differs.
- Tag code fences with a language (`bash`, `yaml`, `hcl`). Explain non-obvious flags, and show how to verify the result.
- Use tables for comparisons and `>` callouts for warnings and key ideas. Text diagrams are Mermaid in `08-AWS` and ASCII elsewhere.
- Students run these commands as written. Check version-specific ones (Kubernetes, Helm, package repositories) against official docs, and warn before destructive or billable steps.
- Use obvious placeholders for credentials, such as `AKIAIOSFODNN7EXAMPLE`. Never add real keys, emails or account IDs.

## Scripts

`temp_fix_headings.py`, `temp_fix_heading_icons.py` and `00-Linux/_renumber_notes.py` are one-off scripts that rewrite notes in place. The last two hardcode a Windows path. `_renumber_notes.py` also ignores code fences, so it can alter numbered `##` comments inside code blocks. Don't run any of them unless asked.

## Mini project

`12-DevOps_Using_AI/Mini-Projects/01-Local-AI-Analyser` sends `logs.txt` to a local Ollama model:

```bash
cd 12-DevOps_Using_AI/Mini-Projects/01-Local-AI-Analyser
ollama pull llama3.2:1b
pip install -r requirements.txt
python3 analyzer.py
```

It calls `http://localhost:11434`, so inside a container it needs host networking to reach Ollama on the host.
