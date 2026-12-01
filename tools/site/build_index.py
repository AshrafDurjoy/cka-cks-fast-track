"""Build site/manifest.json: every Markdown file in the repo with title, section, status,
lesson scripts and text for search. The browser (site/index.html) reads it. Status: tested here.

  python3 tools/site/build_index.py && python3 -m http.server 8000 --bind 127.0.0.1
  then open http://127.0.0.1:8000/site/
"""

import json
import os
import re
import sys

SKIP_DIRS = {".git", "node_modules", ".terraform", "target", "__pycache__", "site", "practice", ".venv"}
SCRIPTS = ("setup.sh", "verify.sh", "solution.sh", "reset.sh", "run.sh")
TEXT_CAP = 20000
STATUS = re.compile(r"^Status:\s*(.+?)\.?\s*$", re.M | re.I)


def _title(text, fallback):
    m = re.search(r"^#\s+(.+)$", text, re.M)
    return m.group(1).strip() if m else fallback


def build(root):
    docs = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            if not name.endswith(".md"):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            with open(full, encoding="utf-8", errors="replace") as f:
                text = f.read()
            m = STATUS.search(text)
            docs.append({
                "path": rel,
                "title": _title(text, rel),
                "section": rel.split("/")[0] if "/" in rel else "(top)",
                "status": m.group(1).lower() if m else "",
                "scripts": [s for s in SCRIPTS if os.path.isfile(os.path.join(dirpath, s))] if name == "README.md" else [],
                "text": text[:TEXT_CAP],
            })
    docs.sort(key=lambda d: (d["path"] != "README.md", d["path"]))
    return {"docs": docs}


def write_manifest(root, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    data = build(root)
    with open(out, "w") as f:
        json.dump(data, f)
    return len(data["docs"])


if __name__ == "__main__":
    repo = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "../.."))
    n = write_manifest(repo, os.path.join(repo, "site", "manifest.json"))
    print(f"indexed {n} markdown files into site/manifest.json")
