#!/usr/bin/env python3
"""Check that no existing line of the notes was removed or altered.

Usage: python3 .claude/scripts/check_preserved.py [--moved [--dedupe]] [base]

Compares the working tree with the point where it left `base` (default: HEAD).
Each non-blank line must still occur at least as often in the same file.
Leading whitespace counts, because indentation matters in YAML; trailing
whitespace does not.

--moved    For an approved restructure: a line may move to another file.
           Heading levels and numbers, relative link targets, horizontal rules
           and tables of contents may change.
--dedupe   With --moved, also allow repeated lines to be reduced to one copy.
           Each reduction is listed for review.

Exit codes: 0 = preserved, 1 = lines missing, 2 = could not run.
Reordering is not detected; review `git diff` for that.
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

# Project tooling and the index, which are maintained rather than preserved.
EXEMPT = ("README.md", "CLAUDE.md", ".claude/")


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True)
    if result.returncode:
        print("error:", result.stderr.decode(errors="replace").strip(), file=sys.stderr)
        sys.exit(2)
    return result.stdout


def names(output):
    return [f for f in output.decode().split("\0")
            if f and f not in EXEMPT[:2] and not f.startswith(EXEMPT[2])]


def decode(data):
    return data.decode("utf-8", errors="surrogateescape")


def printable(line):
    return line.encode("utf-8", "replace").decode()


def count_lines(data):
    return Counter(line.rstrip() for line in decode(data).split("\n") if line.strip())


def count_movable(data):
    """Count lines, ignoring what a restructure is allowed to change."""
    lines, marker, toc = Counter(), None, False
    for line in decode(data).split("\n"):
        line = line.rstrip()
        fence = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence and marker is None:
            marker = fence.group(1)
        elif fence and fence.group(1).startswith(marker) \
                and not line.strip().strip(marker[0]):
            marker = None
        elif marker is None:
            if re.match(r"#{1,2} ", line):
                toc = "table of contents" in line.lower()
            if toc or re.fullmatch(r"\s*(-{3,}|\*{3,})", line):
                continue
            line = re.sub(r"^#+(\s+[^\w\s]*\s*)\d+(\.\d+)*[a-z]?\.?\s", r"#\1", line)
            line = re.sub(r"^#+\s+", "# ", line)
            line = re.sub(r"\]\((?!\w+:)[^)]*\)", "]()", line)
        if line.strip():
            lines[line] += 1
    return lines


def report(title, missing):
    print(f"\n{title}")
    for line, count in missing.items():
        print(f"  - {printable(line)}" + (f"   (x{count})" if count > 1 else ""))


def check_in_place(root, commit):
    files = names(git("-C", str(root), "diff", "--name-only", "--no-renames",
                      "--diff-filter=a", "-z", commit))
    total = 0
    for name in files:
        before = git("-C", str(root), "show", f"{commit}:{name}")
        path = root / name
        after = path.read_bytes() if path.is_file() else b""
        if b"\0" in before:  # binary: any change counts
            missing = Counter({"<binary content>": 1})
        else:
            missing = count_lines(before) - count_lines(after)
        if missing or not path.is_file():
            gone = "" if path.is_file() else " (file deleted or renamed)"
            report(f"MISSING from {name}{gone}", missing)
            total += max(sum(missing.values()), 1)
    return total, len(files)


def check_moved(root, commit, dedupe):
    before, after = Counter(), Counter()
    old = names(git("-C", str(root), "ls-tree", "-r", "--full-tree", "--name-only",
                    "-z", commit))
    for name in old:
        before += count_movable(git("-C", str(root), "show", f"{commit}:{name}"))
    for name in names(git("-C", str(root), "ls-files", "-co", "--exclude-standard", "-z")):
        if (root / name).is_file():
            after += count_movable((root / name).read_bytes())
    missing = before - after
    gone = Counter({k: v for k, v in missing.items() if not after[k]})
    fewer = missing - gone
    if gone:
        report("GONE from the repository", gone)
    if fewer:
        report("FEWER COPIES than before" + (" (allowed; review)" if dedupe else ""), fewer)
    return sum(gone.values()) + (0 if dedupe else sum(fewer.values())), len(old)


def main():
    flags = [a for a in sys.argv[1:] if a.startswith("-")]
    bases = [a for a in sys.argv[1:] if not a.startswith("-")]
    if set(flags) - {"--moved", "--dedupe"} or len(bases) > 1 or flags == ["--dedupe"]:
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    commit = git("merge-base", bases[0] if bases else "HEAD", "HEAD").decode().strip()
    if "--moved" in flags:
        total, files = check_moved(root, commit, "--dedupe" in flags)
    else:
        total, files = check_in_place(root, commit)
    if total:
        print(f"\nFAILED: {total} existing line(s) removed or altered.")
        return 1
    print(f"OK: all existing lines preserved ({files} file(s) checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
