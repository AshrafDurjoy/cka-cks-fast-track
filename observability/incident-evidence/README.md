# Incident evidence (B73)

Status: unit and integration tested with a fake `kubectl`; never run on a cluster. Free on the M1.

Pod events expire after about an hour and a restart overwrites the last logs of a crashed container (search snippet, page not opened). Postmortems written days later work from memory. This lab copies the evidence out first, then drafts the postmortem from it.

## Files

| File | What it does |
| --- | --- |
| `capture.py` | Copies events, pods, services, endpoint slices, `describe` and current plus previous logs of restarted pods into `evidence/<namespace>-<time>/`, with `manifest.json` (a SHA-256 per file). Read-only. Never reads Secrets. |
| `postmortem.py` | Drafts a postmortem from that folder: unhealthy pods, services with no ready endpoints, warning events, and files that changed or are missing. The root cause is left blank on purpose. |
| `tests/` | Unit tests, an integration script with a fake `kubectl`, and the M1 functional and end to end scripts. |
| `acceptance.md` | The six test levels and the acceptance table. |

## Use (not run)

```bash
python3 observability/incident-evidence/capture.py shop --out ./evidence --context kind-cka
python3 observability/incident-evidence/postmortem.py ./evidence/shop-<time> > postmortem.md
```

## Practise it

Run `cka/troubleshooting/05-service-no-endpoints/setup.sh`, then capture `cka-ts-05` and read the draft. It should list service `api` as having no ready endpoints before you fix it and not after. `tests/functional.sh` does this for you.

## Limits

- `describe` output can show environment variable values. Read the folder before you share it.
- Logs are copied with `--tail=2000`. A longer history needs your log store.
- The draft reads `kubectl get -o wide` text. A kubectl version that changes the columns breaks the parsing. The unit tests show which columns are used.
