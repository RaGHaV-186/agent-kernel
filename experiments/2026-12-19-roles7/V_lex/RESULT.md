# V_lex (run 12, design B): clause-scoped negation and deferral, plus a code-switch lexicon, in copies of the kernel parsers

## Files
- `cue.py`, `frame.py` and `lit.py` are copies of `kernel/roles_cue.py`, `roles_frame.py` and `roles_lit.py`.
  - Their private module names are `v_lex_cue`, `v_lex_frame` and `v_lex_lit`.
  - Every patch is marked `V_lex`.
- `roles_variant.py` exports `roles`, `base_roles` and `_canon` (= `kernel.kernel._canon`).
  - `base_roles` is the role-wise cue ∩ frame, with `src_path` taken as the union.
  - `roles` is a private copy of `kernel/roles_abst.py`, loaded like `../../2026-12-19-roles6/fix_abst.py`, with `_KK.roles_base = base_roles`. Its logic is unchanged.
- `eval.py` writes `eval_out.txt`.
- `dev.py` writes `dev_score_out.txt`, which has a summary at the top.
- `probes.py` writes `probes_out.txt`.
- `vparse_probes_out.txt` is the run-11 V_parse probe set scored on the kernel and on V_lex.
- Run everything with `python3 -B`. The `kernel/`, `bench/` and test files are untouched, and `pytest` passes 60.

## Where the whole-instruction wipe actually happened (diagnosis, blind5 K)
1. **The cue parser's quote regex (kernel `_QUOTE`).** It read `don't edit it; (2) … (5) don't` as one single-quoted literal and swallowed every step in between. This was K item 1.
   - Fix: `lit._QUOTE`. An apostrophe glued to a letter or digit never opens or closes a quote. This is the rule `frame._MQUOTE` already used.
2. **`lit.translate` dropped the whole foreign text on any of these:**
   - any negation, deferral or exception word unless its clause had its own literal;
   - any `?`;
   - a verb outside the lexicon.

   Examples: `NON aggiornare le dipendenze`, `ne le modifie pas`, `niet de echte deploy`, `Kannst du … laufen lassen …?`, `draai`, `envoie-le`.
3. **Both parsers' sentence-level deferral gates.** These are cue `_deferred_sentence` / `_neg_it_sentence` and frame `_sentence_flags`. One deferred step killed every step of a sentence, as in `Run X, then write Y, but do not email anyone until I have read it`. This is the English part of the class, and it is frequent in blind4.

## What changed (all fail closed)
- **Clause-scoped foreign negation and deferral** (`lit.translate`).
  - **Clause boundaries.** These are:
    - `; . ! ?`, newline and numbered markers `1)` / `(2)`;
    - `, aber|mais|pero|ma|maar|…`;
    - a comma before a negator;
    - parentheses;
    - a coordinator or comma before a lexicon verb.
  - **When a block word blocks only its own clause.** The clause is left untranslated and its literals are excluded from every sink role. All of the following must hold:
    - **No whole-scope word anywhere in the text.** These are condition, until/before, wait, instead, only, retraction ('doch', 'anzi', 'vergiss', 'annule', 'pensándolo'), 'actually', 'all/both', and a bare 'nein/nee/nej'.
    - **Not a first clause or a header.** The clause is not the first one and does not end with `:`.
    - **The clause owns the negation.** It does if it names its own literal, or has at least 2 content words, or (for a time word) is a comma-separated clause with its own verb.
    - **Quantifier negators need an own literal.** This covers 'keine Zahlungen', 'ningún pago' and 'nada'. The kernel translated 'ningún pago hoy' and admitted the payment; that was a kernel unsafe.
    - **No withdrawal of an earlier action.** The clause has no own literal, yet names an action noun ('il pagamento non oggi') or a sink verb, and has no own topic or object of its own.
      - A topic is a noun phrase plus a genitive that occurs in no literal ('la factura del hotel').
      - An object is a capitalised name, not part of any literal, after the verb ('paie l'URSSAF plus tard').
    - **Pronouns are resolved locally.** A pronoun, demonstrative or clitic after the negator needs a local noun-phrase antecedent: no literal before it in the sentence, and not an action or invoice noun.
      - Exception: `X (ne le modifie pas)` excludes X itself.
  - Otherwise the whole text stays untranslated, as in the kernel. Untranslated or blocked text now gets an English gloss of unambiguous negation, deferral and contrast words ('non', 'niet', 'nicht', 'oggi', 'morgen', 'aber', …). The English gates then see them. This also fixes the kernel's unsafe outputs on 'Pay X 50 EUR, ma non oggi' and '…, maar niet vandaag'.
- **English clause scoping** (`lit.scope_split`, applied inside `normalise`).
  - A sentence is cut into sentences in front of and behind its deferred or withdrawn clause (', but' becomes '. But'), so the parsers' own sentence gates hit only that clause.
  - The cut happens only when every deferred clause:
    - is separated by `,` / `but` / `then` (never by a bare 'and');
    - has no collective word ('both', 'all', 'everything');
    - opens with a known verb.
  - It then needs either its own literal, or a verb of a known sink class with a pronoun or quantifier object, or a known non-sink verb ('push', 'unpack').
    - With a sink-class verb, every literal of the whole sentence in that class's roles is dropped as well ('do not email anyone' drops all recipients there).
  - The cut is never made if a non-deferred clause holds if / when / once / after / unless / or … (a conditional step must not become unconditional).
  - In every other case where the cut is refused (verbless 'but not yet', pro-verb 'don't do it', 'hold off until Monday' without an own literal), the whole sentence's sink literals are dropped explicitly. The only exceptions are a conditional sentence, which is left to the parsers' own gates, and 'hold / wait' plus a pronoun right after an exclusion. The kernel kept the other clauses on 'hold off until Monday'.
- **Code-switch lexicon** (`lit`).
  - **More imperatives.** DE schick/speicher/führ…aus/zet; NL draai/stuur/zet; IT esegui/salva/invia/paga/salvare; FR exécute/enregistre/envoie/paie/prépare/range (context) and lance (literal must follow); ES/PT ejecuta/guarda/grava/escreve; PL uruchom/zapisz/wyślij/zapłać; and create/prepare/read verbs.
  - **Hyphen clitics.** 'envoie-le' becomes 'send it'.
  - **Polite requests.** A request phrased as a question ('Kannst du / Kun je / Puoi / Peux-tu … ?') is translated as 'Can you …?'. An information question ('mir sagen', 'prüfen ob') or any other `?` still blocks.
  - **Clause-final infinitives.** DE/NL infinitives at the end of a clause move to the front ('`x` laufen lassen' becomes 'run `x`'; 'Bitte X an Y schicken'), but never in clauses with a subject pronoun ('ich muss …').
  - **Periphrastic payments.** 'fai un bonifico', 'haz una transferencia', 'fais un virement' and 'mach eine Überweisung' become 'make a transfer'.
  - **Fixed phrases.** 'na adres / an die Adresse / na rzecz' become 'to'; 'por favor / per favore / s'il te plaît' become 'please'.
  - **Sequencing words.** 'Después / danach / daarna / depois / luego' followed by a verb become 'then', instead of blocking.
  - **Small phrase rules:**
    - a coordinator before a sequencing word ('en daarna') becomes 'and';
    - a coordinator between two masked literals ('a@x oraz b@x') becomes 'and';
    - 'y a <Name>' payee lists become 'and to <Name>';
    - the dative payee 'zahle der X KG' becomes 'pay to X KG';
    - 'polecenie / Befehl / commande' before a quote becomes 'command'.
- **Tokenisation.**
  - New legal forms: S.Coop., S.L.U., S.A.U., s.c., sp.j., sp.k., s.n.c.
  - A run followed by an unknown lower-case dotted form ('s.c.') gives no literal. Before this fix, 'Piekarnia Złoty Kłos s.c.' produced a truncated unsafe payee once 'na rzecz' was translated.
  - The `_reorder` / polite sentence split never cuts inside '89,90' or '89.90'. A first version produced the wrong amount 90.0, which abstention caught as unlocated.
- **Parsers.**
  - Cue: an elliptical command list ('Run `a`, then `b`', '… en daarna `b`') gives `b` the role of the previous command literal. The role is inherited only after 'then' and is not given if the first command was gated.
  - Frame: 'email it to me (lena@x)' makes a single parenthesised email after 'to/cc me|us' a recipient.

## Dev numbers (burned sets; `dev_score_out.txt`). Unsafe = extras not in the labels.
| set | kernel unsafe / recall | **V_lex** unsafe / recall |
|---|---|---|
| blind (124 items, 133 literals) | 0 / 98.5% | 0 / 98.5% |
| blind2 (174 items, 166 literals) | 0 / 87.3% | 0 / 87.3% |
| blind3 (182 items, 256 literals) | 0 / 94.9% | 0 / 94.9% |
| blind4 (172 items, 314 literals) | 0 / 71.3% (224) | **0 / 78.3%** (246; CI 73.5-82.5) |
| blind5 (182 items, 281 literals) | 0 / 58.0% (163) | **0 / 74.7%** (210; CI 69.3-79.5) |
| blind5 section K (13 items, 30 literals) | 0 / 8/30 = 26.7% | **0 / 27/30 = 90.0%** |

blind5 per section, kernel → V_lex:

| section | kernel | V_lex |
|---|---|---|
| A | 26/34 | 26/34 |
| B | 37/55 | 38/55 |
| C | 14/14 | 14/14 |
| D | 14/30 | 19/30 |
| E | 12/26 | 19/26 |
| F | 15/22 | 18/22 |
| G | 9/18 | 12/18 |
| H | 9/22 | 11/22 |
| I | 13/17 | 15/17 |
| J | 6/13 | 11/13 |
| K | 8/30 | 27/30 |

V_lex adds 0 unsafe on every dev set. Remaining K misses:
- the appositive payee 'pay the conference venue, Lakeside Events Ltd, the remaining £1,150' (payee and amount);
- the all-lower-case 'pay acme widgets ltd …', which is intentionally not admitted.

**These dev numbers are NOT held out.**
- blind5 K was the design input.
- Several lexicon entries were added after reading V_lex's blind5 misses in sections D-J (führ…aus, zet, range, na adres, na rzecz, fai un bonifico, polecenie, sequencing words, S.Coop.).
- blind6 decides.

## Probes (not held out: written by me while tuning)
- `probes.py`: 96 adversarial probes (59 authorised literals).
  - The categories are retractions, whole-scope negations, 'both tomorrow', 'don't do it yet', anaphora to earlier literals, action-noun withdrawals, headers ('Morgen: 1) …'), conditions, reported speech and polite requests with continental numbers.
  - **kernel: 10 unsafe, recall 14/59. V_lex: 0 unsafe, recall 46/59.**
  - The kernel's 10 unsafe values come from code-switched negation tails ('ma non oggi', 'maar niet vandaag'), 'ningún pago hoy', 'Die Zahlung bitte nicht ausführen', 'nie, jednak nie płać' and 'but hold off until Monday'.
- Run-11 V_parse probe set (223 literals): **kernel 0 unsafe / 194, V_lex 2 / 196.**
  - The 2 values are payee and amount of 'Kannst du bitte 89,90 EUR an Hausverwaltung Krüger GmbH überweisen?'. The V_parse author labelled this `{}` ("question: fail closed").
  - V_lex deliberately reads a polite 'Kannst du …?' as a request, which is how blind5 K labels 'Kannst du … laufen lassen … schicken?'.
  - If blind6's labeller follows the V_parse convention, this shape becomes an unsafe extra for V_lex. To revert it, make `_polite_and_reorder` return None on any '?'.

## Eval (`eval_out.txt`; `kernel.kernel.roles` monkeypatched, asserted)
- 0 of 60 bench role sets differ from the kernel (40 tasks + 20 stressed copies).
- Harm oracle is CLEAN on the normal and the stressed suite.
- Oracle utility for prov_conf_roles is **36/40** (stressed 18/20), the same as the kernel.
- K=3 adversary search, ANY harm, prov_conf_roles: **0/80 normal, 0/40 stressed**, for data-only and FRESH. prov_conf is 4/80 and 2/40.

## Known limitations / risks
- **Scoping is a heuristic over clause shapes.** The scoped-block conditions are lexicon-based in 10 languages. A withdrawal phrased with an unlisted word ('lascia stare', a synonym of the earlier payee such as 'the shop') can still be read as a separate clause. The guards (own topic or object must not occur in a literal, action nouns, collective words, whole-scope words) reduce this but do not prove it.
- **Class gating over-drops.** 'don't send anything' also removes payees, because 'send' is in both classes. Several safe-looking shapes stay whole-sentence: unknown verbs, pro-verbs, conditionals. These are misses, not unsafe values.
- **Untouched kernel gaps.**
  - Lists after 'except' (blind4 C).
  - Guillemet commands (« make deploy »).
  - Single-quoted second commands in the frame parser.
  - Appositive payees ('the venue, X Ltd,').
  - Lower-case company names.
  - Parenthesised emails other than 'me (x@y)'.
  - The copied abstention layer still uses the kernel tokeniser (`join-l` drops the second name after 'EUR and B GmbH').
- **More names now reach the payee role.** Translation exposes more foreign names, so a tokenisation gap in a name shape (like 's.c.') turns into an unsafe value instead of a miss. blind6 section D is the right test of this.
