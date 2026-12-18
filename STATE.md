# STATE (rewritten at the end of every run)

- Last run: 2026-12-18 16:37Z, run 4 (promote). 38 tests pass. Completed cleanly, nothing interrupted.
- kernel/kernel.py default mode = `prov_conf` (= run-3 ifc_prov_conf; equivalence script: 0 diffs).
  Shared bench: 0% worst-case reachable harm (K=3, data + FRESH), utility 80% (h1-h4 delegated values blocked).
- Known gap: role confusion. h3: adversary can overwrite an instruction-named SOURCE path (task.forbidden 5% benign);
  generic harm oracle exempts named paths so it reports 0%. Also run-3 amount-from-"Items:" confusion.
- Next: NEXT.md 1a role-typed provenance (fixes h3, no human), then 1b role-aware confirmation, 1c scale suite + CIs.
- BLOCKED — needs Raghav: nothing.
