#!/usr/bin/env python3
"""Show whether topics appear in a folder's notes.

Usage: topic_coverage.py FOLDER[,FOLDER...] "topic|alias|command" ...

Reports HEADING, MENTIONED or ABSENT for each topic, with example locations.
Matching ignores case and respects word edges. Manuscripts and READMEs are skipped.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SHOW = 3


def notes(base):
    for path in sorted(base.rglob("*")):
        parts = path.relative_to(ROOT).parts
        if (path.is_file() and path.suffix in ("", ".md") and len(parts) > 1
                and not parts[0].startswith(".") and "Manuscript" not in parts
                and path.name != "README.md"):
            yield path


def lines(path):
    """Yield (number, line, is_heading), ignoring '#' comments in code fences."""
    marker = None
    text = path.read_text(encoding="utf-8", errors="replace")
    for number, line in enumerate(text.splitlines(), 1):
        fence = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence and marker is None:
            marker = fence.group(1)
        elif fence and fence.group(1).startswith(marker):
            marker = None
        yield number, line, marker is None and bool(re.match(r"#{1,6}\s", line))


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    folders = [name.strip("/") for name in sys.argv[1].split(",")]
    for name in folders:
        if not (ROOT / name).is_dir() or ROOT not in (ROOT / name).resolve().parents:
            sys.exit(f"error: no such folder in the repository: {name}")
    corpus = [(path.relative_to(ROOT).as_posix(), list(lines(path))) for path in notes(ROOT)]
    for topic in sys.argv[2:]:
        names = [re.escape(n.strip()) for n in topic.split("|") if n.strip()]
        if not names:
            continue
        pattern = re.compile(r"(?<!\w)(?:" + "|".join(names) + r")(?!\w)", re.I)
        headings, mentions, elsewhere = [], [], {}
        for rel, content in corpus:
            inside = any(rel.startswith(name + "/") for name in folders)
            for number, line, heading in content:
                if not pattern.search(line):
                    continue
                if inside:
                    (headings if heading else mentions).append(
                        f"{rel}:{number}: {line.strip()[:90]}")
                else:
                    top = rel.split("/")[0]
                    elsewhere[top] = elsewhere.get(top, 0) + 1
        status = "HEADING" if headings else "MENTIONED" if mentions else "ABSENT"
        print(f"{status:9}  {topic}  ({len(headings)} headings, {len(mentions)} other lines)")
        for hit in (headings + mentions)[:SHOW]:
            print(f"             {hit}")
        if elsewhere:
            print("             elsewhere: "
                  + ", ".join(f"{k} ({v})" for k, v in sorted(elsewhere.items())))


if __name__ == "__main__":
    main()
