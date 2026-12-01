#!/bin/bash
# Start munge (shared key), then slurmctld or slurmd in the foreground. Status: not run.
#   entrypoint.sh controller | entrypoint.sh node
set -euo pipefail
ROLE="${1:-node}"
KEY=/etc/munge/munge.key

if [[ "$ROLE" == "controller" && ! -s "$KEY" ]]; then
  dd if=/dev/urandom of="$KEY" bs=1 count=1024 status=none
fi
for _ in $(seq 30); do [[ -s "$KEY" ]] && break; sleep 1; done
[[ -s "$KEY" ]] || { echo "no munge key after 30 s" >&2; exit 1; }
chown munge:munge "$KEY" && chmod 400 "$KEY"
mkdir -p /run/munge && chown munge:munge /run/munge
su -s /bin/sh munge -c "munged"

case "$ROLE" in
  controller) exec slurmctld -D -vvv ;;
  node)       exec slurmd -D -vvv ;;
  *)          echo "role must be controller or node" >&2; exit 2 ;;
esac
