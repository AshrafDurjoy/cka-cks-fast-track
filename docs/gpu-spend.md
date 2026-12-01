# GPU spend log

Every paid GPU session gets one row. Real figures only: start and end from `gpu/session-1/run.sh`, cost from Cost Explorer the next day.

| Date | Session | Instance type, region | Start (UTC) | End (UTC) | Hours | Planned cost | Actual cost (Cost Explorer) | Torn down (yes or no) | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

Rules:
1. Budget alarm applied before the node starts.
2. Time box written here before `run.sh up`.
3. Torn down the same day, checked in the console (no GPU instances, no node group, no leftover load balancers or volumes).
