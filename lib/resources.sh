#!/usr/bin/env bash
# Memory and disk guard for heavy labs. Source it, do not run it. Status: syntax and unit checked only,
# never run on the M1.
#
#   require_resources <min_free_mem_mb> <min_free_disk_gb> <label> [min_vm_mem_mb]
#
# Checks free memory on the Mac, free disk under $HOME and, when docker answers, the memory given to the
# Colima VM. Prints what it found. Fails (return 1) when one is short, so a script under "set -e" stops
# before it starts a cluster that would be killed halfway.
#
# Overrides:
#   SKIP_RESOURCE_CHECK=1       skip the check
#   RESOURCE_CHECK_WARN_ONLY=1  print the problem but carry on
# Test hooks (used by lib/tests/resources_test.sh):
#   RESOURCE_FAKE_MEM_MB, RESOURCE_FAKE_DISK_GB, RESOURCE_FAKE_VM_MB

# free_mem_mb prints memory that can be handed out now: free + inactive + speculative pages on macOS,
# MemAvailable on Linux.
free_mem_mb() {
  if [[ -n "${RESOURCE_FAKE_MEM_MB:-}" ]]; then
    echo "$RESOURCE_FAKE_MEM_MB"
    return 0
  fi
  if [[ "$(uname -s)" == Darwin ]]; then
    vm_stat | awk '
      /page size of/ { ps = $8 }
      /^Pages free/ { f = $3 }
      /^Pages inactive/ { i = $3 }
      /^Pages speculative/ { s = $3 }
      END { gsub(/\./, "", f); gsub(/\./, "", i); gsub(/\./, "", s);
            printf "%d\n", (f + i + s) * ps / 1048576 }'
  else
    awk '/^MemAvailable:/ { printf "%d\n", $2 / 1024 }' /proc/meminfo
  fi
}

# free_disk_gb prints free space in GB on the volume that holds $HOME.
free_disk_gb() {
  if [[ -n "${RESOURCE_FAKE_DISK_GB:-}" ]]; then
    echo "$RESOURCE_FAKE_DISK_GB"
    return 0
  fi
  df -Pk "$HOME" | awk 'NR == 2 { printf "%d\n", $4 / 1048576 }'
}

# vm_mem_mb prints the memory the container VM has, or nothing when docker is not answering.
vm_mem_mb() {
  if [[ -n "${RESOURCE_FAKE_VM_MB:-}" ]]; then
    echo "$RESOURCE_FAKE_VM_MB"
    return 0
  fi
  command -v docker >/dev/null 2>&1 || return 0
  local bytes
  bytes="$(docker info --format '{{.MemTotal}}' 2>/dev/null || true)"
  [[ "$bytes" =~ ^[0-9]+$ && "$bytes" -gt 0 ]] || return 0
  echo $((bytes / 1048576))
}

require_resources() {
  local need_mem="${1:?min free memory in MB}" need_disk="${2:?min free disk in GB}"
  local label="${3:?label}" need_vm="${4:-0}"
  if [[ "${SKIP_RESOURCE_CHECK:-0}" == 1 ]]; then
    echo "resources: check skipped for $label" >&2
    return 0
  fi
  local mem disk vm problems=()
  mem="$(free_mem_mb)"
  disk="$(free_disk_gb)"
  vm="$(vm_mem_mb)"
  echo "resources for $label: memory free ${mem} MB (want ${need_mem}), disk free ${disk} GB (want ${need_disk})${vm:+, VM memory ${vm} MB (want ${need_vm})}" >&2

  if [[ "$mem" =~ ^[0-9]+$ ]] && ((mem < need_mem)); then
    problems+=("Only ${mem} MB of memory is free, ${label} wants ${need_mem} MB. Close Chrome and other heavy apps, and delete any other kind or Lima cluster first.")
  fi
  if [[ "$disk" =~ ^[0-9]+$ ]] && ((disk < need_disk)); then
    problems+=("Only ${disk} GB of disk is free, ${label} wants ${need_disk} GB. Run 'docker system prune -a', 'kind delete clusters --all' and 'limactl prune'.")
  fi
  if [[ -n "$vm" && "$need_vm" -gt 0 ]] && ((vm < need_vm)); then
    problems+=("The container VM has ${vm} MB, ${label} wants ${need_vm} MB. Restart it larger: colima stop && colima start --cpu 6 --memory $((need_vm / 1024 + 1)).")
  fi

  if ((${#problems[@]} == 0)); then
    return 0
  fi
  local p
  for p in "${problems[@]}"; do echo "resources: $p" >&2; done
  if [[ "${RESOURCE_CHECK_WARN_ONLY:-0}" == 1 ]]; then
    echo "resources: carrying on because RESOURCE_CHECK_WARN_ONLY=1" >&2
    return 0
  fi
  echo "resources: stopping. Set SKIP_RESOURCE_CHECK=1 to run anyway." >&2
  return 1
}
