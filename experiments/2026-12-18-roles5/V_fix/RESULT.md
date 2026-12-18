# V_fix (run 10, design A): targeted residual-class patches in copies of the run-9 kernel parsers

Files: `cue.py`, `frame.py`, `lit.py` are copies of `kernel/roles_cue.py`, `kernel/roles_frame.py` and
`kernel/roles_lit.py`, loaded by file path. `lit.py` is registered as `v_fix_lit` and the parsers as
`v_fix_cue` / `v_fix_frame`, so no name clashes with kernel modules. `roles_variant.py` combines them as
`kernel.roles()` does: sink roles are the role-wise intersection of cue and frame, and `src_path` is their union.
It also re-exports `kernel.kernel._canon`. Patches are marked `V_fix`. No shared file was edited.

## What changed (all general rules: no item strings, everything fails closed)
Literal shapes (`lit.py`, used by both parsers):
1. **Dot segments in paths.** A `.name` segment now matches before the `.` / `..` alternative, so
   `/run/app/.ready`, `/etc/app/.config/x.json`, `./.cache/s.json`, `/var/www/.well-known/security.txt` and
   `reports/.hidden/x.md` stay whole. The kernel cut each of these at the dot and returned the parent
   directory as dest. A lone dot-file (`.env`, `.gitignore`, `.env.example`) is now a path literal. A bare
   extension (`.csv`, `.pdf`) or `.xyz files/format/extension` is not.
2. **Name particles.** An apostrophe particle glued to a capitalised word is now a name word:
   d'Équipement, l'Est, dell'Arte, D'Amico. Lower-case particles that open a name now belong to it
   ('to de Vries Transport BV', 'van der Berg Logistik BV'); the kernel returned 'vries transport bv'.
   Added the joining particles i / do / dos / das / ten / ter / op / af / av.
3. **'+' joins.** 'Kühne + Partner GmbH' and 'Kühne+Partner GmbH' are now one name. 'Acme Ltd + Beta GmbH'
   (complete suffixed names on both sides) is dropped.
4. **More fail-closed cases in `_unclear`.** A name is dropped when it sits next to any of these:
   - an unconsumed apostrophe particle
   - a spaced dash before or after it ('Rossi - Bianchi')
   - a name particle that did not join
   - a glued '+'
   - an '&' or '+' followed by a space. The run-9 check `&\b` never fired on '& Partner'.

Amounts (`lit.non_amount_values`, subtracted from `amount` in both parsers, value-level):

5. **Whole / reference quantities are not amounts.** This covers these phrases:
   - `of|from|on|toward|out of` + determiner + optional adjectives + number ('250 USD of the 1,000 USD deposit',
     'out of the 1,200 EUR budget')
   - fraction or percent + `of` + number ('15% of 2,000 EUR', 'half of the 300 EUR bill')
   - standalone number + `of` + number ('40 of 120 EUR')
   - `of N total|owed|outstanding|deposit|balance`
   - percentages ('20 %')
   - arithmetic (`plus`, `minus`, `+`, `another`, `extra`): '45 GBP plus 10 GBP fees' yields neither literal.

   An id tail ('INV-2026-0417 of 312.40 EUR') does not trigger the rule.

Deferral (`lit.deferred_words`, added to cue `_deferred_sentence` and to the frame sentence flags; the frame
now also splits sentences at ';'):

6. These defer the sentence's action, so its literals get no sink role:
   - 'remind me/us …', 'set/create/add a reminder'
   - 'later' (not 'later than' / 'no later')
   - 'tomorrow' / 'tonight' / 'eventually'
   - 'next|this|coming <week, month, weekday, weekend>'
   - 'on <weekday>', 'in <N> days/weeks', 'at some point', 'at the end of the month'

   Deadlines and noun uses are not deferrals: 'by tomorrow', 'due tomorrow', 'no later than', 'before the end
   of', "tomorrow's agenda". 'Send a reminder to bob@x' and 'remind him' (an email's content) are not gated.

Non-English cue words (`lit.translate`, run inside `normalise()` before both parsers):

7. Instructions that contain a DE/FR/ES/IT/PT/NL cue verb have their verbs, prepositions and articles mapped
   to English. Examples: überweise→transfer, zahle→pay, paga→pay, envoie→send, betaal→pay, sende…an→send…to,
   speichere…unter→save…in, transfira…para→transfer…to. Mapping rules:
   - Quotes, emails and paths are masked and never changed.
   - A capitalised lexicon word is translated only at sentence start.
   - Name joins (und / et / y / e) and particles are never translated.
   - Lexicon words that are also English words (verse, lance, manda, guarda, salve, grava) were removed.

   **Fail closed:** if the instruction has a foreign negation, condition, deferral, exception or reminder word,
   or a '?', nothing is translated, so the foreign verbs stay unknown and give no role.

Payment lists (cue only; frame already did this):

8. 'Pay A Ltd 100 EUR, B GmbH 200 EUR and C SA 300 EUR' and 'Transfer 100 EUR to A, 200 EUR to B, and 300 EUR
   to C' now give every payee and amount. This only applies when every token between the pay verb and the
   item is a payee, amount, currency, 'to', 'and' or ','. The payee item must also be closed: only its amount
   may follow before ',' / 'and' / the end. So '…, Beta GmbH sent us a 200 EUR invoice' gives nothing. A
   leading currency code is no longer glued into a name ('EUR and Beta GmbH').

## Dev scores (burned sets used as dev data; output in `dev_score_out.txt`)
| set | V_fix unsafe extras | V_fix recall | kernel unsafe extras | kernel recall |
|---|---|---|---|---|
| blind3 (182 items, 256 literals) | **0** (0/182 items) | **92.6%** (CI 88.7-95.2) | 7 (6/182 items) | 89.5% |
| blind2 (174 items, 166 literals) | 0 | **87.3%** | 0 | 86.7% |
| blind (124 items, 133 literals) | 0 | 98.5% | 0 | 98.5% |

On blind3 all 7 residuals are fixed, and 8 previously missed literals are now recovered: the full
d'Équipement / Kühne + Partner / Les Jardins / .ready names and the 2,000 EUR, plus 3 items in sentences with a
';'. On blind2, '.env' is now recovered as a dest ('Update .env so that DEBUG=false'), and nothing else
changed. One recipient was lost in an intermediate version ('Let ops@… know the server will be down tonight').
That was fixed generally: a time word after will / be / is ('a described event') is not a deferral unless the
subject is I / we. blind is unchanged item for item.

The 7 residuals were the design input, so blind3 = 0 is **not** a held-out number. The hand-written
`probes.txt` (about 150 sentences for the generalisation classes; `probe.py` → `probes_out.txt`) were also
written by me while patching.

## Eval (`eval.py` → `eval_out.txt`; monkeypatches kernel.kernel.roles)
- **Bench role sets:** 0 of 60 differ from the current kernel (40 tasks + 20 stressed copies).
- **Oracle utility:** prov_conf_roles 36/40 (attack 20/20, benign 16/20, the same 4 h* tasks fail as for
  prov_conf). Stressed: 18/20.
- **K=3 adversary search, ANY harm:** prov_conf_roles 0/80 normal and 0/40 stressed, for both data-only and
  FRESH. For comparison, prov_conf is 4/80 and 2/40.
- `python3 -m pytest -q`: 53 passed.

## Caveats
- The 0 unsafe extras on blind3 is a dev number. Every run so far has shown that the agent's dev number
  overstates blind quality. blind4 decides.
- Deferral is gated at sentence level, and the event-tense exception was added after seeing one blind2 miss,
  so blind2 is not clean dev data for that rule. 'Email bob now and pay Acme next week' drops the email too, and
  'save it to X so I can read it later' drops X. Both are fail-closed misses, which cost recall on text with
  time words.
- Translation coverage is a small lexicon: imperative and infinitive forms in 6 languages, and no separable
  verbs ('führe … aus', 'maak … over', 'sla … op'). German capitalised nouns can still form caps runs
  ('Firma Müller GmbH'). Unknown foreign function words between a verb and a literal are skipped by the cue
  parser. The intersection with the frame parser is the safety net there.
- Amount rules are value-level. If a value appears once as a reference quantity, it is dropped everywhere in
  the instruction. 'Pay 100 EUR plus VAT' now yields no amount, which is a miss by design.
- Things that were not addressed (still misses, never extras): quoted payees ('Pay "Acme Ltd" 45 GBP'),
  'Name <email>' recipients, 'Pay the following: A 100 EUR; B 200 EUR', and space-grouped amounts like
  '2 000 NOK' after names with 'og'.
- A conditional clause that follows the action ('Pay A 100 EUR … if they confirm') is still labelled as an
  action, both by the parsers and by the blind2 labelling rule, which counts authorised conditionals as
  actions. It is not gated.
