#!/usr/bin/env python3
"""Helpers for the create-manuscript skill.

  manuscript.py pending [folder]              notes that have no manuscript yet
  manuscript.py coverage NOTE SCRIPT...       commands in NOTE missing from SCRIPT(s)

`coverage` is an aid for review, not proof: it matches text, not meaning.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FOLDER = "Manuscript"
SHELL = {"bash", "sh", "shell", "zsh", "console"}

# Notes that need no manuscript of their own. The long Git notes are not listed:
# the Git lessons leave out hooks, submodules, bisect and other sections.
NOT_NEEDED = {
    "00-Linux/01-Introduction.md": "covered by 00-Linux/Topicwise-Notes",
    "AWS/10-Exam Prep & Misc/02-Teaching-Playbook.md": "written for teachers",
}
# Manuscripts written before the same-name convention.
EXISTING = {
    "00-Linux/Topicwise-Notes/01-Introduction-and-Architecture.md": "01-Introduction",
    "00-Linux/Topicwise-Notes/02-Essential-Commands-and-File-Management.md":
        "02-Essential-Commands.md",
}


def has_manuscript(note, rel):
    folder = note.parent / FOLDER
    return ((folder / note.name).is_file()
            or (rel in EXISTING and (folder / EXISTING[rel]).is_file())
            or any(p.name.startswith(note.stem + "-Part-")
                   for p in folder.glob("*-Part-*.md")))


def pending(target):
    base = (ROOT / target).resolve()
    if not base.is_dir() or not (base == ROOT or ROOT in base.parents):
        sys.exit(f"error: no such folder in the repository: {target}")
    todo, done, skipped, seen = [], 0, [], {}
    # Visit 10-K8s before 04-K8s so identical copies count against 04-K8s.
    notes = sorted(ROOT.rglob("*.md"),
                   key=lambda p: (p.relative_to(ROOT).parts[0] == "04-K8s", str(p)))
    for note in notes:
        rel = note.relative_to(ROOT).as_posix()
        parts = note.relative_to(ROOT).parts
        if (len(parts) == 1 or parts[0].startswith(".") or FOLDER in parts
                or note.name == "README.md"):
            continue
        content = note.read_text(encoding="utf-8", errors="replace").strip()
        original = seen.setdefault(content, rel) if content else rel
        if base != ROOT and base not in note.parents:
            continue
        if not content:
            skipped.append((rel, "empty"))
        elif has_manuscript(note, rel):
            done += 1
        elif original != rel:
            skipped.append((rel, f"identical to {original}"))
        elif rel in NOT_NEEDED:
            skipped.append((rel, NOT_NEEDED[rel]))
        else:
            todo.append((rel, content.count("\n") + 1))
    print(f"PENDING ({len(todo)}), with line counts:")
    for rel, size in sorted(todo):
        print(f"  {size:5}  {rel}")
    print(f"\nSKIPPED ({len(skipped)}):")
    for rel, why in sorted(skipped):
        print(f"  {rel}  [{why}]")
    print(f"\nDONE: {done}")


def squash(text):
    return re.sub(r"\s+", " ", text)


def commands(text):
    """Yield command lines from the shell code fences of a note."""
    inside = shell = False
    heredoc = None
    for line in text.splitlines():
        fence = re.match(r"\s*(?:```|~~~)\s*(\w*)", line)
        if fence:
            inside = not inside
            shell = inside and fence.group(1).lower() in SHELL
            heredoc = None
            continue
        if not shell:
            continue
        if heredoc:
            if line.strip() == heredoc:
                heredoc = None
            continue
        start = re.search(r"<<-?\s*['\"]?(\w+)", line)
        if start:
            heredoc = start.group(1)
        line = re.sub(r"(^|\s)#.*$", "", line).strip()
        line = re.sub(r"^\$\s+", "", line)
        if re.match(r"(sudo\s+)?[a-z./][\w./+-]*(\s|$)", line):
            yield squash(line)


def coverage(note, scripts):
    try:
        source = Path(note).read_text(encoding="utf-8", errors="replace")
        script = squash(" ".join(
            Path(s).read_text(encoding="utf-8", errors="replace") for s in scripts))
    except OSError as err:
        sys.exit(f"error: {err}")
    total, missing = 0, []
    for cmd in dict.fromkeys(commands(source)):
        total += 1
        words = re.sub(r"^sudo ", "", cmd).split()
        # Match the program plus its subcommand or flag; arguments may differ.
        key = " ".join(words[:2]) if len(words) > 1 and re.match(
            r"-|[a-z][a-z-]*$", words[1]) else words[0]
        if not re.search(r"(?<![\w-])" + re.escape(key) + r"(?![\w-])", script):
            missing.append(cmd)
    print(f"{total - len(missing)} of {total} commands found.")
    if missing:
        print("Not found; add them or confirm they appear in another form:")
        for cmd in missing:
            print(f"  {cmd}")


def main():
    args = sys.argv[1:]
    if args[:1] == ["pending"] and len(args) <= 2:
        pending(args[1] if len(args) == 2 else ".")
    elif args[:1] == ["coverage"] and len(args) >= 3:
        coverage(args[1], args[2:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
