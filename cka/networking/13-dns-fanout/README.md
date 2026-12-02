# 13. DNS fan-out: what ndots and search domains cost

Status: unit and integration tested on made-up resolver settings; never compared with a real resolver or a packet capture. Facts marked "not checked" come from search snippets, not an official source.

A pod's `/etc/resolv.conf` usually has three search domains and `ndots:5`. A name with fewer than five dots is tried against each search domain first. So `payments` resolves on the first try, but `api.stripe.com` costs four tries (eight queries with A and AAAA) before the real answer, and six of those queries are wasted. Under load this adds latency and CoreDNS traffic, and a dropped UDP packet turns into the familiar five-second stall.

## Files

| File | What it does |
| --- | --- |
| `dns_fanout.py` | Parses a resolv.conf, lists the names tried in order, and counts queries and wasted queries for a name. Compares ndots 5, ndots 2 and a trailing dot. `fleet()` totals a request rate per name. |
| `fake/` | A cluster-style resolv.conf and a list of names that resolve. |
| `tests/`, `acceptance.md` | The six test levels. |

## Use (not run)

```bash
kubectl -n cka-net-11 exec dnsutils -- cat /etc/resolv.conf > resolv.conf
python3 cka/networking/13-dns-fanout/dns_fanout.py --resolv resolv.conf api.stripe.com example.org payments
```

Without `--exists`, a name with no dot is assumed to be a Service in the first search domain and every other name is assumed to resolve as itself.

## Worked numbers (from the fixture, 3 search domains, A and AAAA)

| Name | Queries now (ndots 5) | Wasted | ndots 2 | Trailing dot |
| --- | --- | --- | --- | --- |
| `api.stripe.com` | 8 | 6 | 2 | 2 |
| `example.org` | 8 | 6 | 8 | 2 |
| `payments` | 2 | 0 | 2 | does not apply |
| `db.shop.svc` | 6 | 4 | 8 | does not apply |

## What to take from it

- A trailing dot fixes external names fully. It is wrong for short cluster names, which need the search domains.
- `ndots: 2` helps names with two or more dots (`api.stripe.com`). It does not help one-dot names like `example.org`, and it adds a wasted try to cluster names such as `db.shop.svc`.
- A node-local DNS cache answers repeats on the node and avoids the UDP conntrack race (kubernetes.io snippet, page not opened).
- Do not answer a five-second DNS stall by raising the client timeout.

## Limits

- Alpine images use musl, which sends queries differently (in parallel, from snippets). This model is glibc style.
- No retries, TCP fallback or caching are modelled, so the numbers are queries sent, not latency.
- Lab 11 (`11-coredns-stub-domain`) shows the CoreDNS side. `design/18-service-discovery-dns.md` has the design view.
