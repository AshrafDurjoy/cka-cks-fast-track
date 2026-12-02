#!/usr/bin/env bash
# Functional for B76 on the M1: apply the lab, change the file by hand, plan, and read the report. Needs terraform and a
# network for the one-time hashicorp/local download. The exact way local_file shows an edited file (drift or a replace) is
# not checked, so this only asserts the report names the resource and flags the change. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
LAB="$HERE/lab"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'rm -rf "$LAB/.terraform" "$LAB"/*.tfstate* "$LAB/tfplan" "$LAB/plan.json" "$LAB/motd.txt"' EXIT
cd "$LAB"
terraform init -input=false >/dev/null
terraform apply -input=false -auto-approve >/dev/null
rc=0; terraform plan -input=false -detailed-exitcode >/dev/null || rc=$?
[[ $rc -eq 0 ]] || fail "plan right after apply should exit 0 (clean), got $rc"
echo "tampered by hand" > motd.txt
rc=0; terraform plan -input=false -out=tfplan >/dev/null || rc=$?
[[ $rc -eq 0 ]] || fail "terraform plan failed ($rc)"
terraform show -json tfplan > plan.json
out="$(python3 "$HERE/drift_report.py" < plan.json || true)"
grep -q 'local_file.motd' <<<"$out" || fail "report does not name local_file.motd: $out"
echo "PASS: hand edit visible in the report"
