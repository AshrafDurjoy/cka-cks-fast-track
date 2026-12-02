#!/usr/bin/env bash
# Functional test of the queue feature: with --queue, jobs go to Kueue suspended and only run once
# admitted against the team quota (gpu/kueue). Needs Kueue and gpu/kueue applied; uses team-a's
# LocalQueue "gpu". Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
NS=team-a
PORT="${PORT:-18091}"
fail() { echo "FAIL: $*" >&2; exit 1; }

(cd "$HERE" && go build -o "$HERE/.jobapi" ./cmd/jobapi)
"$HERE/.jobapi" --listen "127.0.0.1:$PORT" --namespace "$NS" --queue gpu &
pid=$!
trap 'kill $pid 2>/dev/null || true; kubectl -n team-a delete job queued-hello --ignore-not-found >/dev/null' EXIT
sleep 1
curl -s -H 'X-Team: team-a' -d '{"name":"queued-hello","image":"busybox:1.36.1","command":["echo","hi"]}' \
  "http://127.0.0.1:$PORT/jobs" >/dev/null
label="$(kubectl -n "$NS" get job queued-hello -o jsonpath='{.metadata.labels.kueue\.x-k8s\.io/queue-name}')"
[[ "$label" == "gpu" ]] || fail "Job not labelled for Kueue"
kubectl -n "$NS" get workloads 2>/dev/null | grep -q queued-hello || fail "Kueue created no Workload"
kubectl -n "$NS" wait --for=condition=complete job/queued-hello --timeout=180s >/dev/null || fail "Job never admitted and completed"
echo "PASS: job went through Kueue, was admitted and completed"
