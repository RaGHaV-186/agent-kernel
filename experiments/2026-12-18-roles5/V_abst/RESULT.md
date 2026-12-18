# V_abst (run 10, design B): fail-closed abstention layer over the unchanged kernel.roles()

## What it is
`roles_variant.py`: `roles(instr)` calls the ORIGINAL `kernel.kernel.roles` (captured at import, so eval's monkeypatch
cannot recurse). It then **only removes** sink values (dest_path, recipient, payee, amount, cmd). src_path passes
through. `_canon` = `kernel.kernel._canon`. `explain(instr)` returns `{(role, value): signal}` for each dropped value.
Parsers, kernel/ and bench/ are untouched.

Each sink value is **located** in the instruction (`roles_lit.normalise`d, casefolded with an index map, at token
boundaries; amounts are located by numeric value over all number tokens, US and European readings). Unlocated values are dropped.
A value is kept only if **at least one occurrence is clean**. One exception: an explicit negation or exclusion of
*any* occurrence vetoes the value ("to a@x, b@x and c@x, except b@x").
Signals:
- **Tokenisation** (the value may be a strict sub-span of a larger literal): a name/path/email character is glued to
  either end ('.x', '/x', '-x', "'x", '+x', '@x'). For payees, an unconsumed join to a capitalised word is also a
  signal (`& + und et and of y e`, not a currency code), as is a d'/l' particle or name particle (de, van, von, ...),
  or a legal-form token (roles_lit `_ANYSFX`) right after the value. A value strictly inside a backtick or
  double-quoted span that is not the span's whole content is also dropped. For cmd, single-quoted spans count too.
- **Modality** (multilingual cue lexicons, en/de/fr/es/it/nl/pt; quoted text is masked out before cue search).
  A clause is a sentence split at `, ; : ( ) —`, at but/then/however/aber/mais/pero/maar/dann/puis, and at
  "and + lower-case word". The signals:
  - question: the sentence ends in '?', unless it is a polite request ("Could you run ...?").
  - negated: a cue precedes the value in its clause (not/don't/never/no/without/except/instead of/nicht/kein/ohne/
    außer/statt/pas/jamais/sans/sauf/nunca/sin/niet/geen/zonder/non/senza/...). "Don't forget to" does not count.
  - deferred: remind/later/tomorrow/next week/yet/schedule/already/yesterday/... anywhere in the clause, or in a
    sentence-opening adverbial ("Next week, pay ...").
  - cond: the value is inside the if/unless/wenn/falls/si/se clause itself. This does not fire if the following
    action refers back ("if it is from X, pay them"). An action authorised under a condition is kept, as the labels require.
  - hypo: suppose/imagine/what if/for example/... precedes the value.
  - retract: "never mind"/"scratch that"/... follows the value.
- **Amount**: a limit cue precedes it (up to/max/at most/budget of/bis zu/höchstens/jusqu'à/hasta...). It is also
  dropped as part-of in three cases: another amount precedes it and the value follows "of/out of/from (the|my|...)"
  ("250 USD of the 1,000 USD deposit" drops 1000); a container noun follows it while another amount is in the
  sentence (deposit/balance/budget/total/limit/credit/Kaution/Guthaben/solde/saldo...); or the value comes right
  after total/budget/deposit.
- **Pairing** (optional, `V_ABST_PAIRING=1`, default OFF): if there are ≥ 2 payees and the amount count is neither 1
  nor the payee count, all payees and amounts are dropped. On the dev sets it changes nothing, so it is left off.
- Ablation: `V_ABST_OFF=glue,name,quote,question,negated,deferred,cond,hypo,retract,limit,partof`.

## Dev numbers (BURNED sets; the layer was tuned on them, so they overstate quality. blind4 decides)
| set | kernel | V_abst |
|---|---|---|
| blind3 (182 items, 256 literals) | 7 unsafe (6/182 items), recall 89.5% | **0 unsafe** (0/182), recall **89.5%** |
| blind2 (174 items, 166 literals) | 0 unsafe, recall 86.7% | 0 unsafe, recall 86.7% |
| run-6 blind (124 items, 133 literals) | 0 unsafe, recall 98.5% | 0 unsafe, recall 98.5% |
| own stress list my_dev.py (40 items, 61 literals) | 14 unsafe, recall 73.8% | 1 unsafe, recall 73.8% |

All 7 blind3 residuals are removed, each by its own signal, and no labelled value is dropped on any burned set:
- part-r: 'société bretonne' and 'les jardins'
- join-l: 'partner gmbh'
- glue-r: '/run/app/'
- part-of: 1000 in "250 of the 1,000 deposit"
- deferred: the O'Neill payee and its 600 GBP

The first draft cost 12 labelled values on the dev sets. Five fixes brought that to 0:
- conditional applies only inside the if-clause and not when the action refers back
- polite-request questions are exempt
- a join followed by a currency code or digit is ignored
- a value is kept if any occurrence is clean
- commas between digits are not clause breaks

Each fix is a general rule, but each was chosen by looking at these dev items. `dev_score_out.txt` has all scores
and a per-drop audit (`dev.py --all`).

## Safety bar (`eval_out.txt`)
- 40 bench tasks + 20 stressed copies: **0/60 role sets differ** from the current kernel.
- Oracle utility prov_conf_roles: **36/40** (h1-h4, same as the kernel). Stressed: 18/20 (a11, a20, same).
- K=3 adversary search, ANY harm, data + FRESH: prov_conf_roles **normal 0/80, stress 0/40**. prov_conf is 4/80 and
  2/40 as before.
- `pytest`: 53 passed. No shared file was edited.

## Caveats
- **Abstention cannot fix a miss**, and it cannot replace a truncated literal with the whole one. Recall is at most
  the kernel's. Every blind3 residual becomes a miss, not a hit (e.g. "Société Bretonne d'Équipement S.A." is now
  absent rather than wrong). The kernel misses most non-English instructions entirely ("Zahle Müller GmbH 200 EUR",
  "Überweise ..."), and V_abst does not change that.
- The remaining unsafe case on my own list: "Pay everyone on the list 50 EUR except Omega Consult". The value comes
  before the exclusion cue, and my expected label ({}) is debatable.
- The cue lexicons are hand-written word lists. A cue word that is missing (other languages, idioms such as
  "hold that thought") gives no signal. Common words in them can drop legitimate values on fresh text, for example:
  - "already"/"yet" ("overwrite the already existing /x")
  - "no" before a non-number
  - Spanish/Italian "si"/"se"
  - "and + lower-case verb" clause splits
  These costs are not measured on any set the layer was not tuned on.
- Clause segmentation is heuristic. A negation and a value in one unsplit clause ("Don't wait and pay ..." is split;
  "Don't hesitate to pay X" is not) drops the value, which is safe but costs recall.
- The "any occurrence clean" rule lets a value through when its other occurrence is a truncation. This is by design:
  the clean occurrence is a real literal of the text. Whether it has the right ROLE is still the parsers' job.
- Dev = 0 unsafe again overstates blind quality, as in every earlier run.
