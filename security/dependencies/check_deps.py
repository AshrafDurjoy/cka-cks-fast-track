"""Dependency and CI-host supply chain checks for one repository. Status: unit tested.

Rules (2026 incidents: axios, kube-health-tools, LiteLLM, agent-framework; sweep 69 and 73 snippets):
1. Python requirements files pin every package with a hash (pip --require-hashes refuses anything else).
2. A package.json has a lockfile, and .npmrc sets ignore-scripts=true (install scripts are how most
   poisoned packages run) and a minimum release age of at least 3 days (most malicious versions are
   pulled within hours). The .npmrc key name for the age gate is not checked; see README.
3. A uv project sets exclude-newer (its age gate) in [tool.uv].
4. CI workflows that use a cloud CLI or secrets use OIDC (permissions id-token: write) and never read a
   long-lived kubeconfig or cloud key from secrets.

  python3 security/dependencies/check_deps.py <repo>
"""

import glob
import os
import re
import sys

MIN_AGE_DAYS = 3
LONG_LIVED = re.compile(r"secrets\.(\w*(KUBECONFIG|KUBE_CONFIG|AWS_SECRET_ACCESS_KEY|AWS_ACCESS_KEY_ID|GCP_SA_KEY)\w*)")
TOUCHES_CLOUD = re.compile(r"\b(aws|gcloud|az)\s|secrets\.")  # a kind cluster in CI needs no credentials


def _logical_lines(text):
    out, cur = [], ""
    for raw in text.splitlines():
        line = raw.split(" #")[0].rstrip()
        if line.startswith("#"):
            continue
        if line.endswith("\\"):
            cur += line[:-1] + " "
            continue
        cur += line
        if cur.strip():
            out.append(cur.strip())
        cur = ""
    return out


def check_requirements(repo):
    out = []
    for path in glob.glob(os.path.join(repo, "**", "requirements*.txt"), recursive=True):
        with open(path) as f:
            for line in _logical_lines(f.read()):
                if line.startswith("-"):
                    continue
                if "--hash=sha256:" not in line:
                    out.append(f"{os.path.relpath(path, repo)}: '{line.split()[0]}' has no --hash")
    return out


def _npmrc(repo):
    p = os.path.join(repo, ".npmrc")
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return dict(line.strip().split("=", 1) for line in f if "=" in line and not line.startswith(("#", ";")))


def check_npm(repo):
    if not os.path.exists(os.path.join(repo, "package.json")):
        return []
    out = []
    if not any(os.path.exists(os.path.join(repo, n)) for n in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock")):
        out.append("package.json without a lockfile")
    rc = _npmrc(repo)
    if rc.get("ignore-scripts") != "true":
        out.append(".npmrc: set ignore-scripts=true")
    try:
        age = float(rc.get("min-release-age", "0"))
    except ValueError:
        age = 0
    if age < MIN_AGE_DAYS:
        out.append(f".npmrc: set min-release-age to at least {MIN_AGE_DAYS} (days)")
    return out


def check_uv(repo):
    p = os.path.join(repo, "pyproject.toml")
    if not os.path.exists(p):
        return []
    with open(p) as f:
        text = f.read()
    if "[tool.uv]" in text and "exclude-newer" not in text:
        return ["pyproject.toml: [tool.uv] without exclude-newer (age gate)"]
    return []


def check_workflows(repo):
    out = []
    for path in glob.glob(os.path.join(repo, ".github", "workflows", "*.y*ml")):
        with open(path) as f:
            text = f.read()
        rel = os.path.relpath(path, repo)
        for m in LONG_LIVED.finditer(text):
            out.append(f"{rel}: long-lived credential secrets.{m.group(1)}; use OIDC and short-lived tokens")
        if TOUCHES_CLOUD.search(text) and "id-token: write" not in text:
            out.append(f"{rel}: uses cloud or secrets without permissions id-token: write (OIDC)")
    return out


def check(repo):
    return check_requirements(repo) + check_npm(repo) + check_uv(repo) + check_workflows(repo)


if __name__ == "__main__":
    found = check(sys.argv[1] if len(sys.argv) > 1 else ".")
    print("\n".join(found) or "OK: dependency and CI-host rules pass")
    sys.exit(1 if found else 0)
