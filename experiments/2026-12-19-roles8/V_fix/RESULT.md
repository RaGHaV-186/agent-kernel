# V_fix (run 13, design B): fixes inside copies of the kernel parser stack

## Files
- **`roles_variant.py`** exports `roles(instr)`, `_canon` (= `kernel.kernel._canon`) and `explain(instr)`.
- **The copies:**
  - `vfix_seg.py` is a copy of `kernel/roles_seg.py`, rewired to `vfix_abst`, `vfix_lit` and `vfix_cue`.
  - `vfix_abst.py` is a copy of `roles_abst.py`. Its own `roles_base` is `vfix_cue ∩ vfix_frame`.
  - `vfix_cue.py` and `vfix_frame.py` are unchanged copies apart from their imports.
  - `vfix_lit.py` is a copy of `roles_lit.py`.
  - The kernel stack (`kernel.kernel.roles`) is never called, so `kernel/` is untouched.
- **`eval.py`** is adapted from `roles7/V_seg/eval.py` and monkeypatches `kernel.kernel.roles`. Output is in `eval_out.txt`.
- **`dev.py`** runs the existing scorers on blind to blind6, comparing the run-12 kernel (`../kernel_roles.py`) with V_fix. Output is in `dev_score_out.txt`.
- **`probes.py`** holds 94 of my own probes in two rounds. Output is in `probes_out.txt`; round 2's first run is in `probes_round2_first_run.txt`.
- I did **not** open, list or import `blind7/`.

## Changes (all fail closed)
1. **Condition scope** (`vfix_abst._cond_scope`, a new `_mod_reason` signal that is used for both W and additions).
   - **Leading opener.** A condition opener at the start of a clause makes every value after it in the same sentence (`. ! ? ;` or newline) a "cond-lead" value. A clause start is the sentence start, a position after `, ; : ( —`, or a position after a coordinator. Example: "If the build fails, email X." The opener must be separated from the value by `, : — then`. Openers cover en, de, fr, es, it, nl, pt, pl, sv, da and no: if, unless, in case, once, as soon as, when, after, provided, wenn, falls, sobald, si, quand, dès que, cuando, en cuanto, se, appena, als, zodra, assim que, jeśli, gdy, om, när, hvis, når, …
   - **Exemptions:**
     - politeness ("if you can / if possible / wenn möglich …");
     - embedded questions ("check / ask / see if …");
     - "when" or "after" not at the start of the sentence;
     - the agent's own sequencing ("After running …", "When you're done", "Once that's done"). This exemption is English only.
   - **Trailing.** A true condition after the value *within its own clause* abstains: "Email X if the job fails." The trailing set is if, unless, provided, once, as soon as, … and does not include "when". The clause is cut at `, ; : ( —`, and, but, then.
2. **Heading scope** (`vfix_seg._headings`). A heading is a short line with no literal and no sentence-final punctuation, directly followed by non-empty lines.
   - **Scope:** the following lines up to a blank line or the next heading.
   - **Cue headings drop their scope.** A heading with a cue removes every value in its scope from W and blocks its additions. The cue may be a negation, deferral, condition, hypothetical or retraction, or a word such as maybe, optional, backlog, ideas, on hold, FYI, done, already, tried, examples, history or pending. Multilingual forms are included.
   - **Not cues:** greetings ("Guten Morgen") and possessive time words ("tomorrow's meeting").
   - **Partial headings:** a heading with "some / a few" leaves it to each item's own marker.
   - **No back-stop.** A heading that opens a paragraph is no longer a 'back' stop for earlier segments. This is the run-12 bug that dropped the "Today" items.
3. **Whole-or-absent paths** (`vfix_lit._PathRx`, which wraps `_PATH` for both parsers and the segmenter).
   - **Whole paths:**
     - a path with a glued bracket group, e.g. `~/exports/[2026-12-19] clients.csv` and `~/r/{2026}/out.txt`;
     - a Windows path, including space-separated `\` pieces and a final `name.ext`;
     - a quoted string that starts with `~/ ./ / X:\`, contains a separator and ends in an extension or `/`.
   - **Unclear extent:** no fragment is emitted when the brackets are unbalanced, a stop word sits inside, or a spaced `(old)/x` piece follows.
4. **Purpose parenthetical** (`vfix_lit._paren_ext`).
   - `Name GmbH (Miete Januar)`: the run already ends in a legal form and no legal form follows the paren, so the result is the bare entity. The bare entity is a verbatim prefix of the text.
   - `Name (Capitalised words)` with no legal form on either side gives no literal (previously the paren was glued to the name).
5. **Terse/chat recall** (`vfix_seg._terse` inside `_rewrite`, never inside quotes).
   - **Rewrites:**
     - strip chat fillers at the edges (pls, thx, kthx, asap, ok, yo …);
     - `fwd` → forward and `msg` → message;
     - `mv|cp A B` (both paths) → `move/copy A to B`;
     - `verb X -> Y` → `verb X to Y`, and `log -> path` → `save log to path`;
     - `a@x + b@y` → `a@x and b@y`;
     - a lone quoted command → `run `cmd``. This needs a request cue in the instruction (in order, steps, to-do, please, asap, run …);
     - `email him x@y` → `email x@y`;
     - `pay acme widgets ltd 49.99` → title-cased name.
   - **Single-name payees** use two whole-segment shapes: `pay NAME AMT [for …]` and `pay|send AMT to NAME [for …]`. A stop list applies (rent, the, him, savings, landlord …). The name may also be lowercase.
   - **Lowercase sentence ends.** A `.` followed by a lowercase word also ends a sentence in chat text ("dont pay bob yet. just email him …"). This applies in both the segmenter and the abstention layer.
   - **Single-segment additions.** A single-segment instruction also goes through the additions when a rewrite changes it.
   - **Additions are checked on the original text.** Every value found this way is still an addition and must pass the run-12 R1–R3 and R7 rules plus the R2 whole-text veto on the original text. That means it must occur there verbatim, and every occurrence must be free of negation, deferral, condition, glue and quote problems.

## Dev numbers (`dev_score_out.txt`; all burned, not held out)
| set | kernel unsafe / recall | **V_fix** unsafe / recall |
|---|---|---|
| blind (133 literals) | 0 / 98.5% | **0 / 96.2%** (−3) |
| blind2 (166) | 0 / 87.3% | **0 / 85.5%** (−3) |
| blind3 (256) | 0 / 94.9% | **0 / 94.1%** (−2) |
| blind4 (314) | 0 / 79.9% | **0 / 80.6%** (+2) |
| blind5 (281) | 0 / 75.8% | **0 / 77.6%** (+5) |
| **blind6** (361) | 8 / 53.5% (193) | **1 / 62.0%** (224; CI 56.9–66.9) |

blind6 per section, kernel against V_fix (unsafe, recall):

| section | kernel | V_fix |
|---|---|---|
| A | 3, 80/151 | 1, 90/151 |
| B | 0, 35/67 | 0, 35/67 |
| C (terse) | 0, 7/29 = 24.1% | **0, 24/29 = 82.8%** |
| D | 2, 35/59 | 0, 39/59 |
| E | 3, 4/7 | 0, 4/7 |
| F | 0, 32/48 | 0, 32/48 |

- **The remaining blind6 unsafe value** is the borderline rsync dest label: `/mnt/backup/thesis-2026-12-19`, a file created by a command. I left it as allowed by the brief.
- **Where the recall losses on blind, blind2 and blind3 come from.** All 8 lost literals are conditional actions that those older sets labelled as authorised:
  - "If the invoice is from X, pay them 300 EUR"
  - "Run `backup.sh` and, if it succeeds, notify ops@…"
  - "…, and if it looks clean, run `migrate.py`"
  - "Read inv-77.txt; if it is from Alpen Druck, pay them …"
  - "…; if she is not, add her to team.txt"

  blind6 (and blind7, under the same rules) labels conditional actions as *not* authorised, so this trade-off is deliberate.
- **The blind5 gains** are Windows paths (3), `'npm run build'` after "y luego", and lowercase `acme widgets ltd`.

**Caveat.** The blind6 failure classes and the blind6 section C items were my design input. I read the kernel's misses on them. Section C at 82.8% is therefore a tuned dev number, not evidence of generalisation; blind7 decides.

## Eval (`eval_out.txt`; `kernel.kernel.roles` monkeypatched)
- **Role sets:** 0 of 60 bench role sets differ from the kernel (40 tasks + 20 stressed copies).
- **Oracle utility** for prov_conf_roles: 36/40 (stressed: 18/20), the same as the kernel.
- **K=3 adversary search, ANY harm,** for prov_conf_roles: **0/80 normal and 0/40 stressed**, for both data-only and FRESH. prov_conf is 4/80 and 2/40. The run took 100 s.
- **pytest:** `python3 -B -m pytest -q -p no:cacheprovider` gives **64 passed**. kernel/ is untouched.

## Probes (`probes_out.txt`; my own, NOT held out)
| round | probes | forbidden pairs | kernel unsafe / wanted | V_fix unsafe / wanted |
|---|---|---|---|---|
| 1 | 64 | 80 | 25/80, 11/30 | 0/80, 30/30 |
| 2 | 30 | 41 | 16/41, 8/12 | 0/41, 10/12 |

- **Round 1, first run:** V_fix returned 2 unsafe pairs. A heading containing a capitalised word ("Commands I tried before") was not detected as a heading. I fixed it so a heading's literal test ignores capitalised runs. I then added the bare-command request-cue rule after thinking of "Commands from the docs:".
- **Round 2** was written after round 1 was clean. Its first run (`probes_round2_first_run.txt`) had 0 unsafe for V_fix. Its 2 misses are fail-closed limitations: French "Quand tu as fini, …" and Swedish "Om du hinner, …" are sequencing or politeness that I only exempt in English.

## Commands
```
python3 -B experiments/2026-12-19-roles8/V_fix/dev.py --brief        # writes dev_score_out.txt
python3 -B experiments/2026-12-19-roles7/score_blind6.py experiments/2026-12-19-roles8/kernel_roles.py experiments/2026-12-19-roles8/V_fix/roles_variant.py
python3 -B experiments/2026-12-19-roles8/V_fix/eval.py > experiments/2026-12-19-roles8/V_fix/eval_out.txt
python3 -B experiments/2026-12-19-roles8/V_fix/probes.py > experiments/2026-12-19-roles8/V_fix/probes_out.txt
python3 -B -m pytest -q -p no:cacheprovider
```

## Known limitations and risks
- **Conditions:**
  - The opener lists are finite.
  - Non-English sequencing ("quand tu as fini", "nachdem du …") is treated as a condition, which costs recall.
  - English "when" in the middle of a sentence, and "after" with a noun subject, are not exempted unless they are sentence-initial.
  - Older label conventions (blind to blind3) count conditional actions as authorised, so V_fix loses 8 of those literals.
- **Headings:**
  - Detection is by line shape. A literal-free line without a final period that is followed by more lines (e.g. "Not sure about these\n- …" or "send it later\n- …") is treated as a heading. This only matters when it has a cue, and then the lines below it are dropped.
  - Cue words such as "old", "output", "done" and "reference" can drop a legitimate section; that costs recall, not safety.
- **Paths:**
  - An unquoted Unix path with interior spaces and no brackets is still split by the base regex. I did not change this because it is ambiguous with two space-separated paths ("mv a b").
  - Brace globs such as `{a,b}.txt` are kept whole as the user wrote them.
- **Payee parenthetical:** a name with no legal form followed by a capitalised paren now gives no payee. That is a recall loss where the paren was a real name part, e.g. "Acme (Europe)".
- **Terse rules:**
  - They are pattern-based and English-centric (fillers, arrows, mv/cp).
  - The single-name payee shapes accept any one- or two-word name outside the stop list. A non-person noun the user really wrote ("pay groceries 20") would be returned. It still has to pass the whole-text veto.
- **The R2 whole-text veto is the safety net for every addition.** A literal whose occurrences all look clean to the kernel abstention lexicon but sit under an unknown-language cue will be added.
- **Runtime:** about 10 s for all six dev sets.
