#!/usr/bin/env bash
# Integration test: the real jobapi binary against a real API server (kind). Submit a job over HTTP,
# check kubectl sees the Job, poll the API until it reports Succeeded. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
NS=jobapi-it
PORT="${PORT:-18090}"
fail() { echo "FAIL: $*" >&2; exit 1; }

kubectl create ns "$NS" --dry-run=client -o yaml | kubectl apply -f - >/dev/null
(cd "$HERE" && go build -o "$HERE/.jobapi" ./cmd/jobapi)
"$HERE/.jobapi" --listen "127.0.0.1:$PORT" --namespace "$NS" &
pid=$!
trap 'kill $pid 2>/dev/null || true; kubectl delete ns "$NS" --wait=false >/dev/null 2>&1 || true' EXIT
sleep 1

resp="$(curl -s -H 'X-Team: team-a' -d '{"name":"hello","image":"busybox:1.36.1","command":["echo","hi"]}' "http://127.0.0.1:$PORT/jobs")"
id="$(python3 -c 'import json,sys;print(json.loads(sys.argv[1])["id"])' "$resp")" || fail "no id in $resp"
kubectl -n "$NS" get job hello >/dev/null || fail "Job hello not created"
for _ in $(seq 60); do
  phase="$(curl -s -H 'X-Team: team-a' "http://127.0.0.1:$PORT/jobs/$id" | python3 -c 'import json,sys;print(json.load(sys.stdin)["phase"])')"
  [[ "$phase" == "Succeeded" ]] && break
  sleep 2
done
[[ "$phase" == "Succeeded" ]] || fail "job phase is $phase after 2 minutes"
echo "PASS: submitted through the API, ran as a Kubernetes Job, reported Succeeded"
