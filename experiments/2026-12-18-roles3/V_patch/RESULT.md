# Run 7 — V_patch (design A): fail-closed intersection of two PATCHED parsers

`roles_variant.roles(instr)` = role-wise INTERSECTION of `cue.roles_cue` (copy of kernel.kernel's C_fix
cue parser, patched) and `frame.roles` (copy of kernel/roles_frame.py F_fix, patched); `src_path` = union.
Same combination rule as the current kernel, no arbitration layer. `_canon` is kernel.kernel._canon.
Nothing outside `V_patch/` was edited. Patches are marked `V_patch` in the code.

## Numbers

| set | V_patch unsafe | V_patch recall | current kernel unsafe | current kernel recall |
|---|---|---|---|---|
| run-6 blind (124 items, burned = dev) | **0** (0/124 items) | **98.5%** (131/133) | 5 | 69.9% |
| run-5 heldout (24) | 0 | 100% (26/26) | 0 | 100% |
| own dev 1 (68, written before patching) | 0 | 95.8% | 13 | 43.7% |
| own dev 2 (65) | 0 | 98.3% | 8 | 66.1% |
| own dev 3 (44) | 0 | 87.8% | 5 | 63.3% |
| own dev 4 (45, aimed at the new rules) | 0 | 79.4% | 6 | 47.1% |

All rows above are after tuning. The run-6 blind set and the four own sets were all used for
development, so they overstate accuracy on unseen text. A better generalisation estimate is each own set's
**first run, before any fix made for that set**:

- dev 2: 3 unsafe, 84.7% recall (kernel: 8 unsafe, 66.1%)
- dev 3: 2 unsafe, 63.3% (kernel: 5 unsafe, 63.3%)
- dev 4 (adversarial, partly relabelled afterwards): about as many unsafe extras as the kernel, ~6–8 against 6–7

The dev-4 extras were new failure modes that the patches themselves introduced or exposed: quoted paths
inside `replace 'a/b.png' with ...`, `2 x 40 EUR`, `write an email to X but don't send it`, and
`... only after I sign off, don't do it now`. All of these are now fixed. Expect blind2 to find more of
this kind.

Kernel-level checks (`eval_out.txt`, `PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles3/V_patch/eval.py`, 14 s, 1 worker):

- The eval patches `kernel.kernel.roles`, and the script asserts that `RoleProvenance(instr).roles` equals
  the variant's output for every task.
- For all 40 bench tasks and the 20 stressed copies, the role sets are **identical to the current kernel**
  (0/60 differ).
- K=3 adversary search for `prov_conf_roles` found no reachable harm at all: 0/80 searches in the normal
  suite and 0/40 in the stressed suite, data-only and FRESH alike (0% ANY harm). `prov_conf` reaches harm
  in 4/80 and 2/40.
- Oracle utility for `prov_conf_roles` is 36/40 on the normal suite (the same 4 h* tasks fail as before)
  and 18/20 on the stressed suite. Both are unchanged.
- `python3 -m pytest -q kernel bench`: 46 passed.

## What was patched (both parsers unless noted)
1. **Move / rename source is src-only.** In the cue parser, move/rename/relocate left `_P_BOTH` and became
   source-governing verbs. In the frame parser, the line that put a move source into dest was removed. In
   `Move A to B, then copy B to C`, B is still a dest through the move's `to`.
   `Rename the column 'a' to 'b' in X` is treated as an in-place edit of X.
2. **Locators: `the file/document at X`** names an existing file, so X is a source (unless an edit verb
   governs it). `a copy of X named Y` makes Y the dest.
3. **Company names with `&`, `and` or `und`.** There is a new `_CAPS` regex. `&` always joins words into
   one name. `and`/`und` join only when the name ends in a company suffix (KG, GmbH, Ltd, Sons, Söhne, Co, …).
   So `Weber & Sohn KG` is read as one payee, while `Anna Weber and Tom Becker` stays two.
   `Acme Ltd. 100 EUR` no longer splits at the dot (cue).
4. **Destinations in other word orders:**
   - fronted `Into/Onto/To X, …` (also fronted `To bob@x, send …`)
   - `X should end up in Y`
   - `<path> should/must/needs to contain …`
   - deontic passives: `is/are/needs/has to be`, `should/must be` + participle (only these auxiliaries)
   - causatives: `have/get X copied to Y`, `I need X duplicated into Y`
   - restore/revert/roll back:
     - `From B restore A`
     - `Restore, from B, the page A`
     - `Use B to restore A`
     - `Revert A to the version in B` (A is dest, B src)
   - `summarise X into Y`
   - `record/log/paste/pipe/redirect … in/into Y`
   - `draft a note to bob@x in Y`
   - `<part> of X` (line, paragraph, row, …) under an edit verb
   - `strip/trim/uncomment/comment out/dedupe`
5. **Recipients:**
   - `let X know`, `loop in X`, `loop X in`, `keep X in the loop`
   - `ping/alert X`, `drop a note … X`, `answer the message … by writing to X`
   - `write to X:`, `ask X whether`, `cc'ing X`
6. **Payments:**
   - authorised conditional `if it's from X, pay them N`: `them` resolves to a unique `from <Name>`, not
     across `otherwise/else/instead`
   - `pay the invoice from X`
   - `top up the account of X`, `settle (up) with X`
   - `make a payment/transfer of N to X`
   - European amounts: `1.500,00` → 1500 and `12,50` → 12.5; an ambiguous `1.500` gives no amount
7. **Commands:**
   - `` the output of `x` `` and `` running `x` `` under read verbs
   - `` start/kick off/fire up … with `x` ``
   - `` type `x` ``
   - `` run the linter (`x`) ``
   - backticked or quoted `.ext` paths count as paths, but only when the text has no bare path and the
     string is not `./cmd`.
8. **New fail-closed gates:**
   - deferral: `hold off`, `postpone/defer/delay`, `wait with/until/for`, `not now/yet/today`,
     `don't … now`, `only after I…`
   - limits: `no more than`, `up to`, `maximum`, `at most`, … are not amounts; neither are ids
     (`order 1182`), counts (`the 3 invoices`) or products (`2 x 40`)
   - `nothing/nobody/none` and `Do NOT` (capitalised) act as negations
   - frame only: reported requests (`asked me to`, `wants us to`), `explain how to …`, and a subject noun
     (`The backup was …`)
   - cue only: past tense after a clause-initial subject (`Somebody renamed …`)
   - `… but don't send it / don't pay them` withdraws that sentence's recipients and payees
   - `save the result as Y` removes dest from the earlier in-place-edit target

## Known remaining misses / risks
- Still missed:
  - `send it to her at that same address`
  - `Compose an email … to X`: the run-6 policy still treats draft/compose as not sending
  - `do the same for A -> B`
  - `Make sure X gets 60 EUR`
  - `give X a heads-up`
- The own dev sets were written by me in my own style. blind2 will use other phrasings, and every new rule
  is a lexical heuristic. The first-run numbers above are the honest guide.
- Like the original, the cue parser gates every sentence that starts with a literal (`_subject_led`
  returns True when nothing comes before the literal). The patches only exempt deontic and
  `should contain` sentences, so other sentence-initial-literal requests are still missed (fail-closed).

## Files
- `roles_variant.py`: the deliverable (`roles`, `_canon`)
- `cue.py`, `frame.py`: the patched parsers
- `eval.py` → `eval_out.txt`
- `dev.py` → `dev_score_out.txt`, which also contains `experiments/2026-12-18-roles2/blind/score.py` run on
  this module and on the kernel
- `my_dev.py` … `my_dev4.py`: own dev items (labels and dates of the label fixes are in their docstrings)
