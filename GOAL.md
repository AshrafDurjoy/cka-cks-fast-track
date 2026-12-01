# GOAL: Build the whole personal course

## One line

Build a complete, tested, top-down course that takes me from CKA and CKS to a Senior Platform / MLOps job in the UK, with a long-term path to frontier-lab infrastructure roles.

## Why

- Pass the CKA, then the CKS.
- Learn what high-paying UK employers actually hire for, not what is fashionable.
- Build real LLM serving on Kubernetes, and learn it well enough to defend it in interviews.

Evidence base: `docs/uk-market.md` and `docs/frontier-labs-london.md`. Both come from search snippets. Replace them with counts from real job ads (see Step 0).

## Method (applies to every lesson)

1. Show a working fix first. Run it on a real cluster.
2. Explain every field and command: what it does, why it is needed, how to check it.
3. Break it on purpose. Redo it, timed.
4. Write the lesson file: scenario, solution, explanation, timed result.

## Steps

| Step | Deliverable | Done when |
| --- | --- | --- |
| 0 | Count skills in 10 real UK ads (banks, insurers, fintech, one frontier lab) | Table in `docs/uk-market.md` uses my counts |
| 1 | Lab: Colima + kind, 3 nodes, one script to rebuild it | `make lab-up` works from scratch |
| 2 | CKA course, in weight order: troubleshooting, cluster admin, networking, workloads, storage | Each domain has 10+ scenarios, each run and timed |
| 3 | Terraform on AWS: EKS, VPC, state, modules | A cluster built and destroyed by code |
| 4 | GitOps: ArgoCD or Flux, app deployed from Git | One app synced, one rollback done |
| 5 | Observability: Prometheus, Grafana, alerts | One alert fires and is fixed |
| 6 | Python automation for platform tasks | 3 small tools with tests |
| 7 | CKS course: all six domains | 8+ scenarios per domain, run and timed |
| 8 | LLM on Kubernetes: stages 1-5 in `docs/ai-infra-track.md` | Model served, scaled, locked down, measured |
| 9 | Go and a Kubernetes controller | A working operator with tests |
| 10 | Mock exams | 3 CKA and 3 CKS mocks, each under 2 hours, over the pass mark |

Do not start step 8 stages 4-5 before a cloud budget alarm exists.

## Quality rules

- Every command in the repo was run. If not run, mark it "not run".
- No figure from a paper, blog or search snippet is stated as fact unless I opened the source. Mark the rest "snippet only".
- Every timed result is a real stopwatch time. No made-up times.
- Tests before code for any script or Go program (TDD).
- Exam facts (weights, pass mark, allowed docs, version) are checked against the current CNCF pages before I book.
- No secrets in the repo. Private repo. Personal git identity only.

## Exit criteria

1. CKA passed. Date: ____
2. CKS passed. Date: ____
3. LLM serving project runs from one command, with a README and numbers I measured.
4. Operator project with tests.
5. 10 applications sent to Senior Platform / SRE / MLOps roles, with the ad skill counts matched to my CV.

## Not in scope

- Real money in any trading or spend decision.
- Courses I will not finish. If a step is not needed for a job ad I counted, cut it.

## Progress

Tracked in `docs/tracker.md`. Review every Sunday: what was run, what was not, what moves next.
