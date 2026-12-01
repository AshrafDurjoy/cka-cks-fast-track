# Interview loops (roadmap M24)

Status: template, not run. Loop shapes come from `docs/research/hiring-bar.md`; most of that is secondary (coaching and aggregator sites) and marked there as checked, snippet only or inference. Treat every loop below as plausible, not verified, and confirm the real stages with the recruiter on the first call. Employers come from `docs/employers.md`. No pay figures here except those printed in an ad.

## Loop shape by track

| Track | Typical stages (per hiring-bar.md) | Weight to prepare | Evidence |
| --- | --- | --- | --- |
| E: enterprise and finance (Lloyds, LSEG, Wise, Barclays) | Recruiter, hiring manager, technical (Kubernetes, Terraform, cloud), sometimes a take-home or live scripting, behavioural | Platform depth, landing zones, security, stories | No checked loop source; inference from ads |
| N: neoclouds and AI (Together AI, Isomorphic, Wayve, Nscale, Microsoft AI) | Recruiter, coding screen, system design, Kubernetes or GPU deep dive, values | Coding, GPU scheduling, inference serving | No checked loop source; Together AI ad names system design |
| T: trading (G-Research, Man, DRW, XTX, Jump, Jane Street) | Online assessment or phone coding, Linux and systems round, design, final day | Linux internals, networking, coding speed | Jane Street SWE page checked; others snippet only |
| L: labs (Anthropic, OpenAI) | Recruiter, 60-90 minute coding assessment, onsite 4-7 rounds (coding, system design, project deep dive, values) | Coding (standard library only), distributed systems, fleet-scale Kubernetes | Snippet only (pages returned 403 or 429) |
| Big tech SRE (Google SRE, Meta PE) as a coding benchmark | Phone screen (scripting plus Linux), onsite: coding, Linux or networking to bedrock, troubleshooting, NALSD, behavioural | Same as L, with Linux depth | Prepfully and IGotAnOffer guides checked (secondary) |

## Prep checklist per stage

| Stage | Before | Repo material |
| --- | --- | --- |
| Recruiter call | Ask: stages, languages allowed, take-home or live, on-call, team, level, pay band | This file, `docs/applications.md` |
| Coding screen | 2 timed mediums the day before; say the plan before typing; test with your own cases | `coding/`, `coding/timing-log.md` |
| Linux and systems | Request trace, signals, OOM, TCP states, DNS, cgroups | `linux/`, `linux/deep/` (B28) |
| Kubernetes or platform deep dive | Pick 2 scenarios you can break and fix live | `cka/troubleshooting/`, `gpu/`, `docs/interview-questions.md` |
| System design | Requirements, numbers, design, failure modes, cost, in 45 minutes | `design/` |
| Project deep dive | One project with numbers, decisions you made, what you would redo | `docs/cv-outline.md`, STAR stories |
| Values or behavioural | 8 STAR stories mapped to the employer's stated values | `docs/cv-outline.md` |
| Hiring manager | Their team's biggest problem this year; how success looks at 6 months | Notes below |

## Debrief template (fill within 1 hour of each round)

| Field | Notes |
| --- | --- |
| Employer, role, round, date | |
| Interviewer focus | |
| Questions asked (exact words where possible) | |
| What went well | |
| Where I stalled and why | |
| What to drill before the next round | |
| Questions to add to `docs/interview-questions.md` | |

## Offer comparison

Fill from written offers only. Use ad figures only as the reference column.

| Employer | Level | Base | Bonus | Equity (vesting) | Pension | On-call | Daily work is Kubernetes, AI or GPU? | Next step towards Track L or T | Ad band (if printed) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Phase 1 gate (`docs/roadmap.md`): an offer 20% above current pay, with Kubernetes, AI or GPU work daily.

## Free on the M1

All of it. This is planning and speaking practice; mock rounds use the repo's labs on kind.

## Sources

- `docs/research/hiring-bar.md` (read this cycle; its own per-claim statuses apply).
- `docs/employers.md` (read this cycle).
- Employer careers pages: not opened this cycle, not checked.
