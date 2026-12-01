# Coding gate: 2 mediums in 45 minutes, four times in a row (roadmap M25)

Lab: none. Free on the M1 (Python 3 only).
Status: not run

## Scenario

The Phase 2 gate in `docs/roadmap.md`: solve 2 medium problems cold in 45 minutes, with all tests passing, four sessions in a row. Labs and trading firms screen on coding first (`docs/research/hiring-bar.md`), so this gate decides whether the later loops are worth booking.

## Solution

```bash
coding/gate/run.sh --list       # 6 pairs, 12 problems
coding/gate/run.sh              # random pair: blanks it, starts the clock, tests, logs
coding/gate/run.sh --streak     # passes in a row; the gate is 4
```

The pairs (`coding/gate_p1.py` to `gate_p6.py`, specs in `coding/tests/test_gate.py`):

| Pair | Problems | Patterns |
| --- | --- | --- |
| 1 | product_except_self, longest_consecutive | prefix and suffix, set run heads |
| 2 | spiral_order, rotate | bounds, reverse and transpose |
| 3 | search_range, min_rate | bisect, binary search on the answer |
| 4 | min_rooms, removals_to_non_overlap | heap of ends, greedy by end |
| 5 | paths_with_obstacles, decode_ways | grid DP, rolling DP |
| 6 | can_finish, minutes_to_spread | topological sort, multi-source BFS |

## Explanation

The rules that make the gate honest:

1. Cold means you have not looked at that pair's solution in the last 7 days.
2. The clock runs from the first read of the specs to all tests passing. Over 45 minutes is a FAIL even if correct.
3. Talk out loud as if an interviewer is listening: plan, cost, edge cases, then code.
4. A FAIL resets the streak. Write the mistake in `coding/timing-log.md`.
5. When every pair has passed twice, write new pairs in the same shape (test first, worked solution, pattern, cost, cold variant) so the gate measures skill, not memory.

## Break it and redo

1. Run one pair in Go instead, against hand-written table tests.
2. Do a pair with no tests visible, writing your own cases first, then compare with the real tests.

## Timed results

`coding/gate/gate-log.md` (written by the runner).

## Cloud Foundation tie-back

Same idea as a release gate: an objective check, repeated until it passes reliably, before promoting to the next environment. Here the next environment is the Track L and top Track T loops.

## Sources

- Python standard library docs (`unittest`, `bisect`, `heapq`): not opened this cycle, not checked.
- `docs/research/hiring-bar.md` for why coding is the first screen (read in B26).
