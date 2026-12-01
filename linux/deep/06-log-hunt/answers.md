# Answer key: the shortest command path

Status: run on the build laptop (`solve.sh` does exactly this, and the integration test proves it on all six causes).

## Method (say it out loud as you go)

1. **Impact first.** When did errors start? `awk '$9 ~ /^5/ {print substr($4, 13, 5)}' access.log | sort | uniq -c` gives 5xx per minute; the jump marks the incident start.
2. **Scan for faults, not for "ERROR".** Grep every file for the known signatures and count them. The one that repeats from the jump onward is the cause; one that appears once, long before, is a decoy. Look past the first framing: two causes can look the same on the first graph (SREcon26 EMEA talk on AI-assisted operations, sweep 62).
3. **Find the first occurrence.** `grep -h -F '<signature>' app.log kern.log journal.txt | sort | head -1`. The logs share one timestamp format, so a plain sort is a time sort.
4. **Check it explains the impact.** The first occurrence should sit at, or just before, the 5xx jump.
5. **Answer and grade.** `python3 grade.py <dir> --cause <cause> --first-seen <timestamp>`.

## Signatures

| Cause | Where | Line to grep | First fix to say |
| --- | --- | --- | --- |
| disk_full | kern.log, app.log | `No space left on device` | free space (logs, cache), then alert on disk use |
| oom_kill | kern.log, journal.txt | `Out of memory: Killed process` | raise the memory limit or fix the leak; alert on OOM kills |
| clock_skew | journal.txt, app.log | `System clock wrong by` | fix NTP (chrony); tokens fail when clocks drift |
| dns_timeout | app.log | `lookup db.internal: i/o timeout` | check the resolver and CoreDNS; cache, retries |
| cert_expired | app.log | `x509: certificate has expired` | renew; alert 30 days before expiry (cert-manager) |
| pool_exhausted | app.log | `timeout acquiring connection from pool` | find the slow queries holding connections; size the pool |

## Common traps

- Starting from the noisiest file: access.log is the biggest and shows the symptom, not the cause.
- Taking the first ERROR you see: the decoy is placed early on purpose.
- Grepping for "ERROR" only: kernel and systemd lines do not say ERROR.
