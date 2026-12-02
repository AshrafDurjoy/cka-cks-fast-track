# Acceptance and test map: B71 platform metrics

Status: every level except acceptance runs on the build laptop (git and Python only).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Four keys, band, adoption (9); git reader, report, dashboard (4) | `python3 platform/metrics/tests/test_dora.py`, `test_git_and_report.py` | Build laptop | Pass |
| Integration | Temp git repo with deploy tags to from_git to weekly report with fixtures; dashboard JSON | `platform/metrics/tests/checks.sh` | Build laptop | Pass |
| Functional | A component rendered from the B52 golden path counts as adopted, a hand-made one does not (50%) | same script | Build laptop | Pass |
| End to end | The chain on this repository's own history (no deploy tags: zero deploys reported, no crash) | same script | Build laptop | Pass |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 100,000 events under 1 s | `test_dora.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a repo tagged `deploy-<service>-<n>` | you run the report | deploys per week, lead time, failure rate and restore time appear | `from_git.py` then `weekly.py` |
| 2 | one deploy caused an incident of 1 hour | the report runs | change failure rate and restore time reflect it | `tests/checks.sh` |
| 3 | a director asks "is the platform working?" | you answer | adoption now (leading), DORA trend over 6 to 12 months (lagging), and what you will not claim from portal visits | spoken |
| 4 | the dashboard | you load it into Grafana from git | five stat panels, no clicking | `weekly.py --dashboard` |
