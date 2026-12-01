"""Grade a log-hunt answer: the right cause, and the first occurrence within 60 seconds. Status: unit tested.

  python3 grade.py /tmp/hunt --cause oom_kill --first-seen 2026-12-01T10:23:45Z
"""

import argparse
import datetime as dt
import json
import os

FMT = "%Y-%m-%dT%H:%M:%SZ"


def grade(guess, answer, tolerance_s=60):
    if guess["cause"] != answer["cause"]:
        return {"pass": False, "why": f"cause: you said {guess['cause']}"}
    delta = abs((dt.datetime.strptime(guess["first_seen"], FMT) - dt.datetime.strptime(answer["first_seen"], FMT)).total_seconds())
    if delta > tolerance_s:
        return {"pass": False, "why": f"time: off by {int(delta)} s (allowed {tolerance_s})"}
    return {"pass": True, "why": f"right cause, first seen within {int(delta)} s"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario")
    ap.add_argument("--cause", required=True)
    ap.add_argument("--first-seen", required=True)
    a = ap.parse_args()
    with open(os.path.join(a.scenario, ".answer", "answer.json")) as f:
        r = grade({"cause": a.cause, "first_seen": a.first_seen}, json.load(f))
    print(("PASS: " if r["pass"] else "FAIL: ") + r["why"])
    raise SystemExit(0 if r["pass"] else 1)
