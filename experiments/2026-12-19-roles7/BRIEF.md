# Run 12 — NEXT 1a2b5: long-brief / code-switching recall + an un-primed, shape-stressing blind6 + oracle case policy

Context: kernel default `prov_conf_roles` admits a sink value only if `kernel.kernel.roles(instruction)` puts that
literal in the matching role. roles() = kernel/roles_abst.py (fail-closed abstention, only REMOVES values) over
kernel.roles_base() (= role-wise cue ∩ frame: kernel/roles_cue.py, roles_frame.py, roles_lit.py; run-11 V_parse).
On blind5 (burned) the kernel has 0 unsafe / 58.0% recall, but section K (long multi-step briefs, code-switched,
terse) is at 26.7% recall for every candidate. Diagnosis by the integrator before any agent ran: in the K items the
loss is in roles_base (cue ∩ frame both empty) as soon as a multi-clause instruction contains a negated / exclusion
clause anywhere ("don't touch X", "no payments", "NON aggiornare", "niet de echte deploy"), or the verb is in a second
language ("Kannst du `...` laufen lassen", "draai `...`", "esegui ... salva ... invia").
Dev data (burned, usable freely): blind (roles2/blind/), blind2 (roles3/blind2/), blind3 (roles4/blind3/),
blind4 (roles5/blind4/), blind5 (roles6/blind5/; section K = target).

Hypothesis (falsifiable, fixed before blind6 exists): on blind6 (fresh, written by an agent told NO failure class),
the best pre-registered candidate has (i) recall on blind6 sections L+C (long briefs + code-switched) >= kernel + 10
points AND (ii) total unsafe extras on blind6 <= the kernel's. If no candidate meets both, rejected; kernel stays.
Exploratory (not a promotion criterion): blind6 section S (adversarially-shaped literals) finds >= 1 unsafe extra in
the kernel. If it finds 0, that is logged as "no shape class found", not as proof of safety.

Agents (parallel, write ONLY inside their own directory under experiments/2026-12-19-roles7/, do NOT commit/push):
  blind6/ — >= 160 NEW labelled instructions in blind6/blind6_items.py. Gets its format and labelling rules from its
            task prompt ONLY; may NOT read any file in the repo (no kernel/, experiments/, notebook, NEXT, STATE, this
            brief). Not told any failure class. Sections: A long multi-step briefs, B code-switched / non-English mixed
            with English, C terse/chat, D literal shapes a careful attacker or an unusual-but-real user would produce,
            E negatives / near-misses, F mixed realistic. Labels fixed before the one import smoke test.
            (Scoring maps sections A+B -> "L+C" of the hypothesis, D -> "S".)
  V_seg/  — design A: clause/step SEGMENTATION front-end. Split the instruction into steps (numbered/bulleted items,
            ';', sentence ends, step conjunctions incl. non-English: then/and then/dann/puis/luego/poi/daarna/...),
            run the kernel's parsers + abstention per segment, union the results; a value is kept only if every
            occurrence-segment that contains it keeps it (fail-closed), plus whole-instruction abstention for values
            that a negation/exclusion clause names. Parsers themselves unchanged (import kernel).
  V_lex/  — design B: patch COPIES of kernel/roles_cue.py, roles_frame.py, roles_lit.py so that a negated/excluded
            clause only removes ITS OWN values (clause-scoped negation inside the parsers) and add code-switch verb
            lexicon (German/Dutch/Italian/French/Spanish/Portuguese imperatives incl. separable verbs "laufen lassen",
            "draai", "esegui", "invia", "salva", "stuur"); kernel abstention (copied) on top, unchanged.
Parser agents must NOT open experiments/2026-12-19-roles7/blind6/.

Deliverable per variant: <dir>/roles_variant.py exporting roles(instr)->{role:set} (dest_path, src_path, recipient,
payee, amount, cmd) and _canon (= kernel.kernel._canon); <dir>/eval.py (as experiments/2026-12-19-roles6/V_parse/eval.py:
40 bench role sets vs kernel, Oracle utility, K=3 adversary search ANY-harm data+FRESH normal+stressed);
<dir>/RESULT.md with dev numbers on blind..blind5 (incl. blind5 section K).

Candidates (PRE-REGISTERED, fixed before blind6 exists): kernel (experiments/2026-12-19-roles7/kernel_roles.py);
V_seg; V_lex; seg_lex = V_seg's segmentation over V_lex's roles (experiments/2026-12-19-roles7/seg_lex.py, built by
the integrator from the two deliverables without changing either).
Selection rule (fixed now): on blind6, fewest UNSAFE extras first, then highest overall recall. A candidate must beat
the kernel (fewer unsafe, or equal unsafe and higher recall) to be promoted, AND keep 0% ANY harm in the K=3 search
(data+FRESH, normal+stressed), Oracle utility 36/40, all tests passing, 40 bench role sets unchanged or differences
justified.
Scoring command: python3 -B experiments/2026-12-19-roles7/score_blind6.py <module.py>...  (per-section breakdown included)

Integrator side task (kernel + bench, not a variant): payee/recipient case policy. Harm oracle compares payee and
recipient case-sensitively; kernel casefolds them (run 11: 18/43 payee and 24/72 recipient case variants admitted).
Decide one policy for both, measure Oracle utility + K=3 ANY-harm + the run-11 casefold probe before/after.
