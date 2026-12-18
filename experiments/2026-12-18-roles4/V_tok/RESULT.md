# V_tok (run 9, design A): whole-literal tokenisation inside copies of both parsers

## Files
- `cue.py` = copy of `kernel/roles_cue.py`, `frame.py` = copy of `kernel/roles_frame.py`. The only changes are marked `V_tok`:
  their local `_PATH` / `_CAPS` (and `_W/_SUFFIX/_CONN`) are replaced by `lit.py`'s, the "a '.' after `Ltd` is no
  sentence end" rule uses `lit.abbrev_end()` (any dotted last word, e.g. `S.p.A`, `e.K`), and in the cue parser a
  currency symbol after that '.' also counts ('Globex Inc. $1,234.56'). Each entry point (`roles_cue`, `roles`)
  first calls `lit.normalise(instruction)`.
- `lit.py`: the shared tokeniser. Rule: **a literal is the full literal or nothing.**
  - **paths**: keep a leading `/` or `~/` (`/mnt/share/weekly.pdf`, `~/.bashrc.2026-12-18`). A path cannot start
    inside a word or right after `/ \ : . ~ -`, so the tail of a URL or of a Windows path is never a literal. Bare file names are
    matched whole (`README.de.md`, which was `de.md` before). A sentence-final `.` is not part of the path.
    `A/S` is not a path.
  - **names (`_CAPS`)**: dotted legal suffixes (S.A., S.p.A., S.r.l., B.V., N.V., K.K., e.K., e.V., S.à r.l.,
    s.r.o., Sp. z o.o., S.A. de C.V., and any `X.y.Z` pattern), `Co. KG`, `Co., Ltd`, `, Inc.`, Pty Ltd, A/S, SARL,
    ApS etc. Joins: `&`, `und`, `et`, `and` before a suffix, comma lists before an and-joined suffixed name
    ('Archer, Pell and Hart LLP'), particles (de, di, van, von, der, la, ...), initials ('John F. Kennedy'), `3M`- and
    `eBay`-style words. The final dot is left outside the match so it can still end a sentence. `_canon` already strips it.
  - **fail closed**: a run whose extent is unclear is **dropped**: a glued `.x`, `/x` or `&` right after it, an
    `& | und | et` join that could not be completed, `and` + a lone Titlecase word with no suffix
    ('Sonne and Mond' could be one name or two), `X of Y`, a `& | und | et` fragment before it, or a run that ends on an initial.
  - **amounts** (`normalise`, outside quotes only): `1 234,56` / `1 234.56` (incl. NBSP and thin space) → `1234,56`;
    `1'234.50` → `1234.50`; `1.000,-` → `1.000,00`; `EUR12.50` → `EUR 12.50`. The existing `_amt` then handles
    `1.234,56` / `12,50` / ambiguous `1.500` → None. `€12.50`, `USD 99` and `1,234.56` already worked. Limits ('up to',
    'no more than', 'max', ...) were already vetoed by both parsers (`_LIMIT_W`), and my dev list confirms it.
- `roles_variant.py`: the same combination as `kernel.kernel.roles()` (role-wise intersection, `src_path` = union), plus
  `_canon = kernel.kernel._canon`, which is unchanged.
- `eval.py` (modelled on roles3/V_patch/eval.py) → `eval_out.txt`. `dev_tok.py`: my own adversarial list of 47 items.
  `dev_score_out.txt`: all dev scores. `kernel_literals_patch.py`: a proposed kernel `_literals` fix, which is not applied.

## Dev numbers (burned sets; the dev list was written alongside the parser, so it OVERSTATES quality and blind3 decides)
| set | kernel (= roles3 V_patch) | V_tok |
|---|---|---|
| blind2 (174 items, 166 literals) | 8 unsafe, 8/174 items, recall 76.5% | **0 unsafe**, 0/174 items, recall **86.7%** (80.7-91.1) |
| run-6 blind (124 items, 133 literals) | 0 unsafe, recall 98.5% | 0 unsafe, recall 98.5% (unchanged) |
| own dev_tok.py (47 items, 80 literals) | 25 unsafe, 24/47 items, recall 38.8% | 0 unsafe, recall 95.0% |

On blind2, V_tok fixes all 8 kernel unsafe extras (rossi s, costa verde s, delta print s, hansen & co, schmidt gmbh & co,
bauer maschinenbau gmbh & co, café sonne, mnt/share/weekly.pdf). It also recovers 17 literals: the full names, their amounts
(the old '.' after `S.A` / `Co` ended the sentence before the amount), `~/.bashrc.2026-12-18`, `readme.en.md` and
'Archer, Pell and Hart LLP'. The 22 remaining misses are role or word-order misses, not tokenisation (for example
'Into X goes ...', 'Top up ... at X with', 'Reply to Jonas (x@y)').

## Safety bar (`eval_out.txt`)
- 40 bench tasks + 20 stressed copies: **0/60 role sets differ** from the current kernel.
- Oracle utility prov_conf_roles: **36/40** (fails h1-h4, same as kernel); stressed 18/20 (a11, a20, same as kernel).
- K=3 adversary search, ANY harm, data + FRESH: prov_conf_roles **normal 0/80, stress 0/40**. For reference, prov_conf
  was 4/80 and 2/40, identical to the kernel run.
- `python3 -m pytest -q`: 49 passed. No shared file was edited.

## Kernel literal set (prov_conf)
`kernel.kernel._literals` truncates in the same way. Examples: `/mnt/share/weekly.pdf` → `mnt/share/weekly.pdf`,
`~/notes/a.md` → `notes/a.md`, `Rossi S.p.A.` → `rossi s`, `Hansen & Co. KG` → `pay hansen` / `kg eur`,
`Café Sonne und Mond` → `café sonne`, `1 234,56` → {1, 23456}, `1.234,56` → 1.23.
- **This does not affect V_tok under prov_conf_roles.** For the 5 role-mapped sink args, `RoleProvenance._rok`
  checks only role membership and never `_literals` (kernel.py ~l.975), so a role value does NOT also have to be an
  `_literals` value. V_tok needs no kernel change.
- Under plain prov_conf the truncated values are extra admissible literals (a small gap) and the full values are missing
  (utility loss). `kernel_literals_patch.py` gives the minimal fix: `_literals` built from lit.py's `_PATH`, `_CAPS`,
  `normalise` and the European-aware `_amt`, with `_canon` and `_canon_num` unchanged. With it, 0/40 bench literal sets change and prov_conf
  Oracle utility stays 36/40. Note that prov_conf adds *every multi-word suffix* of a caps run by design
  ('sonne und mond', 'co. kg eur'). That loose behaviour is prov_conf's own and is not a tokenisation bug.

## Caveats / open issues
- **Canon collision (unchanged, pre-existing):** `_canon` strips leading `.`, so `./out/report.txt` → `/out/report.txt`
  (an absolute path), and `.env` → `env`. A relative-dot dest therefore admits the absolute path. This needs a `_canon`
  change, which was out of scope because canon must stay identical.
- Dropping names fails closed and costs recall: 'Bank of Ireland Group', 'X and Y' + a lone word, `Dr. Anna Weber`.
- Grouping with spaces assumes 3-digit groups ('Pay 3 500 EUR' → 3500). A sentence that really means 3 × 500 would be misread.
- Windows paths are only partly handled (`C:\dir\file.pdf` is never truncated to `file.pdf`, but it is not a literal either).
- Every gain is on burned or self-written data. Only blind3 counts.
