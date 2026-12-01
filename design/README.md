# System design practice

Status: not run. Plan day 27 (3 designs, 40 minutes each, spoken and recorded). Roadmap M17 now, M27 (20 designs) in Phase 2. System design appears in 6 of the 20 counted ads and in every lab and trading-firm onsite described in `docs/research/hiring-bar.md`.

| Design | Topic |
| --- | --- |
| `01-model-serving-platform.md` | Internal LLM serving for 50 teams |
| `02-multi-tenant-cluster.md` | Shared Kubernetes for 20 teams |
| `03-observability-pipeline.md` | Metrics, logs and traces at fleet scale |

The 40-minute shape, every time:
1. Requirements and what is out of scope (5 minutes).
2. Numbers, said out loud with assumptions (7 minutes).
3. Diagram and components, each with a reason (13 minutes).
4. Failure modes (8 minutes).
5. Trade-offs (5 minutes).
6. What you would build first (2 minutes).

Practice method: read the worked design, then close it and give it out loud against a timer, recording yourself. Score the recording on whether you stated assumptions, did the maths, named failure modes and made a choice. A week later, do a new variant cold (for example: the serving platform for 500 teams, or with a hard 300 ms latency target).
