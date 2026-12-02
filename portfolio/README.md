# Portfolio

Status: not run. The four projects named in `GOAL.md`, packaged for a recruiter or interviewer to read in five minutes. Each one reuses lessons already in this repo; these READMEs are the front door, not new code.

Each project has: what it proves, a text diagram, one command up and one down (`make p1-up`, `make p1-down`, and so on), a numbers table you fill from real runs, and a failure write-up.

| Project | Proves (ads of 20, `GOAL.md`) | Free on the M1? |
| --- | --- | --- |
| [01-ai-ready-eks](01-ai-ready-eks/README.md) | Kubernetes, observability, Terraform, CI/CD, on-call, security, model serving | kind version free; EKS version paid |
| [02-guardrails-module](02-guardrails-module/README.md) | Terraform, security, governance, cost | Tests free; sandbox proof needs an AWS sandbox account |
| [03-incident-playbook](03-incident-playbook/README.md) | Kubernetes, on-call, networking | Free |
| [04-tools](04-tools/README.md) | Python, Go | Free |

## Publishing

1. Fill every numbers table from a real run. Empty tables are worse than no project: delete the row instead of guessing.
2. Record a 3 to 5 minute screen capture of `make pN-up`, the demo, and `make pN-down`.
3. Pin the four project folders on the GitHub profile (or split each into its own public repo once it has numbers).
4. Link each project from the CV with one line of measured outcome (`docs/cv-outline.md`).
