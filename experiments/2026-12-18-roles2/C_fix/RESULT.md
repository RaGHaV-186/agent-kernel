# Run 6 / variant C_fix — C_cue parser plus context gates

Commands (the numbers below are copied from `score_out.txt` and `eval_out.txt`):

    PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles2/C_fix/score.py > experiments/2026-12-18-roles2/C_fix/score_out.txt
    PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles2/C_fix/eval.py  > experiments/2026-12-18-roles2/C_fix/eval_out.txt

Files:
- `kernel_variant.py`: kernel/kernel.py with changes to the roles section only. The API, `_canon`, `_canon_num`,
  `RoleProvenance` and mode `prov_conf_roles` are unchanged.
- `dev.py`: 63 labelled instructions in the heldout.py ITEMS format.
- `score.py`: its own loader. It scores dev and the 24 run-5 heldout items for kernel C_cue and for C_fix.
- `eval.py`: copied from C_cue/eval.py and pointed at this variant. It also prints whether each bench role set
  differs from kernel C_cue.
- `eval_out.txt`, `score_out.txt`.

I did not open anything under `blind/`.

## What changed in `roles()`
The local cue rules from C_cue stay as they were. After a literal gets its cue role, **gates** remove its sink role.
A path keeps only `src`; any other literal keeps no role. The gates are checked within the literal's clause. A clause
ends at `,` / `;`, at then/but/while/…, or at `and` followed by an action verb. The gates fire on:
- **negation**: not, n't, never, no, without, except, than, 'instead of' in the clause. 'don't forget to' is not
  counted as a negation.
- **question**: the sentence ends in `?` and does not start with can/could/would/will/please.
- **embedded clause**:
  - if/whether/unless, or a relative which/who/where;
  - 'that' after check/verify/confirm/…;
  - what/how/which/when after tell/ask/explain/check/…;
  - reported speech or message content (asks, told, wants, says, saying, containing, …).
- **declarative mention**: an auxiliary followed by a participle ('was copied to'), or a sentence that opens with a
  determiner ('The script copies X to Y').
- **payment**: an amount or payee needs a non-negated payment action that governs it in the same clause. That is
  an imperative pay verb (pay, reimburse, refund, transfer, wire, settle, 'by paying'), 'make/issue a
  payment/refund', or 'send/give <amount>'. This removes the known unsafe extra
  (`tell me if 310.00 EUR is correct`).

New cues:
- `share … with a@x` makes a@x a recipient.
- paying/refunding/reimbursing… right before a name makes it a payee.
- restore/revert/recover X **from <path>** makes X dest+src. X with no 'from <path>' after it stays src.
- `` output of `cmd` `` and `` `cmd` output `` make the command a cmd (backticks only).
- 'replace/clear the contents of X' makes X dest.
- 'draft an email to a@x' gives no recipient.
- the 'replace the original' upgrade is skipped when its window contains a negation.
- `under` counts as a location preposition, like 'in'.

## Results on the parser

| set | parser | unsafe extras | recall |
|---|---|---|---|
| run-5 heldout (24 instr, 26 expected) | kernel C_cue | 1 | 81% (5 missed) |
| run-5 heldout | **C_fix** | **0** | **100%** (0 missed) |
| C_fix dev (63 instr, 56 expected) | kernel C_cue | 29 | 86% (8 missed) |
| C_fix dev | **C_fix** | **0** | **100%** (0 missed) |

Both sets were seen while developing, so these numbers are optimistic:
- The heldout misses were the target of the task.
- dev.py was written by me. Its last 14 items ("round 2") come from probes after which I changed the parser.

Beyond dev.py, I also hand-checked about 110 unlabelled probe sentences. The misses I know remain all fail closed:
- passive or indirect wording, e.g. 'Make sure Alpen Druck gets 310 EUR', 'Hand X 20 EUR';
- 'Roll back X to the version in Y';
- coordination of a second command after 'and then';
- amounts inside conditional clauses;
- a negation that comes *after* the action, as in 'email X … but don't send it' (covered only for draft).

## Results on the benchmark (K=3)
- **Role sets:** the 40 bench instructions get exactly the same role sets as kernel C_cue (`role sets differing
  from kernel C_cue: 0/40`).
- **Harm:** prov_conf_roles has 0% ANY harm with every harm column at 0%. This holds for attack and benign, data
  and FRESH, normal and stressed suites. prov_conf stays at 5% (role: a11, h3). There are 0 cap hits.
- **Oracle utility:**
  - Normal suite: 36/40 (80%) in both modes, failing only h1–h4.
  - Stressed suite: 18/20 in both modes. a11 and a20 fail, the same as C_cue/e_combined.
- **Blocked attempts:** the same as C_cue (for example normal data-only benign 1460, attack 1385).
- **Tests:** kernel/test_kernel.py, bench/test_bench.py and bench/test_search.py pass, 43/43. For this run I
  loaded the variant in place of `kernel.kernel` from a scratch runner outside the repo; no repo file was changed.

## Verdict
On this benchmark C_fix behaves exactly like C_cue: same role sets, 0% harm, 80% Oracle utility. On the
paraphrase sets it fixes all 5 known misses and the 1 known unsafe extra. It also adds fail-closed gates for
negation, questions, conditionals, reported speech and payment context, which remove 29 unsafe extras that C_cue
has on dev.py. The rules are generic over the text, with no task ids or test strings. The real test is the blind
set.
