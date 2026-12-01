# Mock onsite kit (roadmap M33)

Status: template. Loop shapes come from `docs/interview-loops.md` and `docs/research/hiring-bar.md`, which are mostly secondary sources. Ask a friend or a peer to play the interviewer, or record yourself. Book the real loop only after two mocks score 3 or more on every round.

## Loops to rehearse

| Track | Rounds (minutes) | Repo material |
| --- | --- | --- |
| E: enterprise and finance | Recruiter (20), technical deep dive on Kubernetes and Terraform (60), live troubleshooting (45), behavioural (45) | `cka/troubleshooting`, `terraform/`, `portfolio/01`, `docs/staff-stories.md` |
| N: neoclouds and AI | Coding (45), system design (60), GPU or serving deep dive (60), values (30) | `coding/gate`, `design/01`, `design/04`, `gpu/`, `ai-infra/` |
| T: trading | Coding speed (45), Linux and networking to bedrock (60), design (60), final conversation (30) | `coding/gate`, `linux/deep`, `design/14`, `docs/interview-questions.md` |
| L: labs | Coding assessment (90), coding (45) x2, system design (60), project deep dive (45), values (45) | `coding/gate`, `design/` (all 20), `portfolio/`, `docs/staff-stories.md` |

## Round scripts

| Round | Interviewer does | You must do |
| --- | --- | --- |
| Coding | Picks an unseen pair from `coding/gate` (or a new medium), stays quiet | Restate, examples, plan out loud, code, test, give the cost |
| Troubleshooting | Runs a `setup.sh` you have not seen this week | Symptoms, hypothesis, evidence, fix, verify, say what alert would have caught it |
| Linux to bedrock | Asks "what happens when..." and keeps asking "why" | Go down layers: process, syscalls, kernel, network, hardware |
| System design | Picks a design from `design/` you did not rehearse this week | Requirements, numbers out loud, design, failure modes, trade-offs, first step |
| Project deep dive | Asks about one portfolio project for 45 minutes | Decisions, numbers, what broke, what you would change |
| Values or behavioural | Asks for stories on conflict, failure, scope | One story per question, 2 minutes each, numbers in each |

## Scoring (per round, 1 to 4)

| Score | Meaning |
| --- | --- |
| 1 | Did not finish or needed heavy hints |
| 2 | Finished with hints; gaps in reasoning or testing |
| 3 | Finished alone, clear reasoning, tested; minor gaps |
| 4 | Finished early, discussed trade-offs and extensions unprompted |

## Log

| Date | Track | Round | Score | What cost points | Drill before next mock |
| --- | --- | --- | --- | --- | --- |

M33 target: 15 applications to Track L and top Track T, sent only after the mocks pass, with referrals where you have them.
