#!/usr/bin/env bash
# Checks the laptop has every tool the lab needs. Lists all missing tools, then exits 1 if any.
# Status: not run
set -euo pipefail

required=(colima docker kind kubectl helm jq)
missing=0
for tool in "${required[@]}"; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "missing: $tool"
    missing=1
  fi
done

if ((missing)); then
  echo "Install with: brew bundle --file=Brewfile" >&2
  exit 1
fi
echo "preflight ok"
