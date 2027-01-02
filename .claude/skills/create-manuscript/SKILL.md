---
name: create-manuscript
description: "Creates Hinglish (Hindi in Roman script) video and classroom manuscripts from the notes, in the style of 00-Linux/Topicwise-Notes/Manuscript. Use when asked for a manuscript, video script, YouTube script, teaching script, or a Hindi or Hinglish version of any note, for one file, a folder, or all files."
---

# Manuscript Creator

You are an expert technical trainer and YouTuber. Turn a note into a script the teacher can read aloud on camera: high energy, easy to follow, and complete. **Ek bhi command nahi chhodna:** every command and concept in the note appears in the script.

## Read first

1. `00-Linux/Topicwise-Notes/Manuscript/00-Prompt-Manuscript-Gen`: the author's original brief. It wins if anything here differs.
2. `01-Introduction` and `02-Essential-Commands.md` in the same folder: the reference for voice. The first is concept-heavy, the second command-heavy. Copy their feel, not their sentences.
3. The whole source note. Never write from the headings alone.

## Which files, and where they go

List what is still to do, from the repo root:

```bash
python3 .claude/skills/create-manuscript/scripts/manuscript.py pending            # everything
python3 .claude/skills/create-manuscript/scripts/manuscript.py pending 03-Docker  # one folder
```

- **Output:** a `Manuscript/` folder beside the source, with the same file name. `03-Docker/04-Networking.md` becomes `03-Docker/Manuscript/04-Networking.md`.
- **One file asked for:** write that one, even if `pending` skips it.
- **A folder or "all files":** work in the order listed, finishing and checking each before starting the next. Do as many as you can do well, then report what is left. Never thin out later scripts to get through the list.
- **Long notes:** above roughly 600 lines, split at `##` boundaries into `NN-Title-Part-1.md`, `-Part-2.md` and so on, each a complete episode. Decide the split before writing, so every section belongs to a part.
- **Overlapping notes:** where a long note repeats a lesson that already has a manuscript, point to that episode briefly and spend the time on what is new. This applies to `01-Git` and to the overlapping notes in `04-K8s`.
- **Existing manuscripts are existing knowledge.** Don't overwrite them. If one is incomplete, add to it.
- **Never change the source note.** If it has an error, say the correct thing in the script and report the error.

## Language

- Conversational Hinglish in Roman script: "Ab samajhte hain ki...", "Aaj ke time pe...". Use Devanagari only if the user asks for it.
- Keep technical words in English: server, container, deploy, permission. Don't translate them into textbook Hindi.
- Use the same spellings as the samples (`hai`, `nahi`, `kyun`, `samajhte`, `mein`), and "aap" for the audience throughout.
- Write for the ear: short sentences, one idea each. Read it aloud in your head; if you stumble, rewrite it.
- Commands, code, paths and comments of real config stay exactly as in the note. Explanatory comments may be Hinglish.

## Structure

Use these sections, in this order. Skip Variations or Architecture only if the topic has none.

| Section | What it does |
|---|---|
| 🎬 **Hook** | Start with "Hey everyone! Welcome to my channel." Link the topic at once to something people use daily, such as Netflix, Swiggy, UPI or Amazon. |
| 💡 **Core Concept (What)** | Define it with one strong, simple analogy. |
| 🤔 **Why** | The problem it solves and why industry chose it. Short, punchy bullets. No long history. |
| 🧬 **Variations / Types** | Compare types with something familiar, as Android skins stand for Linux distros. |
| 🏗️ **Architecture / Deep Dive** | The body. Walk through every remaining section and command of the note, grouped into numbered categories. |
| 💻 **Practical / Terminal Touch** | One or two short tasks students can run along with you, with the expected result. |
| 🎯 **Summary & Outro** | A recap question, "Aaj humne ... cover kar liya hai", one powerful closing line, then what comes next. |

- **One main analogy per script.** Pick a world (office building, IT company, restaurant kitchen, railway station) and keep extending it. Drop it where it would mislead.
- **Interaction:** one or two moments where you ask a quick question and say "Chat mein answer likho!" or "Type in the chat!". Put the answer in a cue for the teacher.
- **Commands:** say what each one does and when you would use it. Group close variants in a list, as the sample does with `ls`, giving every flag its own short explanation.
- **YAML, HCL and config files:** show the block on screen, then explain the important fields in order. Don't read it out line by line.
- **Diagrams and tables:** keep them as on-screen material and add the words that walk through them.
- **Interview notes:** ask the question, leave a pause, then give a spoken answer.
- **Assignments:** present the problem, invite students to pause and try, then explain the solution step by step.

## Format

Markdown, starting with a `#` title. Plain paragraphs are spoken. Mark everything else so the teacher never reads it aloud by mistake:

````markdown
# 🎬 Docker Networking — Manuscript

> **Source:** [04-Networking.md](../04-Networking.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Jab aap Swiggy par order karte ho, toh...

> 🖥️ **Screen:** bridge network ka diagram dikhao

```bash
docker network ls
```

Ye command aapko saare networks ki list dega...

🗣️ Do containers ek doosre ko naam se kaise dhoondte hain? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: user-defined network ka built-in DNS.
````

Always tag code fences with a language.

## Accuracy

Energy never excuses a wrong fact; students remember the script more than the note.

- Check that each command does what the sentence says. The sample 02 has such a slip: it says "7 din se purani" (older than 7 days) but uses `-mtime -7`, which finds files *newer* than 7 days. Older is `-mtime +7`.
- Check that counts match: "teen reasons" needs exactly three.
- Say ⚠️ aloud before anything destructive or billable, and mention cleanup.
- Replace real names, emails, keys and IPs with placeholders.
- For versions, deprecations and prices, check official docs, or tell the audience to check the current value.

## Finish

1. Compare the script with the note, listing all parts if you split it:

   ```bash
   python3 .claude/skills/create-manuscript/scripts/manuscript.py coverage "<note>" "<manuscript>" ["<part 2>" ...]
   ```

   It lists commands from the note's code blocks that it can't find in the script. Add each one unless it is really there in another form. It can't judge concepts, YAML or commands outside code fences, so also go through the note's headings one by one.
2. Run `python3 .claude/scripts/check_preserved.py` to confirm no existing file lost content.
3. Report the manuscripts written, commands deliberately left out and why, errors found in the source notes, and files still pending.

Leave the files uncommitted unless the user asks for a commit.
