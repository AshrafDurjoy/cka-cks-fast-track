# Acceptance and test map: B63 GPU buying mix

Status: every level except acceptance runs on the build laptop (no cluster needed).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Break-even, cost, best commit, quantile rule, spot, regret (8); memo and usage join (4) | `python3 gpu/cost/tests/test_commit.py`, `test_memo.py` | Build laptop | Pass |
| Integration | CLI and memo; B60 export to used series to commit.py | `gpu/cost/tests/integration.sh` | Build laptop | Pass |
| Functional | Sizing to used GPUs commits no more than sizing to allocated | `gpu/cost/tests/functional.sh` | Build laptop | Pass |
| End to end | B60 idle integration, B63 checks, memo written | `gpu/cost/tests/e2e.sh` | Build laptop | Pass |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | A year of hours over 50 commit levels under 1 s | `test_commit.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | committed 1.5 and on-demand 4.0 per GPU hour | you state the break-even | 37.5%, and what it means | `python3 gpu/cost/commit.py gpu/cost/fake-demand.json --committed 1.5 --on-demand 4.0 --spot 1.2` |
| 2 | four weeks of demand with weekly bursts | you size the commitment | near the 62nd percentile of demand, with the rest on spot or on-demand | same command |
| 3 | prices fall 40% after signing | you show regret | the memo's table gives the extra cost and the ideal commit | `--memo out.md` |
| 4 | a finance lead asks "should we buy 2,000 GPUs for three years?" | you answer in 5 minutes | used vs allocated, break-even, a mix per workload, regret, cost per million tokens | `design/22-gpu-buying.md`, spoken |
