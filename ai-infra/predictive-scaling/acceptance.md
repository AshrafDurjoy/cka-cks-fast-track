# Acceptance and test map: B66 scale before the spike

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Lead time, seasonal forecast, plans and scores (7); exporter and demo YAML (7) | `python3 ai-infra/predictive-scaling/tests/test_forecast.py`, `test_export.py` | Build laptop | Pass |
| Integration | Forecast CLI, exporter on a plan, suites, YAML | `ai-infra/predictive-scaling/tests/integration.sh` | Build laptop | Pass |
| Functional | Server scales to 6 with the warm pool holding room; placeholders preempted when needed | `ai-infra/predictive-scaling/verify.sh` | M1 (kind) | Not run |
| End to end | KEDA install, demo, HPA created, verify | `KEDA_CHART_VERSION=<pinned> ai-infra/predictive-scaling/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | A year of hourly planning under 1 s | `test_forecast.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a weekday 09:00 spike and a 1-hour lead time | you compare plans | reactive is short 10 hours over 2 weeks, predictive 0, for about 6% more replica-hours | `python3 ai-infra/predictive-scaling/forecast.py` |
| 2 | a cold start of 90 s provision, 45 s bootstrap, 30 s image pull, 140 s weights, 30 s warm-up | you add it up | 335 s, and you say which stages a warm node and a cached image remove | `lead_time.py` via `test_forecast.py` |
| 3 | tomorrow's plan | you export it | KEDA cron windows that start one lead time early, plus a CPU trigger for surprises | `export.py` |
| 4 | an interviewer asks "our GPU service falls over every Monday at 9" | you answer in 4 minutes | lead time, forecast plus reactive safety net, warm pool and cached images, cost of the extra replica-hours | spoken |
