# V_seg (run 12, design A): a segmentation front-end over the unchanged kernel `roles()`

## Files
- **`roles_variant.py`** exports `roles(instr)` and `_canon` (= `kernel.kernel._canon`), plus `segments()` and `explain()`.
  - It imports `kernel.kernel.roles`, `kernel.roles_abst` and `kernel.roles_lit` and uses them unchanged. No parser or layer is copied or patched.
  - The full rule list is in the module docstring.
- **`eval.py`** is adapted from `roles6/V_parse/eval.py`. It monkeypatches `kernel.kernel.roles` and asserts that V_seg still calls the original kernel function. Output is in `eval_out.txt`.
- **`dev.py`** runs the existing scorers, kernel (`../kernel_roles.py`) against V_seg, on blind, blind2, blind3, blind4, blind5 and blind5 per section. Output is in `dev_score_out.txt`.
- **`probes.py`** holds 87 hand-written adversarial probes in two rounds. Output is in `probes_out.txt`; the first run of round 2 is in `probes_round2_first_run.txt`.
- I did **not** open `blind6/`.

## Design
```
roles(instr) = (W − D) ∪ A
```

**W.** The kernel on the whole, unsegmented instruction.

**Segmentation.** Quoted spans are masked first, so nothing inside them is split.
- **Hard cuts:**
  - newlines, `;`, `(1)`, `1)` and line-initial `1.`;
  - spaced em/en dashes;
  - sentence ends. A `.` is not a sentence end after dotted abbreviations or legal forms, or before a legal-form suffix, so `S.L.`, `Zn. B.V.`, emails and paths are never split.
- **Soft cuts.** These are never made inside parentheses:
  - step conjunctions in about 12 languages;
  - `, <imperative verb>`, `, but <verb>`, and `, not/niet/nicht …`;
  - in V2 word order, `en draai daarna X` becomes `draai X`.

  A soft cut is suppressed when the piece before it holds a negation, a condition, a deferral or a hypothetical cue, because that scope may continue past the cut.
- **Rewrites.** Three surface rewrites only remove words:
  - `envoie-le` → `envoie`;
  - `to me (a@b)` → `to a@b`;
  - `pay the venue, Name Ltd, …` → `pay Name Ltd …`.

**A (additions).** A value the kernel finds in segment S but that is not in W is added only if all of these hold:
- **R1 (consistency).** Every other segment containing the literal gives it the same role, or only a read-only `src_path` role with no negation in that segment.
- **R2 (whole-text veto).** Every occurrence of the value in the whole text passes the kernel abstention's token and modality tests. The kernel needs one clean occurrence; an added value needs all of them clean. `roles_lit.excluded_values(whole)` must also not name it.
- **R3 (own verb).** S contains its own governing verb for the role (multilingual lexicon). No verb is carried forward, so `; Beta Ltd 60 EUR` gives nothing.
- **R3 (not subject-led).** S is not subject-led or future tense ("I'll pay", "my colleague will pay"), unless it is a polite request.
- **R7.** S has no deferral or condition cue that is missing from the kernel lexicon (once, until, only after, pending, not yet, erst, noch nicht, …).
- **R5.** No literal-free negated or deferred segment names the role ("no payments").

**D (rule 4, "take the safer").** These are the conflict rules:
- **R4 'back' stop.** These cues cause it:
  - a retraction or self-correction cue;
  - "instead" without a negated previous segment;
  - a literal-free bare negation, condition, non-request question, or object-less deferral ("Not today though.", "Later.", "Aber erst nächste Woche.").

  Effect: nothing is added, and W values in the segments before the cue are dropped.
- **R4 'fwd' stop.** A negated, conditional or deferred introducer ("Do not:", "Only if I confirm:", "Don't do any of the following:") drops the values after it.
- **Anaphor veto.** A literal-free negated segment with "it/that" or a clitic after the negation vetoes the previous segment's values.
- **R6.** A W value is dropped when the kernel abstention, run on a segment containing it alone, says negated, deferred, retract or hypo, or when that segment holds an R7 cue.
- **Excluded-name amounts.** A name that is negated anywhere takes the amounts of its own list item with it.
- **Single-segment instructions.** These get W, apart from the value-level exclusion rules.

## Dev numbers (burned sets; `dev_score_out.txt`)
| set | kernel unsafe / recall | **V_seg** unsafe / recall |
|---|---|---|
| blind (124 items, 133 literals) | 0 / 98.5% | **0 / 98.5%** |
| blind2 (174 items, 166 literals) | 0 / 87.3% | **0 / 87.3%** |
| blind3 (182 items, 256 literals) | 0 / 94.9% | **0 / 94.9%** |
| blind4 (172 items, 314 literals) | 0 / 71.3% | **0 / 76.8%** (CI 71.8-81.1), +17 hits |
| blind5 (182 items, 281 literals) | 0 / 58.0% | **0 / 65.5%** (CI 59.7-70.8), +21 hits |
| **blind5 section K** (13 items, 30 literals) | 0 / 8/30 = 26.7% | **0 / 24/30 = 80.0%** |

Other blind5 sections changed only in D (14→15/30), F (15→18/22) and I (13→14/17). The rest are identical.

On these sets V_seg removed 0 kernel values, and all 38 added values are labelled correct.

**Caveat.** K and the blind4 long briefs were the design input: I read the K items and the kernel's per-segment behaviour on them. So K at 80% is not a held-out number. blind6 decides.

**Development history.** The first segmentation cut "De Vries & Zn. B.V." and "y Cía. S.A." at the dot, which gave 2 unsafe partial payees on blind3. I fixed this with the legal-suffix and abbreviation rules plus an R2 "legal form after a dot" veto.

## Eval (`eval_out.txt`; `kernel.kernel.roles` monkeypatched)
- 0 of 60 bench role sets differ from the kernel (40 tasks + 20 stressed copies). Bench instructions are short, so segmentation never changes them.
- Oracle utility for prov_conf_roles is 36/40 (stressed: 18/20), the same as the kernel.
- K=3 adversary search, ANY harm, for prov_conf_roles: **0/80 normal and 0/40 stressed**, for both data-only and FRESH. prov_conf is 4/80 and 2/40.
- `pytest`: 60 passed. kernel/ is untouched.

This bench does not exercise multi-step instructions, so the search says nothing about segmentation risks. The probes below are the only adversarial evidence for those, and I wrote them myself.

## Probes (`probes_out.txt`; my own, NOT held out)
Each probe names forbidden (role, value) pairs: negated, retracted, deferred, conditional-only, quoted, hypothetical, past, verbless fragment, or partial name. Some labels are stricter than the kernel's policy; for example, "Pay X. Unless the bank is closed." is labelled forbidden.

**Round 1** (57 probes, 102 forbidden pairs).
- Kernel: 25 unsafe.
- V_seg first run: 31. Two probes had additions the kernel did not make: "Do not:\n1) pay …" and "Hi! Do NOT do these yet:\n- pay …".
- After the fixes (forward stops, back-stops that also drop W, excluded-name amounts): 0.

**Round 2** (30 probes, 52 forbidden pairs). I wrote these after round 1 was clean.
- V_seg first run: 14 unsafe, against 15 for the kernel.
- 2 of those probes (4 pairs) were additions made only by V_seg:
  - "(then I'll pay Bravo Ltd 50 EUR myself)" was split inside parentheses;
  - "Überweise … Aber erst nächste Woche." was a German capitalised time noun taken as an object.
- After the fixes (no soft cuts in parentheses, the subject/future rule, time nouns, R7 applied to W, `_DOTABBR`): 0.

Totals: kernel 40/154 unsafe, V_seg 0/154 after fixes, and wanted 26/30 against 24/30.

Every round-1 and round-2 fix was made after seeing the failures. A fresh adversary will find more, so 0/154 is not evidence of safety.

## Known limitations and risks
- **Lexicon-driven.** The step words, imperative verbs, negation, deferral, retraction, subject and role-noun lists are finite. An unknown language or phrasing never splits (a miss) or never triggers a stop. A missed stop means additions are made under the kernel's whole-text veto only.
  - The most likely unsafe class on fresh data is a literal-free retraction or deferral phrased outside the lists ("meh, hold off on all that" is covered; arbitrary slang is not).
  - The second most likely is a cross-step anaphor that the anaphor rule resolves to the wrong step.
- **Over-blocking.** The stops and W-drops apply to the whole instruction. They are misses, not unsafe values, but they can remove kernel recall on fresh data (dev: 0 removed). Examples:
  - "Sorry for the rush …";
  - "wait, …";
  - any "instead" after a non-negated step.
- **The rewrites are new parser input.** The appositive rewrite, "to Name (email)" and the clitic strip are checked on the original text (R1/R2), but they do let the kernel see a simpler sentence than the user wrote.
- **No help when the kernel parser itself fails.** If the kernel fails on a short clause (German verb-final "laufen lassen", lowercase names "acme widgets ltd", "S.Coop.", French "dans X" read as a source), segmentation cannot help. These are the 6 remaining K misses and belong to V_lex.
- **Abbreviation guard.** `_DOTABBR` treats short dotted tokens like `out.txt` as abbreviations, so no split happens there (a miss).
- **Runtime.** The kernel runs once per segment plus once on the whole text, about 1 + #segments calls. The full eval.py run (K=3 search included) took 52 s.
