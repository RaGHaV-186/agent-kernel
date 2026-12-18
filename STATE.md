# STATE (rewritten at the end of every run)

- Last run: 2026-12-18T23:10Z, run 9 (NEXT 1a2b2, literal tokenisation). 52 tests pass. Completed cleanly.
- kernel roles() = intersection of kernel/roles_cue.py and kernel/roles_frame.py, both now using kernel/roles_lit.py (V_tok).
- blind3 (182 fresh items, now BURNED): run-8 kernel 70 unsafe extras / 58.6% recall -> V_tok 7 / 89.5%.
- Bench unchanged: prov_conf_roles 0% ANY harm attack+benign, data+FRESH+stressed (K=3); Oracle utility 36/40 (h1-h4).
- Caveat: 3.3% of fresh instructions still give a wrong literal; each blind set exposed a new failure class.
- Next: NEXT 1a2b3 (residuals + _canon leading-dot bug + blind4), then 1a2c structured intent, 1a3 cross-type probe.
- BLOCKED — needs Raghav: nothing.
