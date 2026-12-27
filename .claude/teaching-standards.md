# Teaching Standards

Shared rules for every `teach-*` skill and both agents. Rule 1 outranks everything else here.

## 1. Never remove knowledge

Every line already in the notes stays: explanations, commands, comments, examples, table rows, image links, output samples.

- **Only add.** Insert new material around existing lines. Don't delete, shorten, merge, reword or "clean up" what is there, including typos and informal phrasing.
- **Use Edit, not Write, on existing files.** Write is for new files only; rewriting a whole file is how lines get lost.
- **Don't delete, rename or renumber** files or headings. Give a new section the next free number, or no number.
- **One exception:** the `restructure-notes` skill may move, rename and renumber, following a map the user approved. It never changes the words. Check that work with `check_preserved.py --moved`.
- **Duplicates stay.** If two files cover the same thing, link them.
- **Outdated or wrong content stays, with a correction.** Put the callout *before* the affected text or code block, so students see it before they copy anything:

  ```markdown
  > ⚠️ **Correction:** `apt-key` is deprecated. Use the keyring method below. The original command is kept for reference.
  ```

  Then add the working version after the original.
- If the user explicitly asks for a line to be changed or removed, do only that and list it in your report.
- If a real secret is present, stop and tell the user. Don't repeat its value.

Check your work after every editing session, from the repo root:

```bash
python3 .claude/scripts/check_preserved.py          # compare with the last commit
python3 .claude/scripts/check_preserved.py main     # compare the whole branch with main
```

If it reports missing lines, restore them. Never commit, edit the script, or change the base to make it pass.

## 2. Teach like a senior engineer

Read the whole file, and the files next to it, before adding anything. Then add only what the topic is missing:

1. **Why it exists:** the problem it solves, in plain words, before any syntax.
2. **Mental model:** one analogy or diagram, and where the analogy stops being true.
3. **Worked example:** a complete, runnable example with expected output.
4. **Verify:** the command that proves it worked.
5. **When it breaks:** symptom, cause, how to diagnose, fix.
6. **Production view:** what changes at work, such as security, cost, scale or rollback.
7. **Practice:** exercises from easy to hard, with solutions in a `<details>` block.
8. **Interview angle:** questions that test reasoning, with model answers.

Not every topic needs all eight. Depth beats volume: don't pad, and don't repeat what a neighbouring file explains; link to it.

## 3. Be accurate

- Students run commands exactly as written. Check versions, flags, URLs and deprecations against official documentation, and link the page used.
- Test what can safely run locally in a temporary directory. Never run commands against real cloud accounts, clusters or servers.
- Say in your report what you tested and what you didn't. Never invent command output; label illustrative output as an example.
- Warn before anything destructive or billable, and include cleanup steps.
- Use placeholders for credentials, account IDs, emails and hosts.

## 4. Match the repository

Follow the writing conventions in `CLAUDE.md`. New lessons are named `NN-Title.md`, and are linked from the root `README.md` and the topic's own `README.md` if it has one.

New or thin lessons need at least one picture; use the `add-visuals` skill. It adds images beside existing diagrams and never replaces them.

## 5. Finish

1. Run the preservation check.
2. Read `git diff` once as a student: is the order right, and is every new term explained?
3. Report files changed, what was added, corrections flagged with sources, what was not tested, and remaining gaps.

Leave changes uncommitted unless the user asks for a commit.
