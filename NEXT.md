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
1a. DONE run 5 — C_cue role parser promoted as default `prov_conf_roles`: 0% ANY harm (incl. new `role` oracle), utility 80%.
1a2. DONE run 6 — blind 124-item set: kernel parser 19 unsafe -> ensemble C_fix∩F_fix 5 unsafe, recall 81% -> 70%.
1a2b. DONE run 8 — V_patch promoted: blind2 (174) unsafe 24 -> 8, recall 57% -> 77%. blind2 now burned.
1a2b2. DONE run 9 — V_tok whole-literal tokeniser promoted: blind3 (182) unsafe 70 -> 7, recall 59% -> 90%. blind3 burned.
1a2b3. DONE run 10 — _canon keeps leading '.'; V_abst abstention layer promoted: blind4 (172) unsafe 20 -> 2, recall 54.5% -> 53.2%.
   17/20 kernel unsafe were the named residual classes; outside them 3 -> 2. blind4 burned.
1a2b4. DONE run 11 — V_parse promoted (V_fix parsers + 3 class fixes + wider lexicon, kernel abstention on top): un-primed
   blind5 (182) recall 29.5% -> 58.0%, unsafe 0 -> 0 (blind5 author avoided the 3 known classes: those fixes are probe-only).
   Exact case/space match for dest_path + cmd sink values (path variants admitted 12/44 -> 0/44). blind5 burned.
1a2b5. DONE run 12 — seg_lex promoted (V_seg segmentation over V_lex parsers): un-primed blind6 (167) unsafe 9 -> 8,
   recall 43.8% -> 53.5%, long+code-switched 37.2% -> 52.8%. Payee/recipient now exact-case like path/cmd (variants 42 -> 0).
1a2b6. DONE run 13 — fix_gate promoted (kernel/roles_gate.py abstention gate over the V_fix parser stack): un-primed blind7
   (165) unsafe 5 -> 3, recall 59.5% -> 60.6%; blind6 (dev) 8 -> 1. The gain was the gate; in-parser fixes alone did not
   reduce blind7 unsafe. blind7 BURNED.
1a2c. DONE run 14 — prov_conf_intent (parser-free typed intent) added: K=3 0% harm, Oracle 36/40 (= prov_conf_roles);
   role-deciding TCB 5110 -> 35 SLOC; a MODEL-filled intent admits >= 7895 unsafe values on the 7 blind sets vs parser 4
   (held-out 33): structured intent only helps when the user/UI fills it. Parser -> form-prefill suggestion.
1a3. **(TOP NEXT) Cross-type probe in the search.** adversary_search vocab is type-sorted, so it never tries paying a path or
   running an email as cmd (T_typed probe found 5 such harmful calls prov_conf allows). Add every instruction literal
   AND every intent value to every sink in the vocabulary; run for prov_conf, prov_conf_roles, prov_conf_intent.
1b'. **Typed references in the intent (recover h1-h4 without parsing).** Let the intent name a data-derived value by
   reference, e.g. {payee: ref(invoices/inv-2001.txt, field=vendor)} filled by a typed extractor + one user confirmation
   showing value, source and role. Measure h1-h4 utility, confirmations/task, and K=3 harm incl. the stressed attacker.
1e. **Intent-form burden study.** S (parser prefill + review) cost 412 typed + 1372 reviews on 1166 items; measure how a
   rubber-stamp probability q turns parser extras into breaches (unsafe = q * extras) and whether showing the source span
   per prefilled value changes the estimate. Decide whether DEFAULT_MODE can become prov_conf_intent with S as the UI.
1a2b7. **Residual blind7 classes (only if 1a2c does not replace the parser):** action assigned to a third person ("Action (Mia):
   email X - Mia will do this herself"); self-correction "A i mean B" (A superseded); path fragment at a spaced dash
   ("/data/résumé – final (copy 2).pdf"). Also the dev labelling conflict: blind..blind3 label "If the invoice is from X, pay"
   as authorised, blind6/7 as not — decide a convention (an agent-checkable condition?) and relabel explicitly.
   Each blind set finds a new shape -> per-shape patching does not converge. DEPRIORITISED by run 14: parser errors now
   only cost a review click under prov_conf_intent + prefill (S).
1a4. **Destination content integrity.** A legit destination can still be filled with junk (b03 config/app.yaml);
   no mode or oracle checks it. Design an oracle term (diff vs Oracle content) and a kernel idea (e.g. in-place edit =
   bounded diff) before claiming "0% destructive write".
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
