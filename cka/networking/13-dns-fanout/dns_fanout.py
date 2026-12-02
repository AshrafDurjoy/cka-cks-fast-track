#!/usr/bin/env python3
"""Count the DNS queries a lookup costs under ndots and search domains. Status: unit tested on made-up resolver settings; never
compared with a real resolver or a packet capture.

Why: a pod's /etc/resolv.conf in Kubernetes usually has three search domains and ndots:5, so a lookup of an external name such as
api.stripe.com is tried against every search domain before the real name. Search snippets (dev.to, adamtheautomator, kubernetes.io
NodeLocal DNSCache page) describe the cost and three fixes: fewer queries per lookup (a trailing dot, a per-pod dnsConfig ndots, or
both), a node-local DNS cache, and not raising client timeouts.

Model (glibc style, from snippets, not checked against resolver docs):
- a name ending in a dot is tried as is;
- a name with at least ndots dots is tried as an absolute name first, then with each search domain;
- a name with fewer dots is tried with each search domain first, then as an absolute name;
- every try sends one query per address family (A and AAAA by default); the first try that returns an address ends the lookup.
Not modelled: musl (Alpine) querying in parallel, retries and timeouts, TCP fallback, and caching in CoreDNS or NodeLocal DNSCache.

Use:  python3 dns_fanout.py --resolv resolv.conf [--exists exists.txt] name ...      (not run)
"""

import argparse
import sys


def parse_resolv(text):
    search, ndots, ns = [], 1, []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if parts[0] == "search":
            search = parts[1:]          # the last search line wins
        elif parts[0] == "nameserver" and len(parts) > 1:
            ns.append(parts[1])
        elif parts[0] == "options":
            for o in parts[1:]:
                if o.startswith("ndots:"):
                    try:
                        ndots = int(o[6:])
                    except ValueError:
                        raise ValueError(f"bad ndots option: {o!r}")
    return {"search": search, "ndots": ndots, "nameservers": ns}


def expand(name, resolv, ndots=None):
    if name.endswith("."):
        return [name]
    nd = resolv["ndots"] if ndots is None else ndots
    absolute = name + "."
    searched = [f"{name}.{s.rstrip('.')}." for s in resolv["search"]]
    return [absolute] + searched if name.count(".") >= nd else searched + [absolute]


def cost(name, resolv, exists, ndots=None, families=2):
    tries = queries = wasted = 0
    answered = None
    for cand in expand(name, resolv, ndots):
        tries += 1
        queries += families
        if cand in exists:
            answered = cand
            break
        wasted += families
    return {"name": name, "tries": tries, "queries": queries, "wasted_queries": wasted, "answered_by": answered}


def fleet(rates, resolv, exists, families=2):
    """rates: {name: lookups per second}."""
    total = wasted = saved = 0
    per = []
    for name, rate in rates.items():
        if rate < 0:
            raise ValueError(f"negative rate for {name}")
        c5 = cost(name, resolv, exists, families=families)
        c2 = cost(name, resolv, exists, ndots=2, families=families)
        total += rate * c5["queries"]
        wasted += rate * c5["wasted_queries"]
        saved += rate * max(0, c5["wasted_queries"] - c2["wasted_queries"])
        per.append((name, rate * c5["wasted_queries"]))
    per.sort(key=lambda x: -x[1])
    return {"queries_per_second": total, "wasted_per_second": wasted, "saved_by_ndots2": saved, "worst": per}


def report(names, resolv, exists):
    out = [f"Resolver: ndots {resolv['ndots']}, search {', '.join(resolv['search']) or '(none)'}.", "",
           f"{'name':28} {'queries now':>12} {'wasted':>7} {'ndots 2':>8} {'trailing dot':>13}"]
    for n in names:
        now = cost(n, resolv, exists)
        two = cost(n, resolv, exists, ndots=2)
        dot = cost(n if n.endswith(".") else n + ".", resolv, exists)
        dot_text = str(dot["queries"]) if dot["answered_by"] else "no answer"  # a dotted short name such as db.shop.svc. is not a real name
        out.append(f"{n:28} {now['queries']:>12} {now['wasted_queries']:>7} {two['queries']:>8} {dot_text:>13}")
    out += ["",
            "Fixes, cheapest first:",
            "1. Use a trailing dot for external names in config (api.stripe.com.). It skips every search domain.",
            "2. Set dnsConfig ndots to 2 on pods that mostly call external names. It helps names with 2 or more dots, not one-dot names such as example.org, "
            "and it adds a wasted try to short cluster names like db.shop.svc.",
            "3. Run NodeLocal DNSCache so repeated lookups are answered on the node, and the conntrack race on UDP DNS is avoided (kubernetes.io snippet).",
            "Do not fix this by raising the client timeout."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--resolv", required=True)
    ap.add_argument("--exists", help="file with one fully qualified name per line that resolves (default: every name resolves as itself)")
    ap.add_argument("names", nargs="+")
    a = ap.parse_args()
    try:
        r = parse_resolv(open(a.resolv).read())
        if a.exists:
            ex = {l.strip() if l.strip().endswith(".") else l.strip() + "." for l in open(a.exists) if l.strip()}
        else:
            # assumption, printed in the report: a name with no dot is a Service in the first search domain, any other name resolves as itself
            ex = {(f"{n}.{r['search'][0].rstrip('.')}." if "." not in n and r["search"] else (n if n.endswith(".") else n + ".")) for n in a.names}
    except (OSError, ValueError) as e:
        sys.exit(f"dns_fanout: {e}")
    sys.stdout.write(report(a.names, r, ex))
