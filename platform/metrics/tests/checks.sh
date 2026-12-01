#!/usr/bin/env bash
# Integration, functional and end to end for B71 (no cluster needed):
#  integration: a temp git repo with deploy tags -> from_git -> weekly report with fixture incidents and a
#               catalog rendered from the B52 golden-path skeleton; dashboard JSON parses
#  functional:  the rendered golden-path component counts as adopted (100%), a hand-made one does not
#  end to end:  the same chain on this repository's own git history (no deploy tags: zero deploys handled)
# Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" "$ROOT/platform/golden-path" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
G=(git -C "$W/repo" -c commit.gpgsign=false -c tag.gpgsign=false)
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.test GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.test

mkdir "$W/repo"; "${G[@]}" init -q
for i in 0 1 2 3; do
  ts=$((1000000 + i * 7200))
  echo "$i" > "$W/repo/f$i"
  GIT_AUTHOR_DATE="@$ts +0000" GIT_COMMITTER_DATE="@$ts +0000" "${G[@]}" add .
  GIT_AUTHOR_DATE="@$ts +0000" GIT_COMMITTER_DATE="@$ts +0000" "${G[@]}" commit -q -m "c$i"
  if (( i % 2 == 1 )); then
    GIT_COMMITTER_DATE="@$((ts + 1800)) +0000" "${G[@]}" tag -a "deploy-orders-$i" -m d
  fi
done
python3 "$HERE/from_git.py" "$W/repo" > "$W/events.json"
python3 -c "import json,sys; e=json.load(open(sys.argv[1])); assert len(e['commits'])==4 and len(e['deploys'])==2, e" "$W/events.json" \
  || fail "from_git counts"

python3 "$ROOT/platform/golden-path/render.py" "$W/svc" name=orders team=group:payments costCentre=cc-104 >/dev/null
python3 - "$W/svc/catalog-info.yaml" > "$W/catalog.json" <<'PY'
import json, sys, yaml
gp = yaml.safe_load(open(sys.argv[1]))
hand = {"kind": "Component", "metadata": {"name": "legacy", "tags": []}, "spec": {"owner": "group:payments"}}
print(json.dumps([gp, hand]))
PY
LEAD="$(python3 -c "import json,sys; e=json.load(open(sys.argv[1])); print(e['deploys'][0]['sha'])" "$W/events.json")"
printf '[{"start": 1009000, "end": 1012600, "deploy_sha": "%s"}]\n' "$LEAD" > "$W/incidents.json"
md="$(python3 "$HERE/weekly.py" "$W/events.json" "$W/incidents.json" "$W/catalog.json" --days 7)"
grep -q '| Deploys per week | 2.0 |' <<<"$md" || fail "deploys line: $md"
grep -q '| Change failure rate | 50% |' <<<"$md" || fail "cfr line: $md"
grep -q '| Time to restore p50 | 1.0 h |' <<<"$md" || fail "restore line: $md"
grep -q '| Golden-path adoption | 50% |' <<<"$md" || fail "adoption should be 1 of 2: $md"
python3 "$HERE/weekly.py" --dashboard | python3 -c "import json,sys; assert len(json.load(sys.stdin)['panels'])==5" || fail "dashboard"
echo "integration and functional: PASS"

python3 "$HERE/from_git.py" "$ROOT" > "$W/self.json"
echo "[]" > "$W/none.json"
python3 "$HERE/weekly.py" "$W/self.json" "$W/none.json" "$W/catalog.json" --days 28 | grep -q '| Deploys per week | 0.0 |' \
  || fail "own history should report zero deploys (no deploy tags)"
for t in tests/test_dora.py tests/test_git_and_report.py; do python3 "$HERE/$t" >/dev/null 2>&1 || fail "$t"; done
echo "end to end on this repo: PASS"
