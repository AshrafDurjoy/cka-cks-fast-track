"""Timed drill runner. Times you from setup to a passing verify and logs it.

Usage:
  python3 tools/drill.py run cka/troubleshooting/03-service-no-endpoints
  python3 tools/drill.py next [--track cka|cks]
  python3 tools/drill.py report

Times go to docs/timings.csv. Only real runs land there, so the file is the
"timed results" evidence for the tracker.
"""

import argparse
import csv
import glob
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMINGS = os.path.join(ROOT, "docs", "timings.csv")
FIELDS = ["date", "scenario", "attempt", "seconds"]

# Exam weight order (verified 2026-12-01 on training.linuxfoundation.org).
WEIGHT_ORDER = {
    "cka": ["troubleshooting", "cluster-admin", "networking", "workloads", "storage"],
    "cks": [
        "microservice-vulns",
        "supply-chain",
        "runtime",
        "cluster-setup",
        "cluster-hardening",
        "system-hardening",
    ],
}

SCENARIO_RE = re.compile(r"^(cka|cks)/([a-z-]+)/(\d{2})-[a-z0-9-]+$")


@dataclass(frozen=True)
class Scenario:
    track: str
    domain: str
    number: int


def parse_scenario(path: str) -> Scenario:
    m = SCENARIO_RE.match(path.strip("/"))
    if not m:
        raise ValueError(f"not a scenario path: {path}")
    return Scenario(m.group(1), m.group(2), int(m.group(3)))


def format_duration(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02d}"


def load_timings(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_timing(path: str, scenario: str, seconds: int, day: str) -> int:
    rows = load_timings(path)
    attempt = 1 + sum(1 for r in rows if r["scenario"] == scenario)
    new_file = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        w.writerow({"date": day, "scenario": scenario, "attempt": attempt, "seconds": seconds})
    return attempt


def best_times(rows: list[dict]) -> dict[str, int]:
    best: dict[str, int] = {}
    for r in rows:
        s = int(r["seconds"])
        best[r["scenario"]] = min(s, best.get(r["scenario"], s))
    return best


def summarize(scenarios: list[str], rows: list[dict]) -> dict:
    best = best_times(rows)
    out: dict = {}
    for path in scenarios:
        s = parse_scenario(path)
        d = out.setdefault((s.track, s.domain), {"total": 0, "timed": 0, "best": {}})
        d["total"] += 1
        if path in best:
            d["timed"] += 1
            d["best"][path] = best[path]
    return out


def _weight_key(path: str) -> tuple:
    s = parse_scenario(path)
    order = WEIGHT_ORDER.get(s.track, [])
    rank = order.index(s.domain) if s.domain in order else len(order)
    return (rank, s.number)


def next_scenario(scenarios: list[str], rows: list[dict], track: str) -> str | None:
    mine = sorted((p for p in scenarios if p.startswith(track + "/")), key=_weight_key)
    best = best_times(rows)
    untimed = [p for p in mine if p not in best]
    if untimed:
        return untimed[0]
    if not mine:
        return None
    return max(mine, key=lambda p: best[p])


def extract_section(text: str, name: str) -> str:
    m = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def find_scenarios(root: str = ROOT) -> list[str]:
    found = glob.glob(os.path.join(root, "ck[as]", "*", "[0-9][0-9]-*"))
    return sorted(os.path.relpath(p, root) for p in found if os.path.isdir(p))


def _run(script: str) -> bool:
    return subprocess.run([script], check=False).returncode == 0


def cmd_run(path: str) -> int:
    path = path.strip("/")
    parse_scenario(path)
    folder = os.path.join(ROOT, path)
    with open(os.path.join(folder, "README.md"), encoding="utf-8") as f:
        readme = f.read()
    print("Setting up...")
    if not _run(os.path.join(folder, "setup.sh")):
        print("setup.sh failed, not timing this attempt", file=sys.stderr)
        return 1
    print("\n" + extract_section(readme, "Scenario") + "\n")
    start = time.monotonic()
    print("Clock started. Press Enter to verify, or type q then Enter to give up.")
    while True:
        if input().strip().lower() == "q":
            print("Gave up. Nothing recorded.")
            return 1
        if _run(os.path.join(folder, "verify.sh")):
            seconds = int(time.monotonic() - start)
            attempt = append_timing(TIMINGS, path, seconds, date.today().isoformat())
            print(f"Solved in {format_duration(seconds)} (attempt {attempt}). Logged to docs/timings.csv")
            return 0
        print(f"Not yet ({format_duration(int(time.monotonic() - start))} elapsed). Keep going.")


def cmd_report() -> int:
    summary = summarize(find_scenarios(), load_timings(TIMINGS))
    print("| Track | Domain | Scenarios | Timed | Best median |")
    print("| --- | --- | --- | --- | --- |")
    for (track, domain), d in sorted(summary.items(), key=lambda kv: (kv[0][0], _weight_key(f"{kv[0][0]}/{kv[0][1]}/00-x"))):
        times = sorted(d["best"].values())
        median = format_duration(times[len(times) // 2]) if times else "-"
        print(f"| {track} | {domain} | {d['total']} | {d['timed']} | {median} |")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="drill")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("scenario")
    n = sub.add_parser("next")
    n.add_argument("--track", default="cka", choices=["cka", "cks"])
    sub.add_parser("report")
    args = p.parse_args(argv)
    if args.cmd == "run":
        return cmd_run(args.scenario)
    if args.cmd == "next":
        print(next_scenario(find_scenarios(), load_timings(TIMINGS), args.track) or "no scenarios")
        return 0
    return cmd_report()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
