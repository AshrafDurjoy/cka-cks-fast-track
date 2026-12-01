# Everything the course needs on a fresh Apple Silicon Mac. Status: not run.
# Install: brew bundle --file=Brewfile
tap "hashicorp/tap"

# Runtime and clusters
brew "colima"          # container runtime VM (no Docker Desktop); also installs lima for the kubeadm lab
brew "docker"          # docker CLI only
brew "kind"
brew "kubernetes-cli"  # kubectl
brew "helm"
brew "kustomize"
brew "etcd"            # etcdctl client for backup drills

# Shell and test tooling
brew "jq"
brew "yq"
brew "shellcheck"
brew "bats-core"
brew "python@3.12"     # tools/ needs Python 3.10+

# Terraform and AWS
brew "hashicorp/tap/terraform"
brew "tflint"
brew "awscli"
brew "infracost"       # cost estimate before any apply

# Security (CKS)
brew "trivy"
brew "cosign"
brew "syft"
brew "kube-linter"
brew "istioctl"

# Platform
brew "argocd"
brew "hey"             # HTTP load generator for measured numbers in step 7
brew "k9s"
