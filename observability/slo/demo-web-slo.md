# SLO: demo-web

Status: not run. Numbers are the lab's choice, not measured.

## The objective

| | Value |
| --- | --- |
| Service | demo-web behind ingress-nginx |
| SLI (availability) | Share of HTTP requests that do not return 5xx, measured at the ingress |
| SLI (latency) | Share of requests served in under 300 ms |
| SLO | 99.5% availability and 95% under 300 ms, over a rolling 28 days |
| Error budget | 0.5% of requests |

## Error budget maths

- 28 days is 40,320 minutes. 0.5% of that is about **201.6 minutes** of full outage, or 403 minutes at 50% errors.
- Burn rate = observed error ratio / 0.005. A burn rate of 1 spends exactly the budget in 28 days.
- **Fast burn** (page): burn rate above 14.4 on the 1-hour and the 5-minute windows. At 14.4x, a 28-day budget lasts about 47 hours; one hour spends about 2% of it.
- **Slow burn** (ticket): burn rate above 6 on the 6-hour and 30-minute windows. 6 hours at 6x spend about 5% of it.
- Two windows per alert: the long one proves it is real, the short one proves it is still happening, so the page stops soon after the fix.

The 14.4 and 6 thresholds and the window pairs are from the Google SRE Workbook chapter on alerting on SLOs, from memory (not checked). Rules: `observability/rules/slo-demo-web.yaml`.

## Policy when the budget runs out

1. Freeze feature releases for demo-web; only fixes and rollbacks ship.
2. The next sprint's top item is the cause of the burn.
3. Review the SLO itself if it is breached three months running: either the target is wrong or the service needs investment.

## Interview framing

- SLO is the promise inside the team; SLA is the contract with penalties and is looser.
- Error budget turns reliability into a shared, numeric decision between product and platform.
- Alert on budget burn (symptoms users feel), not on CPU or pod restarts (causes).
