"""Mock exam scorer. Status: not run.

  python3 -m tools.python.mock check cka/mock/mock-a.tsv
  python3 -m tools.python.mock score cka/mock/mock-a.tsv cka/mock/results.tsv [--pass-mark N]

Task file: one task per line, tab separated: domain, points, scenario path. '#' starts a comment.
Results file: scenario path, PASS or FAIL (written by cka/mock/run.sh).
"""

import argparse
import sys

# Verified 2026-12-01 on the Linux Foundation CKA page.
CKA_WEIGHTS = {
    "troubleshooting": 30,
    "cluster-admin": 25,
    "networking": 20,
    "workloads": 15,
    "storage": 10,
}


def parse_tasks(text):
    tasks, seen = [], set()
    for n, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) != 3 or not parts[1].strip().isdigit():
            raise ValueError(f"line {n}: want 'domain<TAB>points<TAB>path', got {raw!r}")
        domain, points, path = parts[0].strip(), int(parts[1]), parts[2].strip()
        if path in seen:
            raise ValueError(f"line {n}: duplicate scenario {path}")
        seen.add(path)
        tasks.append({"domain": domain, "points": points, "path": path})
    return tasks


def domain_totals(tasks):
    out = {}
    for t in tasks:
        out[t["domain"]] = out.get(t["domain"], 0) + t["points"]
    return out


def check_weights(tasks, expected):
    have = domain_totals(tasks)
    problems = []
    for domain in sorted(set(expected) | set(have)):
        if have.get(domain, 0) != expected.get(domain, 0):
            problems.append(f"{domain}: {have.get(domain, 0)} points, want {expected.get(domain, 0)}")
    return problems


def parse_results(text):
    out = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        path, status = line.split("\t")
        out[path.strip()] = status.strip() == "PASS"
    return out


def score(tasks, results):
    got = sum(t["points"] for t in tasks if results.get(t["path"]))
    total = sum(t["points"] for t in tasks)
    by_domain = {}
    for t in tasks:
        g, tot = by_domain.get(t["domain"], (0, 0))
        by_domain[t["domain"]] = (g + (t["points"] if results.get(t["path"]) else 0), tot + t["points"])
    return {
        "got": got,
        "total": total,
        "percent": round(100.0 * got / total, 1) if total else 0.0,
        "by_domain": by_domain,
        "missed": [t["path"] for t in tasks if not results.get(t["path"])],
    }


def verdict(percent, pass_mark):
    if pass_mark is None:
        return "no pass mark set"
    return "PASS" if percent >= pass_mark else "FAIL"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mock exam scorer")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("tasks")
    s = sub.add_parser("score")
    s.add_argument("tasks")
    s.add_argument("results")
    s.add_argument("--pass-mark", type=float, default=None,
                   help="pass mark in percent; take it from the Candidate Handbook (not checked)")
    args = ap.parse_args(argv)
    with open(args.tasks) as f:
        tasks = parse_tasks(f.read())
    if args.cmd == "check":
        problems = check_weights(tasks, CKA_WEIGHTS)
        for p in problems:
            print(p)
        print("weights OK" if not problems else "weights do not match the exam")
        return 1 if problems else 0
    with open(args.results) as f:
        s = score(tasks, parse_results(f.read()))
    print(f"Score: {s['got']}/{s['total']} ({s['percent']}%)  {verdict(s['percent'], args.pass_mark)}")
    for d, (g, tot) in sorted(s["by_domain"].items()):
        print(f"  {d:16} {g}/{tot}")
    for m in s["missed"]:
        print(f"  missed: {m}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
