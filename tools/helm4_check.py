#!/usr/bin/env python3
"""Find Helm 3 commands in scripts, docs and workflows that change or break under Helm 4.

It reads text only. It does not run Helm and does not know your Helm version. Patterns come from a Helm 3 to Helm 4 migration guide that was opened
(computingforgeeks, updated 2026-11-30) and from search snippets (an issue about --atomic on install, a note that registry login takes a domain name only).
The Helm project's own release notes were not opened, so treat each finding as "check this", not as proof.

Levels: error = reported removed or broken, warn = deprecated or likely to change, info = behaviour changed, check your timeouts.

  atomic            --atomic is renamed --rollback-on-failure (error on install, warn on upgrade)
  force             --force is renamed --force-replace
  version-client    `helm version --client` is removed
  repo-no-update    `helm repo add --no-update` is removed
  status-show       `helm status --show-resources` and `--show-desc` are removed (always shown)
  wait              --wait now uses the watcher (kstatus) strategy: timeouts may need a second look
  post-renderer-path --post-renderer now takes the name of a plugin, not a path
  registry-login-url `helm registry login` takes a domain name only (no scheme, no path)
  oci-plain-http    an OCI registry on localhost over HTTP needs --plain-http

Run:  python3 tools/helm4_check.py [--strict] PATH...     exit 0 no errors, 1 an error (or any warning with --strict), 2 bad usage.
"""
import os
import re
import sys
from dataclasses import dataclass

EXTS = {".sh", ".bash", ".md", ".yaml", ".yml", ".mk", ".txt"}
NAMES = {"Makefile", "makefile"}
SKIP_DIRS = {"node_modules", "vendor", "__pycache__"}
SPLIT = re.compile(r"\s*(?:&&|\|\||;|\|)\s*")
HELM = re.compile(r"(?<![\w./-])helm\s+(.*)$")
LOCAL_OCI = re.compile(r"oci://(?:localhost|127\.0\.0\.1|\[::1\])(?::\d+)?")


@dataclass
class Finding:
    level: str
    code: str
    message: str
    fix: str = ""
    line: int = 0
    path: str = ""


def _flag(name, text):
    return re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", text) is not None


def _segment(args):
    out = []
    tokens = args.split()
    sub = tokens[0] if tokens else ""
    sub2 = tokens[1] if len(tokens) > 1 else ""
    if sub in ("install", "upgrade") and _flag("--atomic", args):
        out.append(Finding("error" if sub == "install" else "warn", "atomic",
                           "--atomic is renamed in Helm 4" + (" and an issue reports it failing on install (snippet)" if sub == "install" else ""),
                           "use --rollback-on-failure"))
    if sub in ("install", "upgrade", "rollback") and _flag("--force", args):
        out.append(Finding("warn", "force", "--force is renamed in Helm 4", "use --force-replace"))
    if sub == "version" and _flag("--client", args):
        out.append(Finding("error", "version-client", "helm version --client is removed in Helm 4", "use helm version (add --short if you want one line)"))
    if sub == "repo" and sub2 == "add" and _flag("--no-update", args):
        out.append(Finding("error", "repo-no-update", "helm repo add --no-update is removed in Helm 4", "drop the flag"))
    if sub == "status" and (_flag("--show-resources", args) or _flag("--show-desc", args)):
        out.append(Finding("error", "status-show", "helm status always shows resources and description in Helm 4; the flags are removed", "drop the flags"))
    if sub in ("install", "upgrade", "rollback", "uninstall") and _flag("--wait", args):
        out.append(Finding("info", "wait", "--wait uses the watcher (kstatus) strategy by default in Helm 4", "rerun a deploy and compare the time before you keep an old timeout"))
    m = re.search(r"--post-renderer(?:=|\s+)(\S+)", args)
    if m and (("/" in m.group(1)) or m.group(1).startswith(".")):
        out.append(Finding("warn", "post-renderer-path", "--post-renderer takes the name of a plugin in Helm 4, not a path", "wrap the script in a post-renderer plugin"))
    if sub == "registry" and sub2 == "login":
        rest = [t for t in args.split()[2:] if not t.startswith("-")]
        host = rest[0] if rest else ""
        if "://" in host or "/" in host:
            out.append(Finding("warn", "registry-login-url", "helm registry login takes a domain name only in Helm 4 (snippet)", "pass host or host:port, no scheme and no path"))
    if sub in ("pull", "push", "install", "upgrade", "template", "show") and LOCAL_OCI.search(args) and not _flag("--plain-http", args):
        out.append(Finding("warn", "oci-plain-http", "an OCI registry on localhost over HTTP needs --plain-http in Helm 4", "add --plain-http"))
    return out


def _logical_lines(text):
    buf, start = [], 0
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw.rstrip()
        if not buf:
            start = n
        if line.endswith("\\"):
            buf.append(line[:-1])
            continue
        buf.append(line)
        yield start, " ".join(s.strip() for s in buf)
        buf = []
    if buf:
        yield start, " ".join(s.strip() for s in buf)


def scan_text(text, path=""):
    found = []
    for lineno, line in _logical_lines(text):
        s = line.lstrip()
        if not s or s.startswith("#"):
            continue
        for seg in SPLIT.split(line):
            m = HELM.search(seg)
            if not m:
                continue
            for f in _segment(m.group(1)):
                f.line, f.path = lineno, path
                found.append(f)
    return sorted(found, key=lambda f: (f.line, f.code))


def _wanted(name):
    return name in NAMES or os.path.splitext(name)[1] in EXTS


def scan_path(path):
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    files = []
    if os.path.isfile(path):
        files = [path]
    else:
        for root, dirs, names in os.walk(path):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS)
            files += [os.path.join(root, n) for n in sorted(names) if _wanted(n)]
    found = []
    for fp in files:
        try:
            with open(fp, encoding="utf-8") as fh:
                found += scan_text(fh.read(), fp)
        except (UnicodeDecodeError, OSError):
            continue
    return found


def main(argv):
    strict = "--strict" in argv
    paths = [a for a in argv if a != "--strict"]
    if not paths:
        print("usage: helm4_check.py [--strict] PATH...")
        return 2
    found = []
    for p in paths:
        try:
            found += scan_path(p)
        except FileNotFoundError:
            print(f"{p}: no such file or directory")
            return 2
    for f in found:
        print(f"{f.path}:{f.line}: {f.level} {f.code}: {f.message} (fix: {f.fix})")
    errors = sum(f.level == "error" for f in found)
    warns = sum(f.level == "warn" for f in found)
    infos = sum(f.level == "info" for f in found)
    print(f"{errors} errors, {warns} warnings, {infos} info")
    return 1 if errors or (strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
