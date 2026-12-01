#!/usr/bin/env bash
# PASS when argo_check finds no problems in lab/ and the tree still has what it must keep. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LAB="$HERE/lab"
fail() { echo "FAIL: $1" >&2; exit 1; }
[[ -d "$LAB" ]] || fail "run setup.sh first"
out="$(python3 "$HERE/argo_check.py" "$LAB")" || fail "problems remain: $out"
python3 - "$LAB" <<'PY' || fail "something that must stay was removed or changed"
import os, sys, yaml
root = sys.argv[1]
docs = []
for d, _, names in os.walk(root):
    for n in names:
        if n.endswith((".yaml", ".yml")):
            with open(os.path.join(d, n)) as f:
                docs += [x for x in yaml.safe_load_all(f) if isinstance(x, dict)]
kinds = {}
for x in docs:
    kinds.setdefault(x["kind"], []).append(x)
assert kinds.get("Deployment"), "the Deployment is gone"
mig = [j for j in kinds.get("Job", []) if "migrate" in j["metadata"]["name"]]
assert mig, "the migration Job is gone"
assert mig[0]["metadata"].get("annotations", {}).get("argocd.argoproj.io/hook") == "PreSync", "the migration must be a PreSync hook"
app = kinds["Application"][0]
assert "automated" in app["spec"]["syncPolicy"], "auto-sync was removed"
assert any(j["metadata"]["name"] == "notify-team" for j in kinds["Job"]), "notify-team is gone"
PY
echo "PASS: no hook or wave problems, and the Deployment, the PreSync migration and auto-sync are still there"
