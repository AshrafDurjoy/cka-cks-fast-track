# SLO burn-rate alerts (B77)

Status: unit and integration tested on made-up series; the generated rules are not run through promtool or Prometheus here. Free on the M1. Facts marked "not checked" were not confirmed against an official source.

An error budget is 1 minus the SLO. Burn rate is the error ratio divided by the budget, so burn rate 1 spends the whole budget exactly over the period. Alert on how fast the budget is going, with a long window to show the spend is real and a short window to show it is still happening.

## Files

| File | What it does |
| --- | --- |
| `slo_math.py` | Budget, burn rate, budget spent per window, and a minute-by-minute simulator of the four tiers. Also a plain threshold alert for comparison. |
| `sim.py` | Runs `outage`, `leak` or `blip` and prints what each alert would have done. |
| `gen_rules.py` | Writes a PrometheusRule (recording rules plus four alerts) from an SLO and two query expressions with `{w}` for the window. |
| `to_promtool.py` | Turns that PrometheusRule into a plain rule file for `promtool check rules`. |
| `tests/`, `acceptance.md` | The six test levels. |

## Try it (not run)

```bash
python3 observability/slo-sim/sim.py outage
python3 observability/slo-sim/sim.py leak --slo 0.999 --period-days 30
python3 observability/slo-sim/gen_rules.py --name web --slo 0.999 --period-days 30 \
  --errors 'sum(rate(http_requests_total{code=~"5.."}[{w}]))' --total 'sum(rate(http_requests_total[{w}]))' > rule.yaml
python3 observability/slo-sim/to_promtool.py < rule.yaml > plain.yaml && promtool check rules plain.yaml
```

## What the scenarios show (99.9%, 30 days, from `sim.py`)

| Scenario | Fast page (14.4x) | 6 hour page (6x) | Plain 30 day threshold |
| --- | --- | --- | --- |
| 90 minute outage | first bad minute, 2.3% of budget spent | 2 minutes in | 43 minutes in |
| 12 hour leak at 8x | never fires | 270 minutes in | never fires |
| 2 minute outage | first bad minute, clears 5 minutes later | never fires | never fires |

## Limits

- The four tiers and windows are from memory of the Google SRE Workbook, not checked. The workbook page was opened for its first 8,000 characters only.
- The simulator assumes constant traffic, a clean history before the series, and ignores `for:`. Low-traffic services need other treatment.
- The existing `observability/rules/slo-demo-web.yaml` has two tiers written by hand. The generator makes four. A test checks the two page thresholds agree.
