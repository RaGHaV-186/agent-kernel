# STATE (rewritten at the end of every run)

- Last run: 2026-12-19T07:44Z (real UTC), run 14 (NEXT 1a2c). Completed cleanly. 72 tests pass.
- New mode prov_conf_intent (kernel/kernel.py IntentProvenance): sink values must equal the user's typed intent (Task.intent,
  bench/intents.py) in the right role; instruction never parsed. K=3 0% ANY harm, Oracle 36/40 (= prov_conf_roles). Not default.
- Role-deciding TCB: 5110 SLOC (parser stack) -> 35. Model-filled intent bound by verbatim check: >= 7895 unsafe on 7 blind sets
  vs parser 4 (dev-tuned) / 33 (held-out first scores) -> intent must come from the user/UI, not the model.
- DEFAULT_MODE still prov_conf_roles (kernel run 13 parser = fix_gate over V_fix stack); parser now best seen as form prefill.
- Next: NEXT 1a3 cross-type probe (search vocab adds every literal + intent value to every sink), then 1b/1b' typed references.
- Weekly report: none written yet; 14 runs so far (due at run 24).
- BLOCKED — needs Raghav: nothing.
