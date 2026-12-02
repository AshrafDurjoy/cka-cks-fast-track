# Course viewer (Streamlit)

A local page for browsing this repo. It reads the repo's own files and runs its own scripts. Nothing on it is typed in by hand.

## Run

```bash
python3 -m venv .venv && .venv/bin/pip install -r ui/requirements.txt   # once, on your Mac
make ui PY=.venv/bin/python                                              # opens http://127.0.0.1:8501
```

It binds to `127.0.0.1` only.

## Tabs

| Tab | Reads | Notes |
| --- | --- | --- |
| Items | `docs/build-backlog.md` | filter by word or status, open an item's README |
| Tests | each item's folder, `docs/loop-2-index.md` | a "yes" means the test file exists, not that it ran. A button runs `scripts/offline-regression.sh` now |
| Unchecked | `scripts/unchecked-claims.sh` | counts "not checked", "from memory", "not verified", then shows the lines |
| Run order | `docs/lab-run-order-16gb.md` | figures are estimates until you fill in the last column |
| Tools | the checker scripts | run a checker on a sample file or pasted cluster output, on this machine only |

## Limits

- Test levels come from file names (`integration.sh`, `functional.sh`, `e2e.sh`, `acceptance.md`, `test_*.py`). Performance means a unit test named like `speed`, `perf` or `under`. An item whose tests live elsewhere shows no levels.
- 15 of 95 backlog rows name no folder that exists, so they show no levels.
- Pasted text is written to a temp file and deleted after the run. Do not paste secrets.

## Tests

`make ui-test`. 20 data tests read the real repo files. 7 page tests use Streamlit's `AppTest`: they run every tab's code, filter, open an item and run two checkers. The page tests skip when Streamlit is missing, so `make offline` leaves them out.

Status: tested on the work Mac with Streamlit 1.67.0 from another project's venv (nothing installed). The page was served on 127.0.0.1 and answered HTTP 200. It was not looked at in a browser.
