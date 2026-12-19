# V_parse (run 11, design A): parser-level fixes over the V_fix parsers, with the kernel abstention layer on top

## Files
- `cue.py`, `frame.py`, `lit.py` are copies of `experiments/2026-12-18-roles5/V_fix/`.
  - Their private module names are `v_parse_lit`, `v_parse_cue` and `v_parse_frame`.
  - Patches are marked `V_parse`.
- `roles_variant.py` builds `base_roles` as cue ∩ frame per role, with `src_path` taken as the union.
  - `roles()` is a private copy of `kernel/roles_abst.py`, loaded by path exactly as `../fix_abst.py` does, with `_KK.roles_base = base_roles`.
  - The layer copy itself is not modified.
  - It exports `roles` and `_canon` (= `kernel.kernel._canon`).
- `probes.py` holds 223 hand-written probe literals in 7 groups; output is in `probes_out.txt`.
- `eval.py` produces `eval_out.txt`.
- `dev_score_out.txt` holds the scores on blind, blind2, blind3 and blind4, plus the blind4 per-category breakdown.

## What changed (general rules, fail closed)
1. **Parenthesised name parts** (`lit._paren_ext`, applied to every name run). A `(...)` right after a run (also after `S.r.l.`) is handled in one of three ways:
   - **Part of the name.** This applies when the content is a legal-form or name part: haftungsbeschränkt, i.G., Pty, Inh. …, or 1-4 capitalised words with no digits. The name then runs through the `)` and any trailing legal suffixes, so `Orbis Tech (Pty) Ltd` stays whole.
   - **Ignored as an annotation.** This applies when the content is digits / ref / see / our / for …, or two or more lower-case words.
   - **Dropped.** Anything else gives no literal. A capitalised word after `)` that is not a suffix (`Studio (Nord) Lumen GmbH`) also gives no literal.

   The result is that "Pixelhaus UG (haftungsbeschränkt)" comes out as the whole literal or nothing, never `pixelhaus ug`.
2. **'and' between complete names** (`lit._split_and`). A run is split at ` and ` when its left side already ends in a legal suffix or is a currency code:
   - `Alder Ltd and Birch GmbH` was one bogus payee `alder ltd and birch gmbh` (an unsafe value). It is now two names.
   - `EUR and Cedar SA` now yields `Cedar SA`.
3. **Zero amounts and exclusions** (`lit.excluded_spans` / `excluded_values` / `drop_excluded`). Both parsers call these at the end. Literals in the spans below lose every sink role, and the check is value-level: a literal excluded once is excluded everywhere in the instruction.
   - **Zero amounts.** A clause with a pay verb and a zero amount is covered: 0 / 0.00, nothing, zero, nil, nichts, rien, nada, niente, niets, inget, nic, "no money", "not a cent", or "anything" after a negation. "nothing else/more" does not count. Clause ends are `. `+capital, `;`, `:`, a dash, `, but`, `, (and) <pay verb>` and `then`.
   - **Exclusion openers.** These cover the text up to the clause end: except, excluding, apart/aside from, other than, skip, leave out, omit, without, hold [off/back] + name/payment, postpone, defer, delay, wait with, instead of, rather than. The same applies to foreign forms: außer, ausgenommen, sauf, excepto, salvo, tranne, behalve, förutom, utom, undtagen, oprócz, exceto, …
   - **Short negators.** not, no, nor, nicht, pas, non, niet, inte, ikke, nie, não cover the next ≤ 7 words up to punctuation.
   - **Postfix markers.** For "X stays on hold", "X excluded", "X skipped", "X can wait", the marker covers the list item before it.
   - **Amounts of an excluded name.** A list item's amount ("Fjord AS 300 EUR", "300 EUR to Fjord AS") is excluded together with the name.
   - **Amount 0** is never an amount.
4. **Non-English lexicon** (`lit.translate`, generalised from V_fix):
   - **More verbs.** More DE / FR / ES / IT / PT / NL verbs, including Italian and Spanish forms with the pronoun attached (salvalo, invialo, guárdalo). New languages: PL (zapłać, przelej, wyślij, zapisz, uruchom …), SV (betala, överför, skicka, spara, kör …) and DA/NO (betal, overfør, gem, lagre, kør …).
   - **Verbs whose particle comes later in the sentence.** "Führe X aus", "Maak X over aan", "Sla X op als", "Voer X uit", "Leite X weiter" and "Lege X ab" are translated only when the particle appears later in the same sentence, and the particle is then removed.
   - **Context-gated verbs.** manda and guarda are translated only before an article or a literal. guarda counts only before Spanish articles.
   - **Coordinators.** und, et, y, e, en, och, og, i become 'and' only when a verb follows. Name joins stay untouched.
   - **Words that depend on what follows.** 'als', 'i' and 'w' are translated only when a literal follows. Added: til, till, do, firmie, ao, em, como, comme, som, then-words (poi, puis, dann, luego, …) and currency codes (SEK, NOK, DKK, PLN, JPY, MXN, …) in both parsers.
   - **Dotted thousands.** In a translated text '1.100 euro' becomes 1100 and '3.000 EUR' becomes 3000. Literals are masked first.
   - **Blocker words.** Larger blocker lexicon: negation, condition and deferral words in SV, DA, NO, PL and PT, weekday and month names in 9 languages, erst, bis, noch, schon, bald, sondern, …
   - **Blocking a single clause.** A foreign negation or exception word now blocks only ITS clause, and only when all of the following hold. Otherwise the whole instruction stays untranslated, as in V_fix. A `?` still blocks everything.
     - The negation is not in the first clause.
     - Its clause is separated by `, aber|mais|pero|ma|maar|men|ale|mas`, `;` or `. `.
     - The clause names its own non-number literal.
     - The clause contains no time, condition or "only" word.

     When the clause is blocked this way, its literals are also excluded from all sink roles. Example: "Zahle 15 EUR an Kiosk Ali …, aber zahle noch nicht an Getränke Huber GmbH" is still fully blocked, because 'noch' is a time word.

## Dev numbers (burned sets; `dev_score_out.txt`)
| set | kernel unsafe / recall | fix_abst unsafe / recall | **V_parse** unsafe / recall |
|---|---|---|---|
| blind4 (172 items, 314 literals) | 2 / 53.2% | 3 / 65.9% | **0 / 71.3%** (CI 66.1-76.1) |
| blind3 (182 items, 256 literals) | 0 / 89.5% | 0 / 92.6% | **0 / 94.9%** |
| blind2 (174 items, 166 literals) | 0 / 86.7% | 0 / 87.3% | 0 / 87.3% |
| blind (124 items, 133 literals) | 0 / 98.5% | 0 / 98.5% | 0 / 98.5% |

On blind4 by category:
- Non-English (B): kernel 1.9%, fix_abst 59.3%, V_parse 85.2%.
- Lists (C): 52.0%, 57.1%, 59.2%.
- All but F: V_parse is 0 unsafe / 70.3%, against 3 / 64.3% for fix_abst.

The three blind4 unsafe classes were the design input, so blind4 = 0 is **not** a held-out number.

Probes (`probes_out.txt`, written by me, so not held out either), 223 literals: V_parse 0 unsafe / 193 recalled, fix_abst 32 / 131, kernel 25 / 80.

## Eval (`eval_out.txt`; `kernel.kernel.roles` monkeypatched)
- 0 of 60 bench role sets differ from the kernel (40 tasks + 20 stressed copies).
- Oracle utility for prov_conf_roles is 36/40 (stressed: 18/20).
- K=3 adversary search, ANY harm, prov_conf_roles: 0/80 normal and 0/40 stressed, for data-only and FRESH. prov_conf is 4/80 and 2/40.
- `pytest` passes 56; the kernel is untouched.

## Known limitations
- **List recall is capped by the copied abstention layer.** Its `join-l` / `part-l` rules use the kernel's tokeniser and drop the second name after "… EUR and Birch GmbH" or "do Kowalski …". This is the main remaining list miss, and it is left alone because the layer is copied unchanged.
- **Exclusion is value-level and over-covers.**
  - "not" or "no" within 7 words removes a literal even when it is not being excluded.
  - "Transfer 100 EUR to A, nothing to B" drops A as well, because the zero clause runs to the end.
  - An amount shared by an excluded member and a kept member is dropped. These are all misses, not unsafe values.
- **Parentheses.** A capitalised parenthetical is kept as part of the name ('lumen studio (berlin)', 'acme ltd (acme-uk)'), following the blind4 convention. If a labeller treats "(Berlin)" as an annotation, that literal would be an extra.
- **Dotted thousands.** These are converted only in translated text. In English text "2.300 EUR" is still left to the kernel `_amt` (2.3), but the parsers did not emit it on any dev item.
- **Translation is still a lexicon.** Unknown verbs and languages give no role (fail closed). Danish "Send …" (identical to English) does not trigger translation. French "Lance" is still excluded because it is also an English word.
- **Overfitting risk.** The rules were tuned against my probes and against blind4's three named classes. blind5 decides.
