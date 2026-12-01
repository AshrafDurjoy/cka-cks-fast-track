# Acceptance and test map: B87 image pull model

Status: unit, integration and performance run on the build laptop. The functional test calibrates the model against a real `docker pull` on the M1 and needs Colima, a registry and a saved manifest. Nothing here was compared with a real pull yet, so treat every number as a model, not a measurement.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Manifest parsing, cache plan, eager, lazy, compare, upgrade cost, report (24) | `python3 ai-infra/image-pull/tests/test_image_pull.py` | Build laptop | Pass |
| Integration | Three fixture manifests through the command line, both profiles, advice, refusals | `ai-infra/image-pull/tests/integration.sh` | Build laptop | Pass |
| Functional | Time a real `docker pull`, print it next to the model, fail if more than 3x apart | `IMAGE=... MANIFEST=... ai-infra/image-pull/tests/functional.sh` | M1 (Colima) | Not run |
| End to end | Integration, then functional | `ai-infra/image-pull/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 200 estimates of a 120-layer image in under 1 s | `test_image_pull.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a 20 GB ML image in 6 layers on a slow disk | you run the model | eager pull about 10 minutes; a lazy start that reads 85% gives almost nothing back, and the report says so | `python3 ai-infra/image-pull/image_pull.py ai-infra/image-pull/fake/manifest-ml-v1.json --read-fraction 0.85` |
| 2 | the same image on a fast profile | you run `--profile fast` | under 10 minutes, about 9x faster than slow for a 9.4 GB image (snippet anchor) | `... --profile fast` |
| 3 | an app-only change | you compare v1 and v2 | one 60 MB layer to pull | `... manifest-ml-v2-app.json --upgrade-from manifest-ml-v1.json` |
| 4 | a rebuilt weights layer | you compare | 14 GB to pull again and advice to keep weights in a separate image or a volume | `... manifest-ml-v2-weights.json --upgrade-from ...` |
| 5 | an interviewer asks "a new GPU node takes 8 minutes to start serving, what do you do?" | you answer in 3 minutes | split the time: node provision, image pull, weights load; pre-pull or bake the image into the node image, split weights from code, lazy pulling only if the start reads little, a warm pool | spoken |
| 6 | an interviewer asks "should we turn on lazy pulling?" | you answer in 2 minutes | it helps when the start touches a small part of the image; ML inference often reads nearly all of it; it moves cost to run time and adds a registry dependency while running | spoken |

Not checked: every figure from the snippets (266.7 s, 29.8 s, 16.9 to 17.6 s, 2.8 s), containerd's default of 3 concurrent downloads, and that layers unpack strictly in order. The model ignores layer compression ratios, registry rate limits and the memory used while unpacking.
