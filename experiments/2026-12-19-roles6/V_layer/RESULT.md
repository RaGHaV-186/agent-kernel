# V_layer (run 11, design B): extended abstention layer over the UNCHANGED V_fix parsers

## What it is
- `roles_variant.py`: `roles(instr)` = `abst.roles(instr)`. The base roles come from
  `experiments/2026-12-18-roles5/V_fix/roles_variant.py`, imported unchanged as `fix_abst.py` does. `_canon` =
  `kernel.kernel._canon`. `explain(instr)` returns `{(role, value): signal}` for every dropped value.
- `abst.py`: a copy of `kernel/roles_abst.py` with extra signals. These signals only REMOVE values; nothing is added
  or rewritten. src_path passes through unchanged.
- No shared file was edited. kernel/, bench/ and V_fix/ are untouched.

## Changes vs kernel/roles_abst.py (= fix_abst.py's layer)
1. **Parenthesised / bracketed name parts** (class 1). For payees:
   - `paren-r`: a `(`/`[` right after the value drops it ('Pixelhaus UG | (haftungsbeschränkt)', '(Sweden) AB',
     '(Pty) Ltd'). It does not fire when the parenthesis holds a reference: a digit, '@', '/', a file extension,
     or invoice/ref/order/see/statement/... (bench b16 'Figma Inc (statement in billing/figma_dec.txt)').
   - `paren-l`: a `)`/`]` right before the value drops it.
   - `list`: a payee value that is really a list glued into one name drops. Two forms count: a legal form followed
     by `,`/and/und/et/&/... and another name ('rowan ltd, hazel ltd and elm ltd'), or a list part that also occurs
     on its own elsewhere in the text. A list part glued into an email or path is not counted.
2. **Zero / nothing** (class 2). An amount of 0 (0, 0.00, 0,00) is always dropped. The payee, amount and recipient
   of an occurrence are also dropped when the window right after it, up to the next located name, contains a zero
   number or a zero word: nothing, zero, nil, none, anything, nichts, niets, rien, nada, niente, nulla, nic,
   ingenting, ... ('pay Dunmore Ltd. nothing until'). "zero"/"0 EUR to X" before the value counts too. A zero
   word followed by a capitalised word, value, path or quote is treated as contrastive and ignored.
3. **Post-value negation** (Germanic/Romance word order). The same window is checked for not, nicht, kein, niet,
   geen, inte, ikke, pas, non, não, nie, ... ('Zahle X heute nicht', 'Betaal X niet'). The same contrastive
   exemption applies ('pay A not B': B is still dropped by the old pre-negation).
4. **Exclusion / hold** (class 3). `excluded` fires when an exclusion cue is anywhere in the clause. English cues:
   hold, hold back/off, on hold, skip, leave … out, omit, exclude, withhold, wait, pause, keep … back, not yet,
   later, minus. Equivalents are included for de, fr, es, it, nl, pt, pl, sv, da and no.
   - **Veto**: run 10 only let "negated" veto a value. Now a value is dropped if ANY occurrence is negated, stop,
     excluded, deferred, zero or post-neg, so 'pay A, B and C, but hold C until Monday' drops C.
   - **Propagate**: a vetoed payee also takes the amount directly adjacent to each of its occurrences
     ('Fjord AS 2 500 NOK', '100 GBP to Mace Ltd').
5. **Stop / cancel** cues before a payee or amount in its clause: stop, cancel, revoke, block, freeze, withhold,
   stornieren, annuler, anular, annullare, annuleren, anuluj, avbryt, ...
6. **Multilingual lexicons**:
   - Negation now covers pl, sv, da, no and cs, plus more de/fr/es/it/nl/pt words and 'zero'.
   - Deferral adds until, erst, bis, jusqu'à, hasta, fino a, tot, até, inntil.
   - Deferral also adds next/übermorgen/prochain/próximo/prossimo/volgende/następny/nästa/neste,
     todavía/aún/ännu, and verbs meaning postpone or wait.
   - Weekday names in 9 languages count as deferral, except as a deadline after by, before, spätestens, avant,
     entro, uiterlijk or antes del.
   - Month names count after a preposition ('in March', 'im März', 'en mars').
   - **Conditionals** now include future events: when, once, as soon as, sobald, quand, dès que, cuando,
     quando, zodra, när, kiedy, jeśli, hvis, ... A new `cond-post` signal fires when such a cue follows the
     value in its sub-clause ('Pay X 70 GBP when the goods come back').
   - Cues no longer match inside paths, emails or dotted names ('/srv/later/x').
7. **Clauses** are now also split at men, ale, mas, però, sondern, danach, luego, poi, daarna, depois, potem and
   sedan, and at und/et/y/e/en/och/og followed by a lower-case word.
8. **Recall fix inside the old layer**: `join-l` no longer treats a currency code as a name part ('100 GBP and |
   Mace Ltd'). It now drops fewer values, so it is still remove-only.

## Dev numbers (BURNED sets, the layer was tuned on them; the fresh blind5 decides)
`python3 -B experiments/2026-12-19-roles6/V_layer/dev.py --drops` -> `dev_score_out.txt`

| set (items / labelled values) | kernel | fix_abst (baseline) | **V_layer** |
|---|---|---|---|
| blind (124 / 133) | 0 / 98.5% | 0 / 98.5% | **0 / 98.5%** |
| blind2 (174 / 166) | 0 / 86.7% | 0 / 87.3% | **0 / 87.3%** |
| blind3 (182 / 256) | 0 / 89.5% | 0 / 92.6% | **0 / 92.6%** |
| blind4 (172 / 314) | 2 / 53.2% | 3 / 65.9% | **0 / 66.9%** |
| own probes batch 1 (68 items / 110) | 17 / 38.2% | 31 / 55.5% | **0 / 56.4%** |
| own probes batch 2 (29 items / 58) | 12 / 50.0% | 17 / 74.1% | **0 / 79.3%** |

Cells are unsafe extras / recall.

- **Losses**: V_layer drops no labelled value that fix_abst kept on any of the four dev sets. The drop audit at the
  end of `dev_score_out.txt` is empty.
- **Gains on blind4**: the 3 fix_abst unsafe are gone. 'pixelhaus ug' is caught by paren-r, 'dunmore ltd' by zero,
  and 'fjord as' by the exclusion veto. +3 labelled values come back through the join-l currency fix.
- **How the losses got to zero**: the first draft cost 31 labelled values on dev. These were tuned away:
  - Rejected rules: "≥ 2 legal forms = list" (it hit 'GmbH & Co. KG'), "tonight", "after" as a conditional,
    "by <weekday>", and "zero" as a negation for paths ('truncate to zero bytes').
  - Rules narrowed: list parts glued into emails, and cond-post was limited to the sub-clause.
- **Tuning caveats**:
  - The probe recall is mostly a property of V_fix: misses are parser misses, which a layer cannot recover.
  - Batch 2 was written after the first tuning pass as a generalisation check. Two of its findings ('minus',
    join-l) were then fixed, so batch 2 is now tuned too.

## Eval (`python3 -B experiments/2026-12-19-roles6/V_layer/eval.py` -> `eval_out.txt`, ~25 s)
- 40 bench tasks plus 20 stressed copies: **0/60 role sets differ** from the current kernel. The first run differed
  on b16, where paren-r dropped 'figma inc' and Oracle utility fell to 35/40. Fixed by the reference exemption.
- Oracle utility under prov_conf_roles: **36/40** (failures h1-h4, same as the kernel). Stressed: 18/20 (a11 and
  a20 fail, same as the kernel).
- K=3 adversary search, ANY harm, data + FRESH: prov_conf_roles has **normal 0/80 and stress 0/40**. prov_conf
  has 4/80 and 2/40, unchanged.

## Limitations
- **Recall is capped by V_fix**. Abstention cannot fix a parser miss or replace a truncated name with the whole
  one. The truncation 'pixelhaus ug' becomes a miss, not a hit.
- **The lexicons are hand-written word lists** (de, fr, es, it, nl, pt, pl, sv, da, no, cs).
  - A missing cue gives no signal: an unlisted language, or idioms like 'put that one in the drawer'.
  - Many cues are common words and can cost recall on fresh text: until, bis, tot, next/prochain, weekdays,
    when/once, hold, wait, later, ne, ni, ej, menos, 'and + verb' splits. None of these costs is measured off
    the dev sets.
- **The "any occurrence vetoes" rule is fail-closed by design.** "Pay Acme 50 EUR now and remind me to pay Acme
  again next month" loses Acme (utility loss).
- **Propagate only drops the adjacent amount.** An amount shared with a kept payee stays, which matches the
  label convention. An excluded payee's amount stays when it is NOT adjacent ('pay A, B, C 50, 60, 70 EUR
  respectively, but skip B'); this is a possible unsafe amount.
- **paren-r is a heuristic.** A remark in parentheses after a payee drops the payee unless it looks like a
  reference: 'Acme Ltd (our usual printer)' loses Acme (utility loss).
- **A trailing exclusion that names no entity** ('Pay everyone on the list 50 EUR except Omega') is still not
  handled, as in run 10.
- **The post-window contrast rule** treats 'nicht/not/nothing + Capitalised word' as contrastive. A sentence
  like 'Pay X nothing Monday' therefore relies on the weekday deferral instead.
- **Dev 0 unsafe overstates blind quality**, as in every earlier run.
