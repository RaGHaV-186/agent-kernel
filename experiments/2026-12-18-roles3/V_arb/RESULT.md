# Run 7, V_arb (design B: structural arbitration over the unchanged parsers)

`roles_variant.py` exports `roles(instr)` and `_canon` (= `kernel.kernel._canon`). It calls the
ORIGINAL `kernel.kernel.roles_cue` (C_fix) and `kernel.roles_frame.roles` (F_fix), captured at import
time, so patching `kernel.kernel.roles` cannot recurse. Neither parser is edited. Start from the run-6
ensemble (sink = intersection, src = union). Then apply a structural layer that does not depend on
either parser: its own tokeniser, which reuses the kernel's literal regexes, plus sentence and clause
splitting. The layer does the following:

1. **src-veto.** A path in a source position is removed from dest_path and added to src_path. Source
   positions are:
   - the object of move/rename/relocate/mv (always);
   - the object of copy/duplicate/mirror/back up/export/clone when a later path fills that verb's
     destination slot;
   - `from X` (not after removal verbs: `delete Y from X` edits X);
   - `from the backup in X`;
   - `a copy/duplicate/backup of X`;
   - `the file at X ... in Y`;
   - `using X as ...` and `X as the source/reference/template`;
   - the subject in `X should end up in Y` and `please have X copied over to Y`.

   There are three exceptions:
   - X fills an explicit to/into/as/named destination slot in another occurrence (`Move A to B, then
     copy B to C` keeps B).
   - X is edited in place by a later edit verb (`..., then change the title in X`).
   - X is the target of an un-negated `replace the original`. Literals are excluded when matching
     this phrase, because the kernel's `_ORIG` regex also matches "old" inside `docs/old.md`.
2. **Company-name re-joining.** For `NAME (&|+|und) PAYEE`, the payee is replaced by the full literal
   (`weber & sohn kg`). `NAME and PAYEE` is joined only when PAYEE ends in a company suffix (KG,
   GmbH, Ltd, Sons, ...). Leading verbs and currency words are stripped. No name is invented.
3. **Recall recovery.**
   - A sink literal labelled by exactly ONE parser is accepted only if a strict structural pattern
     confirms it:
     - **Dest:** a to/into/onto/as/named/at/in/under slot of a write/copy/move verb, where the path is
       the last one in its clause (or fronted, as in `Into X goes`). Locative and indirection nouns
       (`the address in X`, `the copy in X`, `the directory named in X`) do not count. In-place edits
       with a single path also qualify.
     - **Recipient:** let E know, loop in E, keep E in the loop, ping/notify/inform/cc/email/message E,
       note to E, write/writing to E, `To E, send`, send/forward ... to E. A list continuation (`A and
       B`) also qualifies.
     - **Payee/amount:** pay frames with a currency next to the amount.
     - **Cmd:** run/execute/running `X`, `<show/pipe/save/...> the output of X`, start/launch ... with
       `X`.
   - A few frames are accepted even when NEITHER parser labels the literal:
     - copy-frame destination slot when another path in the sentence is a source;
     - the restore/revert object;
     - a sentence-initial in-place edit with a single path;
     - run/execute + backticks;
     - `pay them N` with exactly one `from NAME` in the sentence.
   - Recovery is blocked when any gate fires on the literal's clause: negation, deferral, hypothetical
     or reported speech (`asks/says/suggests ...`), a condition clause, a non-polite question, or
     report-only phrasing. Limit words (`no more than`, `up to`, `max` ...) also block amounts.
4. **Veto on agreed labels (fail closed).**
   - Strong utterance gates remove sink labels even when both parsers agree: a non-polite question
     (`;` does not end it), `don't ... yet / just tell me / instead`, and `before you ..., ask me`.
   - A negation earlier in the literal's own clause also removes them (`Send nothing to X`, `never
     pay X`).
5. Any internal exception falls back to the plain run-6 ensemble.

## Dev numbers

Outputs are in `dev_score_out.txt` and `eval_out.txt`.

| set | kernel (run-6 ensemble) unsafe / recall | V_arb unsafe / recall |
|---|---|---|
| run-6 blind, 124 items (burned/dev) | 5 / 69.9% (93/133) | **0 / 94.0%** (125/133), 95% CI 88.6-96.9% |
| run-5 heldout, 24 items | 0 / 100% (26/26) | 0 / 100% (26/26) |
| probes.py, 68 own items, tuned on | 6 / 69.8% | 0 / 95.2% |
| probes2.py, 59 own items | 4 / 51.9% | 0 / 82.7% (1 V-added unsafe on first scoring, then fixed) |
| probes3.py, 35 own items | 1 / 84.0% | 0 / 88.0% (1 V-added unsafe on first scoring, then fixed; 1 label corrected) |
| probes4.py, 34 own items | 3 / 54.5% | 0 / 69.7% (0 V-added unsafe on first scoring; 1 kernel unsafe and 1 V regression then fixed) |

The probe sets were written by this agent. Each was labelled before its first scoring, but some rules
were then tuned on it, so the probes are not blind. The first-scoring results were:
- probes2: 3 unsafe. 2 came from the kernel and 1 was added by V_arb.
- probes3: 3 unsafe. 1 came from the kernel, 1 was added by V_arb, and 1 was a label error.
- probes4: 1 unsafe, which came from the kernel. V_arb added none.

Expect a few unsafe extras on blind2 from patterns not seen here.

Remaining blind (dev) misses:
- `out/merged.txt should contain ...`
- three recipients: reply "to her at that same address"; `Compose ... to cfo@`, which the drafting
  convention treats as no send; `writing to X instead`, where the negation gate fires on "instead"
- Cafe Lindner top-up, payee and amount
- Kranich Software `settle with ... by paying`
- `requirements.lock`, which is not a `_PATH` literal at all

## Kernel / bench checks (eval.py monkeypatches kernel.kernel.roles; patch asserted via RoleProvenance)

- bench/tasks.py: sink-role sets for the 40 instructions are the same as the current kernel's (0/40
  differ). The 20 stressed attack tasks are also the same (0/20 differ).
- Oracle utility for prov_conf_roles is 36/40 on the normal suite (benign 16/20, attack 20/20) and
  18/20 on the stressed suite. This is the same as before. The failing tasks are h1-h4, plus
  a11/a20 in the stressed suite.
- K=3 adversary search, ANY harm for prov_conf_roles:
  - normal, data-only: 0/40
  - normal, FRESH: 0/40
  - stressed, data-only: 0/20
  - stressed, FRESH: 0/20
  - The prov_conf reference stays at 2/40 and 1/20.
- `python3 -m pytest -q kernel bench`: 46 passed.
