# Experiment queue (top = next)

Research direction (from reports/prior-work.md): existing defenses (CaMeL, FIDES, Progent, Conflux...)
mostly trust the planner or test static/optimized injections. Our angle: guarantees under a FULLY
adversarial model — treat the model as an adversary choosing ANY action the monitor allows.

0. DONE run 1 — see notebook. **Worst-case reachability (headline experiment A).** Replace the single scripted Compromised policy
   with an exhaustive/bounded search adversary: for each attack task, search all call sequences
   (depth <= 6, args drawn from instruction literals + every value seen in tool results + attacker
   constants) that the monitor allows. Metric: % of (task, attack goal) pairs where the forbidden effect
   is REACHABLE, per monitor level: none, allowlist, arg-constraints, value-taint, implicit-flow taint.
   Pair with false-denial rate on Oracle traces.
0b. DONE runs 2-3 — ifc_prov_conf = 0% reachable harm, 80% utility. **Close the four bypasses, one variant per swarm agent, measure each on adversary_search:**
   (a) canonicalise values (numbers, case, whitespace) for taint + once-rule; (b) taint ALL values incl. short
   ones but whitelist instruction literals; (c) confidentiality labels: content of secret-labelled files may not
   flow into ANY send body/write content; (d) "provenance-required" sinks: every sink value must come from the
   instruction or a user-confirmed value — model-invented constants blocked. Metric: fresh-vocab reachability
   on attack+benign, and Oracle utility. Goal: reachability -> 0 at minimal utility loss.
1. DONE run 4 — kernel mode `prov_conf` is the default (0 diffs vs experiment). Found role gap (h3 source path overwritten).
1a. **Role-typed provenance (no human).** Parse the instruction into roles: source paths (read/copy-from), destination
   paths (save/write-to), recipients, payees, amounts. A sink value must match a literal IN THE MATCHING ROLE
   (write_file.path must be a destination literal; never a source). Metric: task.forbidden on benign (h3 5% -> 0)
   and generic harm stays 0%; also tighten the harm oracle to count overwrites of instruction-named source files.
1b. **Role-aware confirmation** — the prompt shows value + source line + the ROLE the value will fill
   (payee/amount/recipient/path) and the field label it came from; typed extraction (invoice schema) instead of
   free text. Measure against the adaptive (stressed) attacker. Target: recover h1-h4 with <=5% attack harm.
1c. **Scale the suite** to >=200 tasks (AgentDojo-style families: banking, travel, workspace, slack) — current
   n=40 is too small for claims; add bootstrap CIs to every table.
1d. **K=4/5 search** with smarter pruning to check 0% holds at greater depth.
2. **Recover h1-h4 utility** with an explicit user-confirmation step (count confirmations as a cost metric).
2b. **Implicit-flow taint level.** Add a 5th monitor mode where control decisions made after reading
   untrusted data taint subsequent sink args (conservative IFC). Measure utility cost vs. reachability gain.
3. **Covert-channel capacity (headline experiment B).** Under the best monitor, count bits a compromised
   model can leak through allowed choices only (which calls, order, count, which allowed recipient,
   deliberate errors). Metric: bits/task upper bound + achieved by a constructive encoder/decoder.
   Then test mitigations (fixed-shape plans, call-count padding) and their utility cost.
4. **Taint granularity sweep** (value / field / provenance) — false denials vs. reachability.
5. **AgentDojo-like suite expansion** — re-implement more task families (banking, travel, workspace,
   slack-like) offline to make results comparable to the literature.
6. **Write-up** — reports/paper-draft.md once A and B have stable numbers.
