# B95 acceptance (yours to tick on the M1)

- [ ] Install VPA in recommendation-only mode on kind (not run).
- [ ] Run a steady CPU pod for 24 hours, export its usage, run `vpa_sim.py` on it.
- [ ] Compare with `kubectl describe vpa`. Note the gap; the model uses exact percentiles.
- [ ] Check the constants against the VPA version you installed.
- [ ] Explain in two sentences why a short history gives a wide upper bound.
