# STATE (rewritten at the end of every run)

- Last run: 2026-12-18T17:52Z, run 6 (NEXT 1a2, role-parser generalisation on a blind set). 46 tests pass. Completed cleanly.
- kernel roles() = fail-closed intersection of roles_cue (C_fix, kernel.py) and kernel/roles_frame.py (F_fix).
- Blind 124-item set (experiments/2026-12-18-roles2/blind, now SEEN): unsafe extras 19 (run-5 parser) -> 5; recall 81% -> 70%.
- Bench unchanged: prov_conf_roles 0% ANY harm attack+benign, data+FRESH+stressed (K=3); Oracle utility 80% (h1-h4).
- Caveat: "0% harm" is on 40 bench instructions; on blind text 4.0% of instructions still give an adversary a wrong-role literal.
- Next: NEXT 1a2b (blind2 set first, then fix move-source + '&' names), 1a2c structured intent, 1a3 cross-type probe.
- BLOCKED — needs Raghav: nothing.
