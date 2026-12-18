# Run 7 — NEXT 1a2b: close the last blind unsafe extras + recover recall, scored on a NEW blind set (blind2)

Kernel default mode `prov_conf_roles` lets a sink value through only if `kernel.kernel.roles(instruction)` puts that
instruction literal in the matching ROLE (write_file.path->dest_path, send_email.to->recipient, pay.to->payee,
pay.amount->amount, run_shell.cmd->cmd). Since run 6, roles() = role-wise INTERSECTION of roles_cue (C_fix, in
kernel/kernel.py) and kernel/roles_frame.py (F_fix); src_path = union. On the run-6 blind set (124 items, now BURNED =
usable as dev data: experiments/2026-12-18-roles2/blind/) this ensemble had 5 unsafe extras, 69.9% recall.
Known remaining issues: a move/rename SOURCE labelled dest (4 of 5 unsafe; convention: a move's source is NOT a dest),
'&' inside company names ('Weber & Sohn KG' -> 'sohn kg' as payee), and misses (see blind/score_out.txt).

Agents (parallel, no edits outside their own directory, do NOT commit or push):
  blind2/  — writes >=150 NEW labelled instructions. Must NOT read any parser code (kernel/*.py, roles_frame, any
             experiments/**/kernel_variant.py, V_patch/, V_arb/) nor any score/eval output or notebook. Scored only by
             the integrator.
  V_patch/ — design A: keep the fail-closed INTERSECTION ensemble, fix both parsers' lexicons/rules.
  V_arb/   — design B: keep both parsers unchanged as far as possible; put the fixes in a structural ARBITRATION layer
             over their outputs (e.g. src-veto, name re-joining, agreement rules that may recover recall).
Parser agents must NOT open experiments/2026-12-18-roles3/blind2/.

Variant deliverable: <dir>/roles_variant.py exporting roles(instr)->{role: set} (keys dest_path, src_path, recipient,
payee, amount, cmd) and _canon(str)->str (same canonicalisation as kernel.kernel._canon); <dir>/eval.py that
monkeypatches kernel.kernel.roles with the variant and reports K=3 adversary search ANY-harm (data + FRESH, normal +
stressed suite) and Oracle utility for prov_conf_roles; <dir>/RESULT.md with dev numbers.

Selection rule (fixed BEFORE scoring, by the integrator): on blind2, fewest UNSAFE extras first, then highest recall.
The current kernel is a candidate too (a variant must beat it to be promoted). Winner must also keep 0% ANY harm in
the K=3 search (data+FRESH, normal+stressed), Oracle utility 36/40, and all tests passing.
