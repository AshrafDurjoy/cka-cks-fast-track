#!/usr/bin/env bash
# Run once on a new Mac. Installs tools with Homebrew. No Docker Desktop.
set -euo pipefail
command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh"; exit 1; }
brew install colima docker kind kubectl helm k9s jq shellcheck awscli
brew tap hashicorp/tap
brew install hashicorp/tap/terraform
echo "Done. Next: make lab-up"
