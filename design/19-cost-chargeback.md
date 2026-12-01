# Design 19: a cost and chargeback platform for cloud and GPUs

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- Show every team its weekly spend across 200 cloud accounts, shared Kubernetes clusters and GPU pools.
- Shared costs (clusters, network, platform tools) split fairly; idle GPUs visible; budgets alert before overspend.
- Out of scope: invoice payment and procurement.

## Numbers

| Item | Working |
| --- | --- |
| Monthly cloud bill (assumed) | £2 million, 30% of it GPUs |
| Billing rows | Cost and Usage Report, about 50 million line items a month |
| Kubernetes share | 20 clusters, 50,000 pods, usage sampled every minute |
| Untagged spend target | under 2% |

## Design

- Account level: Cost and Usage Report (CUR) to S3, queried with Athena; accounts map to teams through the account inventory.
- Tags: mandatory `CostCentre` tag enforced by tag policies and SCPs; a daily untagged-spend report.
- Inside shared clusters: split node cost by each namespace's requests (or max of requests and usage) from Prometheus and kube-state-metrics; OpenCost does this (not checked).
- GPUs: GPU-hours held per namespace from the scheduler and `gpu/cost` rules; idle GPU-hours shown as waste per team.
- Shared overhead (control planes, NAT, monitoring) spread by each team's share of direct cost, stated openly.
- Budgets: monthly budget per team with alerts at 50%, 80% and 100%, plus forecast alerts.
- Output: a weekly report per team and a dashboard; showback first, chargeback after teams trust the numbers.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Missing tags | Spend owned by nobody | Enforce at creation, report weekly, default owner per account |
| Requests far above usage | Teams pay for waste they cannot see | Show request versus usage, right-sizing hints |
| Prices change (savings plans, spot) | Numbers disagree with the bill | Reconcile monthly to CUR, use amortised cost |
| Unfair overhead split | Arguments, low trust | Publish the method, keep it simple |

## Trade-offs

Requests-based split (predictable, encourages right-sizing) versus usage-based (fairer, noisy); showback (low friction) versus chargeback (real behaviour change); build on CUR and Athena versus a vendor tool.

## Spoken-review checklist

- [ ] Three layers: account, cluster, GPU
- [ ] How shared cost is split, said plainly
- [ ] Idle GPU waste shown in money
- [ ] Reconciliation with the real bill

## Cloud Foundation tie-back

Tag policies, budgets and a cost reporting account in the landing zone, extended inside shared clusters and GPU pools.

## Free on the M1

The cluster and GPU layers with `gpu/fake/exporter.py` and the `gpu/cost` rules; the account layer needs a real bill.

## Sources

- AWS Cost and Usage Report docs, AWS Organizations tag policies, OpenCost docs: not opened this cycle, not checked.
