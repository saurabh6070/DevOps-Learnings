---
name: add-visuals
description: "Adds PNG diagrams and animated GIFs to the notes where a picture makes a topic easier to understand: architecture, directory structures, workflows, control flow and data flow. Use when asked to add images, GIFs, diagrams or visuals to a note or folder, or to make a topic more visual. Decides itself what to draw and in which format."
---

# Add Visuals

Read the note, decide which ideas need a picture, draw them and place them. Make these choices yourself; don't ask the user what to draw.

Read `.claude/teaching-standards.md` first. Pictures are **added**: existing text, ASCII and Mermaid diagrams, tables and images all stay.

## The two rules

1. **Every topic gets at least one PNG or GIF.** A topic is one note file. Long notes usually deserve one per major idea, roughly one per 150 to 250 lines, up to about six.
2. **Anything that moves is a GIF, never a PNG.** If the reader has to follow an order, such as a request, packet, commit, build or approval, it is control flow or data flow.

## Choose

| What the reader must understand | Format |
|---|---|
| Request or packet path, data flow, control loop, pipeline, workflow, lifecycle, handshake, failover | **GIF** |
| Architecture: which parts exist and how they connect | PNG |
| Directory or file structure | PNG |
| Layers, hierarchy, comparison, containment | PNG |

Test: "Would numbered arrows help?" If yes, it is a flow, so make a GIF. If a topic has both, draw both: a PNG of the parts, then a GIF of what happens.

Look first at sections that name three or more interacting parts, explain steps in prose, or contain an ASCII or Mermaid diagram that is hard to read. Skip what a table or code block already explains better. For notes that are only commands or interview questions, draw the one idea behind most of them.

Don't add decoration, logos, memes or stock pictures. Don't download images; they may be copyrighted. Never draw a fake screenshot or console output; if a real one is needed, tell the user what to capture.

## Draw

```bash
V=.claude/skills/add-visuals/scripts/visual.py
python3 $V pending 03-Docker                 # notes without any image
python3 $V render  SPEC.json OUT.gif         # or OUT.png
python3 $V preview OUT.gif SHEET.png         # GIF steps side by side
python3 $V check   03-Docker                 # missing files, alt text, size, format
```

It needs Pillow. If that is missing, ask before installing it.

For `03-Docker/04-Networking.md`, save `03-Docker/images/04-bridge-packet-flow.gif` with its spec in `03-Docker/images/src/04-bridge-packet-flow.json`. Start names with the note's number, and don't reuse a name that exists.

Copy the closest file in `examples/`: `architecture.json`, `directory.json` or `flow.json`.

| Field | Meaning |
|---|---|
| `title`, `shows` | Heading, and `"structure"` (PNG) or `"flow"` (GIF) |
| `nodes` | Boxes: `id`, `label`, optional `note`, `at: [column, row]`, `color` |
| `groups` | Frames around nodes, such as a host, cluster or VPC: `label`, `nodes` |
| `edges` | Arrows: `from`, `to`, optional `label`, `dashed`, `via: [[column, row]]` to bend |
| `steps` | Flow only, 2 to 10: `text`, plus `edge: "from>to"` for movement or `node` for work done in place |
| `tree` | Instead of nodes: `["path/", "note"]`, indented two spaces per level |

- Colors are blue, green, orange, purple, red and gray. Give each a meaning, and use the same one for the same part across a folder.
- One idea per picture, ideally 4 to 8 boxes. The grid allows 5 columns by 6 rows.
- Keep labels to a few words, in plain text without emoji. Put explanations in `steps` or in the note.
- The script stops on overlaps, crossed boxes and text that won't fit. Follow its message; don't loosen the script.

**Look at every result** with the Read tool: the PNG itself, or a preview sheet of the GIF saved in a temporary folder. Check arrow directions, order and names against the note and, where unsure, the official docs. A wrong diagram is worse than none.

## Place

Put the picture straight after the paragraph that introduces the idea, before the details:

```markdown
![Animated flow: the Docker CLI asks the daemon to run nginx, the daemon pulls the image from Docker Hub, then starts the container](images/01-docker-run-flow.gif)

*How `docker run` works*

1. The CLI sends your command to the daemon's API.
2. The daemon looks for the image on this host.
```

- Alt text says what the picture shows, for readers who can't see it.
- Under a GIF, always list its steps as text. Readers can't pause a GIF, and it doesn't move in print.
- If an ASCII or Mermaid diagram covers the same idea, put the picture above it and keep both.
- For notes duplicated between `04-K8s` and `10-K8s`, add the picture to both, each with its own copy.

## Finish

1. `python3 $V check <folder>` reports no problems with your images, and `pending` no longer lists the notes you worked on.
2. `python3 .claude/scripts/check_preserved.py` passes.
3. Report each picture: file, format, why it was needed and where it went. Name notes still without one.

For a whole folder, finish one note at a time. Leave changes uncommitted unless asked.
