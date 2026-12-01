# Set up a new laptop

Status: not run. Target: Apple Silicon Mac, macOS, Homebrew.

## 1. Clone with personal identity

```bash
mkdir -p ~/personal-repos && cd ~/personal-repos
gh auth login                     # personal account
gh repo clone AshrafDurjoy/cka-cks-fast-track
cd cka-cks-fast-track
git config user.name  "AshrafDurjoy"
git config user.email "AshrafDurjoy@users.noreply.github.com"
git config user.email             # check: must print the noreply address
```

On a personal-only laptop a repo-local identity is fine. On a shared work laptop use one-shot `git -c user.name=... -c user.email=... commit` instead.

## 2. Install tools

```bash
brew bundle --file=Brewfile
labs/preflight.sh                 # prints "preflight ok" or the missing tools
```

## 3. Offline tests (no cluster needed)

```bash
make test
```

Expect: Python unit tests pass, bats structure tests pass, shellcheck clean. Fix anything red before starting a cluster.

## 4. First cluster (step 1)

```bash
make lab-rebuild                  # starts Colima, deletes and recreates kind-cka, checks 3 Ready nodes
LAB_LIVE=1 bats labs/tests/lab.bats
```

Record the rebuild time printed at the end in `docs/tracker.md`.

Resources: Colima is set to 6 CPU, 12 GiB RAM, 80 GiB disk in `labs/versions.env`. Lower them there if the laptop is smaller. kind-cka plus kind-cks together need about 6 GiB. The kubeadm lab adds 2 VMs at 2 CPU / 2 GiB each. Do not run all three at once on a 16 GiB machine.

## 5. Check exam versions before relying on the labs

Open the CKA and CKS pages and the candidate handbook. Set `KUBE_VERSION`, `KIND_NODE_IMAGE`, `KUBEADM_MINOR` and `KUBEADM_UPGRADE_MINOR` in `labs/versions.env` to match the current exam. kind only ships node images for some patch versions; check the kind release notes.

## 6. AWS (only from step 3)

Use a personal AWS account in its own AWS Organization, never a work one. See `terraform/README.md`. Create the budget alarm before anything else.
