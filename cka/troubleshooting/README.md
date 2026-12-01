# Troubleshooting scenarios (CKA, 30% of the exam)

Each folder is one broken cluster state.

```bash
make scenarios            # list
bash scripts/scenario.sh break 01   # create the fault
bash scripts/scenario.sh check 01   # passes when fixed
bash scripts/scenario.sh fix 01     # the reference fix
bash scripts/scenario.sh reset 01   # clean up
make selftest             # proves every scenario: broken before fix, healthy after
```

Top-down loop for each one:
1. Read the fix and the explanation in the scenario README. Run the fix.
2. Reset. Break it. Fix it yourself, timed. Write the time in `docs/tracker.md`.
3. Reset. Break it. Fix it again with a different command path.

The self-test checks the scenarios are valid. It does not test your skill.
Scenario 06 needs a network plugin that enforces NetworkPolicy. If `make selftest`
says scenario 06 passes before the fix, your kind version does not enforce it. Install Calico.
