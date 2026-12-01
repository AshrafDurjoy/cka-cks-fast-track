"""Check a scenario README against docs/conventions.md.

Usage: python3 tools/check_readme.py path/to/README.md [...]
Exits 1 and prints one line per problem if any README fails.
"""

import re
import sys

SECTIONS = [
    "Scenario",
    "Solution",
    "Explanation",
    "Break it and redo",
    "Timed results",
    "Cloud Foundation tie-back",
]


def check(text: str) -> list[str]:
    errors = []
    if not re.search(r"^Lab: \S+", text, re.M):
        errors.append("missing Lab line")
    status = re.search(r"^Status: (.+)$", text, re.M)
    if not status:
        errors.append("missing Status line")
    elif not re.fullmatch(r"not run|run \d{4}-\d{2}-\d{2}", status.group(1).strip()):
        errors.append("Status must be 'not run' or 'run YYYY-MM-DD'")

    headings = [h.strip() for h in re.findall(r"^## (.+)$", text, re.M)]
    positions = []
    for name in SECTIONS:
        if name in headings:
            positions.append(headings.index(name))
        else:
            errors.append(f"missing section: {name}")
    if positions != sorted(positions):
        errors.append("sections out of order")

    if "\u2014" in text:
        errors.append("contains an em dash")
    return errors


def main(paths: list[str]) -> int:
    failed = False
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for err in check(f.read()):
                print(f"{path}: {err}")
                failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
