# Acceptance and test map: B82 DNS fan-out

Status: unit, integration and performance run on the build laptop. Functional and end to end need the M1 (kind cluster `cka`, the `dnsutils` pod from lab 11). The model was not compared with a real resolver or a packet capture.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Parsing, expansion order, cost, fleet totals, report (22) | `python3 cka/networking/13-dns-fanout/tests/test_dns_fanout.py` | Build laptop | Pass |
| Integration | Fixture rows match the hand-worked numbers, bad input refused | `cka/networking/13-dns-fanout/tests/integration.sh` | Build laptop | Pass |
| Functional | Read a real pod's resolv.conf, check ndots 5 and three search domains, print the table | `cka/networking/13-dns-fanout/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Cluster and pod check, integration, functional | `cka/networking/13-dns-fanout/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 50,000 lookups costed in under 1 s (fake data) | `test_dns_fanout.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a pod with `ndots:5` and three search domains | you cost `api.stripe.com` | 4 tries, 8 queries, 6 wasted | `python3 cka/networking/13-dns-fanout/dns_fanout.py --resolv cka/networking/13-dns-fanout/fake/resolv-cluster.conf --exists cka/networking/13-dns-fanout/fake/exists.txt api.stripe.com` |
| 2 | the same pod | you try `ndots: 2` on `example.org` | no saving: it has one dot | same, row `example.org` |
| 3 | an interviewer asks "DNS lookups take five seconds now and then, why?" | you answer in 3 minutes | search-domain fan-out under ndots 5 multiplies queries; a dropped UDP packet (conntrack race) waits for a timeout; fix with fewer queries (trailing dot, ndots 2 for external-heavy pods) and a node-local cache, not a longer client timeout | spoken |
| 4 | an interviewer asks "what does `ndots:5` mean?" | you answer in 1 minute | a name with fewer than 5 dots is tried with each search domain before as an absolute name | spoken |
| 5 | an interviewer asks "why not set ndots to 1 everywhere?" | you answer in 2 minutes | names like `db.shop.svc` stop resolving by search expansion on the first tries and cost extra queries or fail; test each workload | spoken |

Not checked: the resolver order and the musl difference (snippets), the five-second stall explanation (snippets: kubernetes.io NodeLocal DNSCache page and several guides, pages not opened), and the claim that ndots 2 is safe for your workloads (test it).
