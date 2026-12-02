#!/usr/bin/env bash
# Integration for B84: unit suite, then the command line on the fixtures (NOSPACE with an alarm, a healthy cluster, an old etcd, live
# data near the quota, a CORRUPT alarm), exit codes, and refusal of bad input. The tool only prints commands, and this script
# checks it never prints one that is not an etcdctl line. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_etcd_space.py" >/dev/null 2>&1 || fail "unit tests"
run() { python3 "$HERE/etcd_space.py" "$@" || true; }

rc=0; out="$(python3 "$HERE/etcd_space.py" --alarms "$HERE/fake/alarms.txt" < "$HERE/fake/status-nospace.json")" || rc=$?
[[ $rc -eq 2 ]] || fail "NOSPACE should exit 2, got $rc"
grep -q 'etcd state: NOSPACE' <<<"$out" || fail "state line"
grep -q '1\. etcdctl compact 9662972' <<<"$out" || fail "compact step"
grep -q '6\. etcdctl --endpoints=https://etcd-2:2379 defrag   # leader, last' <<<"$out" || fail "leader not last"
grep -q '7\. etcdctl alarm disarm' <<<"$out" || fail "disarm step"
# every numbered step is an etcdctl command
if grep -E '^ +[0-9]+\. ' <<<"$out" | grep -qv 'etcdctl'; then fail "a step is not an etcdctl command"; fi

rc=0; python3 "$HERE/etcd_space.py" < "$HERE/fake/status-ok.json" | grep -q 'etcd state: OK' || rc=1
[[ $rc -eq 0 ]] || fail "healthy cluster should read OK"
python3 "$HERE/etcd_space.py" < "$HERE/fake/status-ok.json" >/dev/null || fail "OK should exit 0"
if python3 "$HERE/etcd_space.py" < "$HERE/fake/status-ok.json" | grep -q 'Recovery order'; then fail "OK printed a plan"; fi

grep -q '3.5.0 to 3.5.5' <<<"$(run --alarms "$HERE/fake/alarms.txt" < "$HERE/fake/status-old-version.json")" || fail "old version note"
grep -q 'defrag will not free enough' <<<"$(run --alarms "$HERE/fake/alarms.txt" < "$HERE/fake/status-inuse-full.json")" || fail "in-use note"
corrupt="$(run --alarms "$HERE/fake/alarms-corrupt.txt" < "$HERE/fake/status-nospace.json")"
grep -q 'CORRUPT' <<<"$corrupt" || fail "corrupt note"
if grep -q 'etcdctl .*defrag' <<<"$corrupt"; then fail "a CORRUPT cluster was given a defrag step"; fi

if echo 'not json' | python3 "$HERE/etcd_space.py" >/dev/null 2>&1; then fail "bad input accepted"; fi
if python3 "$HERE/etcd_space.py" --alarms /no/such/file < "$HERE/fake/status-ok.json" >/dev/null 2>&1; then fail "missing alarms file accepted"; fi
echo "PASS: fixtures give the expected state, order, notes and exit codes; corrupt gets no defrag"
