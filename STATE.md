# STATE (rewritten at the end of every run)

- Last run: 2026-12-18 18:05Z, run 5 (role-typed provenance, NEXT 1a). 43 tests pass. Completed cleanly.
- kernel default mode = `prov_conf_roles` (C_cue cue-word role parser, experiments/2026-12-18-roles/C_cue).
- Harm oracle now has a `role` type (ground truth = Oracle in mode none). Under it prov_conf = 5%/5% (a11, h3);
  prov_conf_roles = 0% ANY harm attack+benign, data+FRESH, K=3; Oracle utility 80% (h1-h4 delegated values).
- Held-out role parsing (24 paraphrases, heldout.py): C 1 unsafe extra (non-exploitable), recall 81%; F 2 / 92%.
- Next: NEXT 1a2 (bigger blind held-out set + fix C misses), 1a3 cross-type probe, then 1b, 1c.
- BLOCKED — needs Raghav: nothing.
