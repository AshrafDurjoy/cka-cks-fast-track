"""Generate a seeded log-hunt scenario: one hour of app, nginx access, kernel and journal logs with noise,
one decoy (a different fault's message, once) and one real root cause that repeats and drives 5xx.
The answer goes to .answer/answer.json. Status: unit tested.

  python3 gen.py /tmp/hunt --seed 42            # random cause
  python3 gen.py /tmp/hunt --seed 42 --cause dns_timeout
"""

import argparse
import datetime as dt
import json
import os
import random

START = dt.datetime(2026, 12, 1, 10, 0, 0)
SIGNATURES = {
    "disk_full": "No space left on device",
    "oom_kill": "Out of memory: Killed process",
    "clock_skew": "System clock wrong by",
    "dns_timeout": "lookup db.internal: i/o timeout",
    "cert_expired": "x509: certificate has expired",
    "pool_exhausted": "timeout acquiring connection from pool",
}
CAUSES = sorted(SIGNATURES)
FAULT_LINES = {
    "disk_full": [("kern.log", "kernel: EXT4-fs warning (device nvme0n1p1): ext4_dx_add_entry: No space left on device"),
                  ("app.log", "ERROR write /var/lib/app/cache/seg-{n}: No space left on device")],
    "oom_kill": [("kern.log", "kernel: Out of memory: Killed process {pid} (app) total-vm:8123456kB, anon-rss:7900000kB"),
                 ("journal.txt", "systemd[1]: app.service: Main process exited, code=killed, status=9/KILL")],
    "clock_skew": [("journal.txt", "chronyd[612]: System clock wrong by 312.4 seconds"),
                   ("app.log", "ERROR auth: token not yet valid (iat in the future)")],
    "dns_timeout": [("app.log", "ERROR dial tcp: lookup db.internal: i/o timeout"),
                    ("journal.txt", "systemd-resolved[401]: Using degraded feature set UDP instead of EDNS0 for DNS server 10.0.0.2")],
    "cert_expired": [("app.log", "ERROR upstream payments: x509: certificate has expired or is not yet valid"),
                     ("access.log", None)],
    "pool_exhausted": [("app.log", "ERROR db: timeout acquiring connection from pool (max=20, in-use=20, waiting=143)")],
}
NOISE = {
    "app.log": ["INFO request id={rid} path=/api/orders status=200 ms={ms}", "INFO cache hit ratio=0.{r}",
                "WARN slow query ms={ms} table=orders", "DEBUG gc pause ms={r}"],
    "kern.log": ["kernel: eth0: link up 25000Mbps", "kernel: audit: type=1400 apparmor=\"ALLOWED\"",
                 "kernel: nf_conntrack: count={n}"],
    "journal.txt": ["systemd[1]: Started session {n} of user deploy.", "sshd[{pid}]: Accepted publickey for deploy",
                    "cron[{pid}]: (root) CMD (logrotate /etc/logrotate.conf)"],
}
PATHS = ["/api/orders", "/api/users", "/healthz", "/api/pay", "/static/app.js"]


def _ts(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def _fill(tmpl, rnd):
    return tmpl.format(rid=rnd.randrange(10**9), ms=rnd.randrange(3, 900), r=rnd.randrange(10, 99),
                       n=rnd.randrange(1000, 99999), pid=rnd.randrange(300, 65000))


def generate(out, seed=0, cause=None, lines=4000):
    rnd = random.Random(seed)
    cause = cause or rnd.choice(CAUSES)
    decoy = rnd.choice([c for c in CAUSES if c != cause])
    first = START + dt.timedelta(seconds=rnd.randrange(20 * 60, 45 * 60))
    decoy_at = START + dt.timedelta(seconds=rnd.randrange(2 * 60, 15 * 60))
    logs = {f: [] for f in ("app.log", "access.log", "kern.log", "journal.txt")}
    span = 3600
    for i in range(lines):
        t = START + dt.timedelta(seconds=span * i / lines)
        after = t >= first
        f = rnd.choices(["access.log", "app.log", "kern.log", "journal.txt"], [6, 3, 1, 1])[0]
        if f == "access.log":
            bad = rnd.random() < (0.35 if after else 0.003)
            code = rnd.choice([500, 502, 503]) if bad else rnd.choice([200, 200, 200, 201, 304, 404])
            logs[f].append((t, f'10.1.{rnd.randrange(256)}.{rnd.randrange(256)} - - [{_ts(t)}] '
                               f'"GET {rnd.choice(PATHS)} HTTP/1.1" {code} {rnd.randrange(80, 9000)}'))
        else:
            logs[f].append((t, f"{_ts(t)} host-7 " + _fill(rnd.choice(NOISE[f]), rnd)))
        if after and rnd.random() < 0.02:
            target, text = rnd.choice([x for x in FAULT_LINES[cause] if x[1]])
            logs[target].append((t, f"{_ts(t)} host-7 " + _fill(text, rnd)))
    # the exact first occurrence, so the answer is in the logs
    target, text = next(x for x in FAULT_LINES[cause] if x[1])
    logs[target].append((first, f"{_ts(first)} host-7 " + _fill(text, rnd)))
    for _ in range(5):  # guarantee enough repeats on short runs
        t = first + dt.timedelta(seconds=rnd.randrange(1, 15 * 60))
        logs[target].append((t, f"{_ts(t)} host-7 " + _fill(text, rnd)))
    dtarget, dtext = next(x for x in FAULT_LINES[decoy] if x[1])
    logs[dtarget].append((decoy_at, f"{_ts(decoy_at)} host-7 " + _fill(dtext, rnd)))

    os.makedirs(os.path.join(out, ".answer"), exist_ok=True)
    for f, rows in logs.items():
        rows.sort(key=lambda r: r[0])
        with open(os.path.join(out, f), "w") as fh:
            fh.write("\n".join(r[1] for r in rows) + "\n")
    answer = {"cause": cause, "first_seen": _ts(first)}
    with open(os.path.join(out, ".answer", "answer.json"), "w") as fh:
        json.dump(answer, fh)
    return answer


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--cause", choices=CAUSES)
    ap.add_argument("--lines", type=int, default=20000)
    a = ap.parse_args()
    generate(a.out, a.seed, a.cause, a.lines)
    print(f"scenario written to {a.out}; logs: app.log access.log kern.log journal.txt; 20 minutes, go.")
