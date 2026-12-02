# Acceptance and test map: B88 rightsizing

Status: unit, integration and performance run on the build laptop. There is no cluster-level test: the tool needs real usage percentiles from a metrics store, which this machine does not have. Nothing here was run on real metrics.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | QoS class, recommendations, risks, fleet totals, input checks, report (26) | `python3 finops/rightsizing/tests/test_rightsize.py` | Build laptop | Pass |
| Integration | Four-workload fixture through the command line, node and price options, refusals | `finops/rightsizing/tests/integration.sh` | Build laptop | Pass |
| Functional | Not available offline: needs usage exported from Prometheus on the M1 (kube-prometheus-stack, a week of data) | manual, see the README queries | M1 | Not run |
| End to end | Same | | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 20,000 containers recommended and totalled in under 1 s (fake data) | `test_rightsize.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a CPU request 8 times the p95 use | you run the tool | it says over-provisioned and recommends about p95 plus 10% | `python3 finops/rightsizing/rightsize.py finops/rightsizing/fake/usage.json` |
| 2 | a worker OOM killed at its memory limit | you run the tool | it says the maximum understates the need and asks for more memory than the limit it hit | same, `shop/worker` |
| 3 | a batch job with a 3 day window and 2 core bursts | you run the tool | low confidence and a spiky CPU finding, and the request is not trusted | same, `data/batch` |
| 4 | an interviewer asks "how do you set requests and limits?" | you answer in 3 minutes | measure first (percentiles over a representative window, working set for memory), requests from normal use, memory limit equal to request, be careful with CPU limits, check OOM kills and throttling, apply gradually | spoken |
| 5 | an interviewer asks "pods were OOMKilled after we cut memory requests, why?" | you answer in 2 minutes | the maximum in the window missed a peak, or earlier OOM kills had hidden the real peak; widen the window and start from the limit that was hit | spoken |

Not checked: every figure and policy quoted from snippets (cast.ai 8% and 69%, zesty.co p50 to p75, meteorops on CPU limits), the PromQL queries (from memory), and how the Vertical Pod Autoscaler chooses its percentiles.
