#!/usr/bin/env python3
"""Move sections of notes into new lesson files without retyping them.

  restructure.py outline FILE...     list the sections that a map can use
  restructure.py plan MAP            validate a map and show the result (no changes)
  restructure.py apply MAP           write the lessons and remove the emptied sources

A map is JSON: {"lessons": [{"file": ..., "title": ..., "sections": [[SOURCE, NAME], ...]}]}
NAME is a `##` heading without its hashes, "(preamble)" for the text before the
first `##`, or "*" for every section not named elsewhere, in order. Paths are
relative to the repository root. Tables of contents are dropped; they would
point at sections that moved.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PREAMBLE = "(preamble)"
# "## 12. 🧩 Compose", "## 🔐 1. Why", "### 12.1 Why"
NUMBER = re.compile(r"^(#{2,6}\s+[^\w\s]*\s*)(\d+)((?:\.\d+)*[a-z]?\.?\s)")


def fail(message):
    sys.exit(f"error: {message}")


def outside_fences(lines):
    """Yield (line, True if it is outside a code fence)."""
    marker = None
    for line in lines:
        fence = re.match(r"\s*(`{3,}|~{3,})", line)
        if marker is None and fence:
            marker = fence.group(1)
            yield line, False
        elif marker and fence and fence.group(1).startswith(marker) \
                and not line.strip().strip(marker[0]):
            marker = None
            yield line, False
        else:
            yield line, marker is None


def is_toc(name):
    return "table of contents" in name.lower()


def sections(rel):
    """Return [(name, lines)] for a source, in order."""
    path = ROOT / rel
    if not path.is_file():
        fail(f"no such file: {rel}")
    result = [(PREAMBLE, [])]
    for line, plain in outside_fences(path.read_text(encoding="utf-8").splitlines()):
        if plain and line.startswith("## "):
            result.append((line[3:].strip(), []))
        result[-1][1].append(line)
    if not any(line.strip() for line in result[0][1]):
        result.pop(0)
    names = [name for name, _ in result]
    for name in names:
        if names.count(name) > 1:
            fail(f"{rel} has two sections called {name!r}; split it by hand")
    return result


def resolve(map_path):
    """Return ([(lesson, [(source, name, lines)])], sources) after validation."""
    lessons = json.loads(Path(map_path).read_text(encoding="utf-8"))["lessons"]
    sources = {}
    for lesson in lessons:
        for source, _ in lesson["sections"]:
            sources.setdefault(source, dict(sections(source)))
    named = [tuple(s) for lesson in lessons for s in lesson["sections"] if s[1] != "*"]
    used, resolved, targets = set(), [], set()
    for lesson in lessons:
        target = lesson["file"]
        if target in targets or (ROOT / target).exists():
            fail(f"target already exists or is listed twice: {target}")
        targets.add(target)
        body = []
        for source, name in lesson["sections"]:
            names = [name] if name != "*" else [
                n for n in sources[source] if (source, n) not in named and not is_toc(n)]
            for item in names:
                if item not in sources[source]:
                    fail(f"{source} has no section {item!r}")
                if (source, item) in used:
                    fail(f"section used twice: {source}: {item}")
                used.add((source, item))
                body.append((source, item, sources[source][item]))
        resolved.append((lesson, body))
    left = [f"{s}: {n}" for s, found in sources.items() for n in found
            if (s, n) not in used and not is_toc(n)]
    if left:
        fail("sections missing from the map:\n  " + "\n  ".join(left))
    return resolved, list(sources)


def render(lesson, body):
    """Join sections, renumbering headings that already carry a number."""
    out, index = [], 0
    if not body[0][1] == PREAMBLE:
        out += [f"# {lesson['title']}", ""]
    for position, (_, name, lines) in enumerate(body):
        old = NUMBER.match("## " + name)
        if name != PREAMBLE:
            index += 1
        for line, plain in outside_fences(lines):
            if plain and name == PREAMBLE and position and line.startswith("# "):
                line = "#" + line
            number = NUMBER.match(line) if plain and old else None
            if number and number.group(2) == old.group(2):
                line = f"{number.group(1)}{index}{number.group(3)}{line[number.end():]}"
            out.append(line)
        while out and not out[-1].strip():
            out.pop()
        out.append("")
    return "\n".join(out)


def show(resolved, sources):
    for lesson, body in resolved:
        size = render(lesson, body).count("\n")
        print(f"\n{lesson['file']}  ({size} lines)")
        for source, name, lines in body:
            print(f"  {len(lines):5}  {source} :: {name}")
    print("\nSources removed once their sections have moved:")
    for source in sources:
        print(f"  {source}")
    print("\nReferences to these files elsewhere, to update by hand:")
    places = set()
    for source in sources:
        for form in {source, source.replace(" ", "%20"), Path(source).name}:
            hits = subprocess.run(["git", "-C", str(ROOT), "grep", "-nF", form, "--", ":!" +
                                   ".claude/skills/restructure-notes/maps"],
                                  capture_output=True, text=True).stdout
            for hit in hits.splitlines():
                place, number, text = hit.split(":", 2)
                if source in text or form == source.replace(" ", "%20") \
                        or place.startswith(str(Path(source).parent)):
                    places.add(f"  {place}:{number}")
    print("\n".join(sorted(places)))


def apply(resolved, sources):
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", *sources],
                           capture_output=True, text=True, check=True).stdout
    tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--error-unmatch", "--",
                              *sources], capture_output=True).returncode == 0
    if dirty or not tracked:
        fail("commit the source files first, so that they can be recovered")
    for lesson, body in resolved:
        target = ROOT / lesson["file"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(lesson, body), encoding="utf-8")
    for source in sources:
        (ROOT / source).unlink()
    print(f"Wrote {len(resolved)} lessons and removed {len(sources)} sources.")
    print("Now run: python3 .claude/scripts/check_preserved.py --moved")


def main():
    args = sys.argv[1:]
    if args[:1] == ["outline"] and len(args) > 1:
        for rel in args[1:]:
            print(f"\n{rel}")
            for name, lines in sections(rel):
                print(f"  {len(lines):5}  {name}")
    elif len(args) == 2 and args[0] in ("plan", "apply"):
        resolved, sources = resolve(args[1])
        show(resolved, sources) if args[0] == "plan" else apply(resolved, sources)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
