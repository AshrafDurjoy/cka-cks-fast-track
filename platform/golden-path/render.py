"""Render the golden-path skeleton locally, the way Backstage fetch:template would, so the output can be
YAML-parsed and dry-run against kind without running Backstage. Status: unit tested.

Handles only what the skeleton uses: ${{ values.x }} and the quoted literal ${{ '...' }}, which keeps
GitHub Actions expressions such as ${{ github.sha }} untouched. Not a full Nunjucks engine.

  python3 platform/golden-path/render.py OUT_DIR name=orders team=group:payments costCentre=cc-104
"""

import os
import re
import sys

LITERAL = re.compile(r"\$\{\{\s*'(.*?)'\s*\}\}")
VALUE = re.compile(r"\$\{\{\s*values\.([A-Za-z0-9_]+)\s*\}\}")
MARK = "\x00LIT{}\x00"


def render(text, values):
    kept = []

    def hold(m):
        kept.append(m.group(1))
        return MARK.format(len(kept) - 1)

    text = LITERAL.sub(hold, text)
    text = VALUE.sub(lambda m: str(values[m.group(1)]), text)  # KeyError on an unknown value
    for i, lit in enumerate(kept):
        text = text.replace(MARK.format(i), lit)
    return text


def render_tree(src, out, values):
    written = []
    for root, _, files in os.walk(src):
        for name in sorted(files):
            path = os.path.join(root, name)
            rel = os.path.relpath(path, src)
            with open(path) as f:
                body = render(f.read(), values)
            dest = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "w") as f:
                f.write(body)
            written.append(rel)
    return written


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    vals = dict(a.split("=", 1) for a in sys.argv[2:])
    here = os.path.dirname(os.path.abspath(__file__))
    for rel in render_tree(os.path.join(here, "skeleton"), sys.argv[1], vals):
        print(rel)
