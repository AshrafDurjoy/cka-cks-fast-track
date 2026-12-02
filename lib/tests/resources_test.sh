#!/usr/bin/env bash
# Tests for lib/resources.sh using the fake-value hooks. Plain bash, no bats needed. Status: run on the work Mac.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../resources.sh
source "$HERE/../resources.sh"
fails=0
t() { # t <name> <expected rc> <command...>
  local name=$1 want=$2 rc
  shift 2
  "$@" >/dev/null 2>&1
  rc=$?
  if [[ $rc -eq $want ]]; then echo "ok   $name"; else echo "FAIL $name (rc $rc, want $want)"; fails=$((fails + 1)); fi
}
export RESOURCE_FAKE_MEM_MB=6000 RESOURCE_FAKE_DISK_GB=40 RESOURCE_FAKE_VM_MB=8192

t "enough of everything passes" 0 require_resources 5000 20 lab
t "short memory fails" 1 require_resources 7000 20 lab
t "short disk fails" 1 require_resources 5000 50 lab
t "small VM fails" 1 require_resources 5000 20 lab 12000
t "big enough VM passes" 0 require_resources 5000 20 lab 8000
t "skip flag passes" 0 env SKIP_RESOURCE_CHECK=1 bash -c "source $HERE/../resources.sh; RESOURCE_FAKE_MEM_MB=1 RESOURCE_FAKE_DISK_GB=1 require_resources 9000 99 lab"
t "warn only passes" 0 env RESOURCE_CHECK_WARN_ONLY=1 bash -c "source $HERE/../resources.sh; RESOURCE_FAKE_MEM_MB=1 RESOURCE_FAKE_DISK_GB=1 require_resources 9000 99 lab"

ck() { # ck <name> <condition result 0/1>
  if [[ $2 -eq 0 ]]; then echo "ok   $1"; else echo "FAIL $1"; fails=$((fails + 1)); fi
}
msg="$(require_resources 7000 50 lab 2>&1)"
ok=1
if [[ "$msg" == *"Close Chrome"* && "$msg" == *"docker system prune"* ]]; then ok=0; fi
ck "message names the fix" "$ok"

unset RESOURCE_FAKE_MEM_MB RESOURCE_FAKE_DISK_GB RESOURCE_FAKE_VM_MB
m="$(free_mem_mb)"; d="$(free_disk_gb)"
ok=1
if [[ "$m" =~ ^[0-9]+$ && "$m" -gt 0 ]]; then ok=0; fi
ck "real memory reading ($m MB)" "$ok"
ok=1
if [[ "$d" =~ ^[0-9]+$ && "$d" -gt 0 ]]; then ok=0; fi
ck "real disk reading ($d GB)" "$ok"

if [[ $fails -eq 0 ]]; then echo "all passed"; else echo "$fails failed"; exit 1; fi
