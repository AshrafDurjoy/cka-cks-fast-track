"""Read the repo's own files for the Streamlit viewer (ui/app.py).

Everything here reads real files or runs the repo's own scripts. Nothing is
made up. Where a file says a level was not run, the viewer says so too.
Status: unit tested on the work Mac against this repo.
"""
import os
import re
import subprocess
import sys

BACKLOG = "docs/build-backlog.md"
LOOP2_INDEX = "docs/loop-2-index.md"
RUN_ORDER = "docs/lab-run-order-16gb.md"
UNCHECKED_SCRIPT = "scripts/unchecked-claims.sh"
UNCHECKED_RE = re.compile(r"not checked|from memory|not verified", re.I)
PERF_RE = re.compile(r"def test_\w*(speed|perf|fast|under|scale|large|\d+k)", re.I)

# Checkers that run on a pasted file. mode "stdin" pipes the text, "file"
# writes it to a temp file and passes the path. exit explains the codes.
TOOLS = {
    "Drain blockers (PDB)": {
        "script": "cka/cluster-admin/10-drain-pdb-readiness/pdb_check.py",
        "mode": "stdin", "args": [], "fixtures": "cka/cluster-admin/10-drain-pdb-readiness/fake",
        "input": "kubectl get pods,pdb -A -o json",
        "exit": "0 nothing blocks a drain, 1 a blocker found",
    },
    "Terraform drift": {
        "script": "terraform/drift/drift_report.py",
        "mode": "stdin", "args": [], "fixtures": "terraform/drift/fake",
        "input": "terraform show -json plan.out",
        "exit": "0 nothing to flag, 1 drift, 2 danger",
    },
    "etcd space": {
        "script": "cka/cluster-admin/12-etcd-nospace/etcd_space.py",
        "mode": "stdin", "args": [], "fixtures": "cka/cluster-admin/12-etcd-nospace/fake",
        "input": "etcdctl endpoint status -w json",
        "exit": "0 ok, non-zero needs action",
    },
    "Alert rule lint": {
        "script": "observability/rule-lint/rule_lint.py",
        "mode": "file", "args": [], "fixtures": "observability/rule-lint/fake",
        "input": "a Prometheus rule file or PrometheusRule YAML",
        "exit": "0 no errors, non-zero errors found",
    },
    "Ingress audit": {
        "script": "cka/networking/12-ingress-to-gateway/ingress_audit.py",
        "mode": "file", "args": [], "fixtures": "cka/networking/12-ingress-to-gateway/fake",
        "input": "kubectl get ingress -A -o json",
        "exit": "0 no blockers, 1 a blocker found",
    },
    "Rightsizing": {
        "script": "finops/rightsizing/rightsize.py",
        "mode": "file", "args": [], "fixtures": "finops/rightsizing/fake",
        "input": "usage percentiles JSON (see the README)",
        "exit": "0 report written",
    },
    "VPA recommendation": {
        "script": "finops/vpa-sim/vpa_sim.py",
        "mode": "file", "args": [], "fixtures": "finops/vpa-sim/fixtures",
        "input": "hourly CPU and daily memory peaks JSON",
        "exit": "0 report written",
    },
}


def _read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


def _cells(line):
    parts = re.split(r"(?<!\\)\|", line.strip())
    return [p.strip().replace("\\|", "|") for p in parts[1:-1]]


def parse_md_table(text, header_startswith):
    """Rows of the first Markdown table whose header line starts with the text."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(header_startswith):
            head = _cells(line)
            rows = []
            for row in lines[i + 2:]:
                if not row.strip().startswith("|"):
                    break
                cells = _cells(row)
                cells += [""] * (len(head) - len(cells))
                rows.append(dict(zip(head, cells)))
            return rows
    return []


def first_path(text, root):
    """First backticked path in the text that exists in the repo."""
    for cand in re.findall(r"`([^`\s]+)`", text):
        cand = cand.strip("/")
        if "/" in cand and os.path.exists(os.path.join(root, cand)):
            return cand
    return None


def load_backlog(root):
    out = []
    for line in _read(root, BACKLOG).splitlines():
        if not re.match(r"^\| B\d+ \|", line):
            continue
        cells = [c for c in _cells(line)]
        filled = [c for c in cells if c]
        path = first_path(cells[1], root) if len(cells) > 1 else None
        # Use the item's folder, not its main file, unless the folder is a
        # shared top-level one like tools/ (that would claim every tool's tests).
        if path and os.path.isfile(os.path.join(root, path)) and "/" in os.path.dirname(path):
            path = os.path.dirname(path)
        out.append({
            "id": cells[0],
            "item": cells[1] if len(cells) > 1 else "",
            "status": filled[-1] if len(filled) > 2 else "",
            "path": path,
        })
    return out


def _files(root, path):
    base = os.path.join(root, path)
    if os.path.isfile(base):
        base = os.path.dirname(base)
    found = []
    for dirpath, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
        found += [os.path.join(dirpath, f) for f in files]
    return found


def test_levels(root, path):
    """Which test files exist for an item. Existing is not the same as run."""
    lv = dict.fromkeys(["unit", "integration", "functional", "e2e", "acceptance", "performance"], False)
    if not path or not os.path.exists(os.path.join(root, path)):
        return lv
    if os.path.isfile(os.path.join(root, path)):
        return lv  # a single shared file (e.g. tools/x.py): tests live elsewhere, say none found
    for f in _files(root, path):
        name = os.path.basename(f)
        if (name.startswith("test_") and name.endswith(".py")) or name.endswith("_test.go") or name.endswith(".bats"):
            lv["unit"] = True
            try:
                with open(f, encoding="utf-8", errors="ignore") as fh:
                    if PERF_RE.search(fh.read()):
                        lv["performance"] = True
            except OSError:
                pass
        elif name in ("integration.sh", "test-integration.sh"):
            lv["integration"] = True
        elif name in ("functional.sh",):
            lv["functional"] = True
        elif name in ("e2e.sh",):
            lv["e2e"] = True
        elif name == "acceptance.md":
            lv["acceptance"] = True
        elif name.startswith("perf") or name.startswith("bench"):
            lv["performance"] = True
    return lv


def load_loop2_index(root):
    return parse_md_table(_read(root, LOOP2_INDEX), "| Item |")


def load_run_order(root):
    return parse_md_table(_read(root, RUN_ORDER), "| Step |")


def load_run_order_rules(root):
    text = _read(root, RUN_ORDER)
    start = text.find("## The three rules")
    end = text.find("## Order")
    return text[start:end].strip() if start >= 0 else ""


def unchecked_counts(root, top=50):
    """Run scripts/unchecked-claims.sh and parse its 'count  path' lines."""
    res = subprocess.run(["bash", UNCHECKED_SCRIPT, str(int(top))], cwd=root,
                         capture_output=True, text=True, timeout=60)
    rows = []
    for line in res.stdout.splitlines():
        m = re.match(r"^\s*(\d+)\s+(\S+)$", line)
        if m:
            rows.append({"count": int(m.group(1)), "file": m.group(2).removeprefix("./")})
    return rows


def _inside(root, rel):
    full = os.path.realpath(os.path.join(root, rel))
    if not full.startswith(os.path.realpath(root) + os.sep):
        raise ValueError("path is outside the repo: %s" % rel)
    return full


def unchecked_lines(root, rel):
    full = _inside(root, rel)
    out = []
    with open(full, encoding="utf-8", errors="ignore") as f:
        for n, line in enumerate(f, 1):
            if UNCHECKED_RE.search(line):
                out.append((n, line.rstrip()))
    return out


def tool_fixtures(root, name):
    d = TOOLS[name]["fixtures"]
    full = os.path.join(root, d)
    if not os.path.isdir(full):
        return []
    return sorted(os.path.join(d, f) for f in os.listdir(full)
                  if os.path.isfile(os.path.join(full, f)) and not f.startswith("."))


def run_tool(root, name, text, timeout=30):
    """Run one checker on the text. Returns (exit code, stdout, stderr)."""
    t = TOOLS[name]
    cmd = [sys.executable, os.path.join(root, t["script"])] + list(t["args"])
    tmp = None
    try:
        if t["mode"] == "file":
            scratch = os.environ.get("KIROCREW_SCRATCH") or None
            import tempfile
            fd, tmp = tempfile.mkstemp(suffix=".input", dir=scratch)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
            res = subprocess.run(cmd + [tmp], cwd=root, capture_output=True, text=True, timeout=timeout)
        else:
            res = subprocess.run(cmd, cwd=root, input=text, capture_output=True, text=True, timeout=timeout)
        return res.returncode, res.stdout, res.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "timed out after %d s" % timeout
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)


def run_offline(root, timeout=900):
    """Run scripts/offline-regression.sh. Slow (about 90 s)."""
    res = subprocess.run(["bash", "scripts/offline-regression.sh"], cwd=root,
                         capture_output=True, text=True, timeout=timeout)
    return res.returncode, res.stdout + res.stderr
