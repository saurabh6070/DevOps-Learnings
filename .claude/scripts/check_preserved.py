#!/usr/bin/env python3
"""Check that no existing line of the notes was removed or altered.

Usage: python3 .claude/scripts/check_preserved.py [base]     (default: HEAD)

Compares the working tree with the point where it left `base`. Each non-blank
line must still occur at least as often in the same file. Leading whitespace
counts, because indentation matters in YAML; trailing whitespace does not.

Exit codes: 0 = preserved, 1 = lines missing, 2 = could not run.
Reordering within a file is not detected; review `git diff` for that.
"""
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


def count_lines(data):
    text = data.decode("utf-8", errors="surrogateescape")
    return Counter(line.rstrip() for line in text.split("\n") if line.strip())


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    commit = git("merge-base", base, "HEAD").decode().strip()
    changed = git("-C", str(root), "diff", "--name-only", "--no-renames",
                  "--diff-filter=a", "-z", commit).decode().split("\0")
    files = [f for f in changed
             if f and f not in EXEMPT[:2] and not f.startswith(EXEMPT[2])]

    missing_total = 0
    for name in files:
        before_data = git("-C", str(root), "show", f"{commit}:{name}")
        path = root / name
        after_data = path.read_bytes() if path.is_file() else b""
        if b"\0" in before_data:  # binary: any change counts
            missing = Counter({"<binary content>": 1})
        else:
            missing = count_lines(before_data) - count_lines(after_data)
        if missing or not path.is_file():
            state = "" if path.is_file() else " (file deleted or renamed)"
            print(f"\nMISSING from {name}{state}")
            for line, count in missing.items():
                shown = line.encode("utf-8", "replace").decode()
                print(f"  - {shown}" + (f"   (x{count})" if count > 1 else ""))
            missing_total += max(sum(missing.values()), 1)

    if missing_total:
        print(f"\nFAILED: {missing_total} existing line(s) removed or altered.")
        return 1
    print(f"OK: all existing lines preserved ({len(files)} changed file(s) checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
