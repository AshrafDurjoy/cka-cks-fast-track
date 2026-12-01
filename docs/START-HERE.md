# Start here (on your personal MacBook)

Everything in this repo was written on another machine. Nothing was installed or run there, except syntax checks (`bash -n`) and `shellcheck` on the shell scripts. Treat every command as "not run" until you run it and it works.

## First hour

```bash
gh auth login                      # personal account AshrafDurjoy
git clone https://github.com/AshrafDurjoy/cka-cks-fast-track.git
cd cka-cks-fast-track
git config user.name  "AshrafDurjoy"
git config user.email "AshrafDurjoy@users.noreply.github.com"

make bootstrap      # installs colima, docker CLI, kind, kubectl, helm, k9s, terraform, awscli, shellcheck
make lab-up         # starts Colima, creates a 3-node kind cluster named "cka"
make verify         # 4 checks, all should say PASS
make selftest       # proves the 15 troubleshooting scenarios are valid (takes a few minutes)
```

If `make selftest` shows BAD for a scenario, fix the scenario first and note it in `docs/tracker.md`. That is a real bug in the repo, found by the test.

## Then

1. Read `GOAL.md` (the why), `docs/employers.md` (real employers) and `docs/30-day-plan.md` (the day by day plan for the holiday month).
2. Do the first troubleshooting scenario: `cka/troubleshooting/README.md`.
3. Open `docs/tracker.md` and fill it in as you go.

## Things I could not check (verify before you rely on them)

- CKA and CKS exam weights, version and pass mark. Check the current CNCF pages.
- Whether `kind` on your version enforces NetworkPolicy (scenario 06).
- Image and model names in `ai-infra/` and module versions in `terraform/`.
- Homebrew formula names in `scripts/bootstrap-mac.sh`.
- The exam dates. Your exam order confirmation is in `~/Documents/Finance/Personal/`.

## Rules

- Personal repo, personal identity. No L&G material, accounts or internal docs.
- AWS only in a personal sandbox account, with the budget alarm first (`terraform/eks-lab`).

## What was added later

- `docs/loop-2-index.md`: eighteen more items (B73 to B90) with what ran offline and what still needs your Mac.
- `make offline`: runs every test that needs no cluster (about 90 seconds) and says how many were skipped.
- `scripts/unchecked-claims.sh`: lists the files with the most claims marked "not checked" or "from memory", so you know what to verify first.
