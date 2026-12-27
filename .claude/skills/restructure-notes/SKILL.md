---
name: restructure-notes
description: "Reorganises a topic folder's notes into ordered topic-wise lessons without losing or rewording any line. Use when asked to restructure, reorganise, split, merge, renumber or rename notes, for example 03-Docker, 02-Ansible, AWS, or 04-K8s and 10-K8s. Shows a map for approval before moving anything."
---

# Restructure Notes

Reorganise one topic folder at a time. Moving and writing are separate jobs: this skill moves existing content; the `teach-*` skills add new content afterwards.

Read `.claude/teaching-standards.md` first. An approved map is the only exception to its rule against renaming, renumbering and deleting files. The words themselves still never change.

## Target layout

```
NN-Tool/
├── README.md              study order and links
├── Topicwise-Notes/       NN-Title.md, one lesson per topic
├── Assignments/
├── Interview-Questions.md
└── Manuscript/            added later by create-manuscript
```

Create only the parts that have content. Keep existing folder names, such as `TopicWise-Notes` in `01-Git`, and leave files that already fit where they are. Kubernetes and AWS already use module folders; keep those and tidy inside them.

## 1. Map

```bash
R=.claude/skills/restructure-notes/scripts/restructure.py
python3 $R outline 03-Docker/*.md
python3 $R plan .claude/skills/restructure-notes/maps/03-Docker.json
```

Read the notes themselves, not only the outline. Then write `maps/<folder>.json`; the format is described at the top of the script, and `maps/03-Docker.json` is an example.

- Order lessons so that each needs only what came before it.
- One lesson is one sitting: roughly 100 to 450 lines. Merge fragments, but don't pad short topics or split a section that reads as one argument.
- Put overlapping sections from different files next to each other. Don't merge or deduplicate them.
- The script works on `##` sections. If one must be split further, tell the user and do that by hand after the move.
- `plan` must pass: every section used exactly once.

## 2. Ask for approval

Show the user a table of lessons with their sources, the files that will disappear, overlaps you found, and proposed new topics as a separate list. **Stop there.** Move nothing until the user approves this map. If they change it, update the map and show the difference.

## 3. Move

1. Confirm the source files are committed; the script refuses otherwise.
2. `python3 $R apply <map>`
3. `python3 .claude/scripts/check_preserved.py --moved` must pass before you go on.
4. Mentions such as "Section 7" may now point to another lesson or number. Find them with `grep -niE "sections? [0-9]"`. Don't reword them; add a short note above that says where those sections are now, with links.
5. Move local images and their `src/` specs into `images/` beside the new lesson. Then fix references: relative links inside the moved text, the files `plan` listed, the root `README.md`, `CLAUDE.md`, the folder's `teach-*` skill, and `NOT_NEEDED` and `EXISTING` in `create-manuscript/scripts/manuscript.py`.
6. Write the folder's `README.md` with the study order and one line per lesson.
7. Move existing manuscripts so they still sit beside their lesson, under the same name.
8. Run the check again, then check that every relative link resolves.

For identical copies, as in `04-K8s` and `10-K8s`, compare the files first. Drop a copy only if the approved map says so, then use `--moved --dedupe` and read the list it prints.

Never edit the check, or its options, to make a restructure pass.

## 4. Review and hand over

Suggest running the `notes-guardian` agent with the `--moved` check. Report the lessons created, files removed, the check's result, references fixed, and anything still awkward, such as repeated explanations or a jump between two merged sections.

Leave changes uncommitted unless asked. When committing, keep the move in its own commit, separate from new content, so reviewers can check each.

## 5. New topics

Only after the move is accepted. Write each approved topic with the folder's `teach-*` skill or the `senior-devops-teacher` agent, one topic per run. From then on use the normal check, without `--moved`.
