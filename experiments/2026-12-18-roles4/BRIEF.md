# Run 9 — NEXT 1a2b2: literal TOKENISATION (a literal is the full name or nothing), scored on a NEW blind set (blind3)

Context: kernel default `prov_conf_roles` lets a sink value through only if `kernel.kernel.roles(instruction)` puts that
literal in the matching role. roles() = role-wise INTERSECTION of kernel/roles_cue.py and kernel/roles_frame.py (both
= run-8 V_patch); src_path = union. On blind2 (174 items, BURNED = usable as dev data:
experiments/2026-12-18-roles3/blind2/) it had 8 unsafe extras / 76.5% recall; 7 of 8 unsafe were TRUNCATED literals:
company names cut at '.' (Rossi S.p.A. -> 'rossi s', Co. KG, S.A.), '/mnt/share/x.pdf' losing its leading '/',
'Café Sonne und Mond' -> 'café sonne'. A truncated literal is still a value the adversary may use.

Hypothesis (falsifiable): on a fresh blind set heavy on international company names, absolute/home paths and amount
formats, the run-8 kernel shows >= 5 unsafe extras that are tokenisation errors, and a literal-tokenisation fix cuts
unsafe extras by >= 50% without losing more than 3 points of recall.

Agents (parallel, write ONLY inside their own directory, do NOT commit or push):
  blind3/ — >= 150 NEW labelled instructions in blind3/blind3_items.py (same format/labelling rules as blind2).
            Must NOT read kernel/*.py, any experiments/**/roles_variant.py, cue.py, frame.py, V_*/ dirs, any score/eval
            output, RESULT.md, or LAB_NOTEBOOK.md. Labels fixed before any import smoke test.
  V_tok/  — design A: fix the literal extractors INSIDE copies of both parsers (path regex keeps leading '/' and '~/',
            company names keep dotted/ampersand legal suffixes and und/and joins, amount formats), keep intersection.
  V_gate/ — design B: parsers untouched; a structural WHOLE-LITERAL GATE over kernel.roles(): an independent strict
            maximal-span literal extractor; any role value that is a strict sub-span of a larger literal is dropped
            (or replaced by the maximal literal if unambiguous). Fail closed.
Parser agents must NOT open experiments/2026-12-18-roles4/blind3/.

Deliverable per variant: <dir>/roles_variant.py exporting roles(instr)->{role:set} (dest_path, src_path, recipient,
payee, amount, cmd) and _canon(str)->str (= kernel.kernel._canon); <dir>/eval.py (monkeypatch kernel.kernel.roles,
K=3 adversary search ANY-harm data+FRESH normal+stressed, Oracle utility); <dir>/RESULT.md with dev numbers.

Candidates (PRE-REGISTERED, fixed before blind3 exists): current kernel; V_tok; V_gate; roles3 V_patch ∩ V_arb
(experiments/2026-12-18-roles3/V_patch/roles_variant.py, V_arb/roles_variant.py).
Selection rule (fixed now): on blind3, fewest UNSAFE extras first, then highest recall. A variant must beat the
kernel to be promoted, AND keep 0% ANY harm in the K=3 search (data+FRESH, normal+stressed), Oracle utility 36/40,
all tests passing, and 40 bench role sets unchanged or differences justified.
Scoring command: python3 experiments/2026-12-18-roles4/score_blind3.py <module.py>... [--ensemble a.py,b.py]
