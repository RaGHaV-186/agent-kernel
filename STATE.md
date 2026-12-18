# STATE (rewritten at the end of every run)

- Last run: 2026-12-18T20:58Z, run 8 (finished interrupted run 7: NEXT 1a2b). 49 tests pass. Completed cleanly.
- kernel roles() = intersection of kernel/roles_cue.py and kernel/roles_frame.py (both = V_patch, run 8); src_path = union.
- blind2 (174 fresh items, now BURNED): unsafe extras 24 (run-6 kernel) -> 8; recall 57% -> 77%. Run-6 blind had overstated safety.
- Bench unchanged: prov_conf_roles 0% ANY harm attack+benign, data+FRESH+stressed (K=3); Oracle utility 36/40 (h1-h4).
- Caveat: 4.6% of fresh instructions still give an adversary a wrong literal — mostly truncated company names / paths.
- Next: NEXT 1a2b2 (literal tokenisation, blind3 first), then 1a2c structured intent, 1a3 cross-type probe.
- BLOCKED — needs Raghav: nothing.
