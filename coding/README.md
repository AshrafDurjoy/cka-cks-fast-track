# Coding practice: 30 problems in Python

Status: not run. Standard library only. Python appears in 14 of the 20 counted ads (`docs/ad-count-2026-12.md`), and coding is tested almost everywhere (`docs/research/hiring-bar.md`). Roadmap M02 and M19. Plan: 2 hours every day.

## The loop for each problem (worked example first, then cold)

1. **Read** the test for the problem (the spec), then the worked solution and its docstring: pattern, cost, cold variant.
2. **Run** the tests on the worked solution: `python3 -m unittest discover -s coding/tests -t .`
3. **Explain** the solution out loud in two minutes: the pattern, why it is correct, its cost.
4. **Blank it:** `python3 coding/blank.py <module>` writes `coding/practice/<module>.py` with empty bodies (git ignores it).
5. **Rebuild** it from memory against a stopwatch: `CODING_PRACTICE=1 python3 -m unittest coding.tests.<test_file>`. Log the time.
6. **Cold variant** a week later: solve the docstring's variant from a blank file, timed, with your own tests.

## Problems

| Module | Problems | Pattern |
| --- | --- | --- |
| `arrays_hashing.py` | two_sum, group_anagrams, top_k_frequent, duplicate_within_k | dict and set lookups |
| `two_pointers.py` | is_palindrome, pair_sum_sorted, three_sum | move inward from both ends |
| `sliding_window.py` | longest_unique, max_window_sum, rate_limit | grow right, shrink left |
| `stack.py` | valid_brackets, days_until_warmer, eval_rpn | last in, first out, monotonic stack |
| `binary_search.py` | search, first_bad, search_rotated | halve the space |
| `intervals.py` | merge, insert, max_concurrent | sort by start, sweep |
| `graphs.py` | count_islands, apply_order, fewest_hops | BFS, topological sort |
| `heaps.py` | k_largest, merge_sorted, schedule | least item first |
| `infra_parsing.py` | count_levels, status_summary, not_ready_pods, overlapping_cidrs, semver_sort | practical scripting round |
| `gpu_scheduler.py` | Cluster.submit (best fit), minimal preemption, finish, utilisation | object-oriented design round (reported AI infra question) |

Tests: `coding/tests/test_basics.py`, `test_algorithms.py`, `test_infra_parsing.py`.

## Suggested order across the month

| Days | Modules |
| --- | --- |
| 1-4 | arrays_hashing, two_pointers, infra_parsing (count_levels, not_ready_pods) |
| 5-8 | sliding_window, stack, infra_parsing (status_summary) |
| 9-14 | binary_search, intervals, infra_parsing (overlapping_cidrs, semver_sort) |
| 15-21 | graphs, heaps |
| 22-30 | Every module blanked and rebuilt cold, then the cold variants, timed |

## Phase 1 set: 20 mediums in Python, 8 in Go (roadmap M19, months 2-4)

Runs free on the M1. Same loop as above: read the test, run, explain, blank, rebuild timed, cold variant a week later. Log every timed attempt in `coding/timing-log.md`.

| Module | Problems | Pattern |
| --- | --- | --- |
| `dp.py` | coin_change, longest_increasing, word_break | table bottom up |
| `trees.py` | level_order, right_side_view, kth_smallest | BFS by level, in-order DFS |
| `backtracking.py` | subsets, permutations, combination_sum | choose, recurse, un-choose |
| `weighted_graphs.py` | network_delay, components, grid_shortest_path | Dijkstra, union-find, grid BFS |
| `design.py` | LRUCache, TokenBucket, TimeMap | data structure per operation, injected clock |
| `strings_medium.py` | longest_palindrome, decode_string, min_window | centres, stack, window with counts |
| `infra_phase1.py` | percentile_by_route, HashRing | parse then group, consistent hashing |

Tests: `python3 -m unittest coding.tests.test_phase1` (20 tests).

Go set in `coding/go/` (TwoSum, ValidBrackets, LongestUnique, MergeIntervals, TopK, ApplyOrder, NotReady, LRU): `cd coding/go && go test ./...`. Same problems as the Python basics, so the time goes on Go idioms: slices as stacks, `sort.Slice`, maps, `container/list`, table tests.

Order: weeks 1-4 one Python module every 2 days plus one Go problem a day; weeks 5-12 cold variants only, two per session, timed.

## Gate

Runner and pairs: `coding/gate/README.md` (`coding/gate/run.sh`).

Phase 2 gate in `GOAL.md`: 2 medium problems in 45 minutes, four times in a row. This set is the floor, not the ceiling; after day 30, add new problems in the same shape (test first, worked solution with pattern, cost and variant).

## Sources

- Python standard library docs (`collections`, `heapq`, `ipaddress`, `bisect`), Go standard library docs (`sort`, `container/list`, `testing`): not opened this cycle, not checked. Problem patterns are common interview patterns, written fresh for this repo.
