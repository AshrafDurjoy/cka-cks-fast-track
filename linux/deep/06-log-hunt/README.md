# 06: Live log hunt (production engineer round)

Status: unit, integration, end to end and performance tests run on the build laptop.
Free on M1: yes (Python 3 and shell only; no cluster). Works with the bash 3.2 that macOS ships.

## Why

Trading firms and labs run a live debugging round: here is a machine and its logs, users saw errors, find out why (Jane Street production engineer reports, sweep 59). Speed comes from method, not from knowing the answer.

## Steps

1. **Start.** `./hunt.sh` (or `./hunt.sh 42` to repeat a scenario). It prints the card and the scenario folder. 20 minutes on a clock.
2. **Impact first.** Find when 5xx started in `access.log` (per-minute counts with awk).
3. **Scan for faults.** Grep all logs for fault signatures and count them; the one that repeats from the jump onward is the cause, a single early hit is a decoy.
4. **Pin the time.** Earliest line for that signature (`grep ... | sort | head -1`), and check it sits at the 5xx jump.
5. **Grade.** `python3 grade.py <dir> --cause <cause> --first-seen <timestamp>`. Then say the first fix out loud (table in `answers.md`).
6. **Repeat.** Do one a day with a new seed until you finish in under 10 minutes; read `answers.md` only after each attempt.

## Cloud Foundation tie-back

Same method as a CloudTrail or VPC Flow Logs investigation in a landing zone: start from the user impact window, search for known bad events across sources, ignore the one-off noise, and confirm the timeline before naming the cause.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- Jane Street production engineer interview reports (live log debugging on a VM) and HRT OS discussion rounds: Glassdoor snippets, sweep 59, not opened.
- SREcon26 EMEA talk on look-alike causes in AI-assisted operations: slide snippet, sweep 62, not opened.
- Log line formats are made up to look like common Linux, nginx and systemd lines; they are not exact copies.
