# Acceptance and test map: B77 SLO burn-rate alerts

Status: unit, integration and performance run on the build laptop. `promtool` is not installed here, so the generated rules were parsed as YAML but not checked by Prometheus. Functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Budget maths, tiers, simulator, naive alerts (22); rule generator, converter, scenario report (17) | `python3 observability/slo-sim/tests/test_slo_math.py`, `test_gen_rules.py` | Build laptop | Pass |
| Integration | Generate from the command line, convert, compare with the hand-written demo-web rule, three scenarios | `observability/slo-sim/tests/integration.sh` | Build laptop | Pass (promtool step skipped) |
| Functional | Apply the generated rule, read Prometheus through the API proxy, find four alerts | `observability/slo-sim/tests/functional.sh` | M1 (kind with kube-prometheus-stack) | Not run |
| End to end | Integration, then functional | `observability/slo-sim/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | A 30 day minute series simulated in under 1 s (fake data) | `test_slo_math.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a 99.9% SLO over 30 days | you are asked the budget | 0.1%, which is 43.2 minutes of full outage; burn rate 1 spends it exactly over the period | `test_minutes_of_full_outage_in_budget` |
| 2 | burn rate 14.4 for 1 hour | you are asked how much budget goes | 2% of the 30 day budget | `test_budget_spent_by_a_burn_for_a_window` |
| 3 | a 90 minute total outage | you run `sim.py outage` | the fast page fires on the first bad minute; a plain 30 day threshold alert fires 43 minutes in | `python3 observability/slo-sim/sim.py outage` |
| 4 | a slow leak at 8x | you run `sim.py leak` | the fast tier never fires, the 6 hour tier does after about 4.5 hours; say why that is acceptable | `python3 observability/slo-sim/sim.py leak` |
| 5 | an interviewer asks "why two windows?" | you answer in 2 minutes | the long window says the spend is real, the short window says it is still happening and lets the alert clear within minutes | spoken |
| 6 | an interviewer asks "why not alert on error rate above the SLO?" | you answer in 2 minutes | too many pages for events that cost almost nothing over a short window, and hours late over a long one | spoken |

Not checked: the four tiers and their windows (from memory, only 14.4 over 1 hour was seen in a snippet), the `for:` durations (my choice), the Prometheus service name in the functional script, and the simulator's assumptions (constant traffic, clean history, no `for:` delay). The SRE Workbook page was opened for its first 8,000 characters: it confirms the framework and the 36 hour window for 5% of a 30 day budget, and it did not reach the tier table.
