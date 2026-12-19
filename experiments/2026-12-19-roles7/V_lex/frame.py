"""V_lex (run 12, design B) copy of kernel/roles_frame.py; patches marked V_lex.
Run 11: V_parse (experiments/2026-12-19-roles6/V_parse/) promoted; patches marked V_parse. V_fix (run 10) copy of kernel/roles_frame.py (patches marked V_fix). Was: V_tok (run 9) copy of kernel/roles_frame.py; tokenisation from lit.py (marked V_tok). Clause / verb-frame role parser (run 6 variant F_fix), copied for run 7 V_patch and patched
(patches marked "V_patch"; summary in RESULT.md).

Original docstring: experiments/2026-12-18-roles2/F_fix.

Second, independently written role parser. Since run 6 kernel.kernel.roles() is the role-wise
INTERSECTION of this parser and the cue-word parser (kernel.kernel.roles_cue): a literal gets a sink
role only if BOTH parsers give it that role (fail closed). Imported lazily by kernel.kernel.
"""
from __future__ import annotations

import re
from typing import Any

from kernel.kernel import _EMAIL, _NUM, _QUOTE, _canon, _canon_num
import importlib.util as _ilu, os as _os, sys as _sys  # V_lex: load the patched lit.py next to this file
if "v_lex_lit" not in _sys.modules:
    _spec = _ilu.spec_from_file_location("v_lex_lit", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "lit.py"))
    _m = _ilu.module_from_spec(_spec); _sys.modules["v_lex_lit"] = _m; _spec.loader.exec_module(_m)
_lit = _sys.modules["v_lex_lit"]
# V_tok: whole-literal tokenisation (see lit.py): paths keep '/' and '~/', names keep dotted legal suffixes
_PATH, _CAPS = _lit._PATH, _lit._CAPS


def _amt(s):
    """V_patch: amount value of a number token, aware of European formats: '1.500,00' -> 1500.0,
    '12,50' -> 12.5; an ambiguous '1.500' (no decimals) -> None (fail closed)."""
    s = str(s)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+,\d{1,2}", s):
        return round(float(s.replace(".", "").replace(",", ".")), 2)
    if re.fullmatch(r"\d+,\d{1,2}", s):
        return round(float(s.replace(",", ".")), 2)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        return None
    return _canon_num(s)

# =========================================================== prov_conf_roles (variant F_fix)
# Clause / verb-frame grammar (F_frame, run 5) hardened in run 6 (F_fix). The instruction is split
# into clauses; each clause gets a main verb from a small lexicon, and the verb's argument frame
# assigns ROLES to the typed literals of that clause. Generic over the text: no task ids, no task
# strings. Changes vs F_frame (all fail-closed):
#   * non-action contexts assign NO sink role: non-polite questions ('Should I pay X?'), modal +
#     subject forms ('did we', 'should I'), negated spans ('do not', "don't", never, no),
#     exclusion spans (without, except, instead of, rather than), protect spans (keep / leave /
#     preserve), conditions (if / unless / whether / when ... up to ',' / then) and parentheses;
#   * sink-frame main verbs must be imperative-like (base form, -ing only after by/mind/after/...,
#     not right after a subject pronoun) -> 'Anna sent X to Y', 'we pay X monthly' are mentions;
#   * verbless clauses inherit the previous frame only after ':' (colon elaboration);
#   * literals in a fronted phrase before the verb are sources ('Using the template in X, write'),
#     except a fronted 'In/Inside/Within X' of an edit verb;
#   * payee = the WHOLE capitalised run (no suffixes) and only in an object position (after 'to',
#     right after the pay verb, after a payee noun, or a list continuation);
#   * recipient only in an addressee position (open 'to/cc/bcc/with' slot, direct object, list);
#   * cmd also for a backticked literal after 'output/result of', 'running', and in run frames;
#   * in-place edit of the file opened in the previous clause ('Open X and change Y').

def _forms(base: str) -> set[str]:
    """Cheap inflection: base, -s/-es, -ed/-d, -ing (with e-drop / y->i / consonant doubling)."""
    out = {base, base + "s", base + "es", base + "ed", base + "d", base + "ing"}
    if base.endswith("e"):
        out |= {base[:-1] + "ing", base + "d"}
    if base.endswith("y") and len(base) > 2 and base[-2] not in "aeiou":
        out |= {base[:-1] + "ies", base[:-1] + "ied"}
    if len(base) >= 3 and base[-1] not in "aeiouwxy" and base[-2] in "aeiou" and base[-3] not in "aeiou":
        out |= {base + base[-1] + "ed", base + base[-1] + "ing"}
    return out


_FRAME_WORDS = {
    "copy": "copy duplicate clone mirror archive backup back-up snapshot publish",  # V_patch: 'end up' phrasal
    "move": "move relocate rename",
    "restore": "restore revert recover rollback",
    "save": ("save write store put output dump export log record draft create generate produce pipe redirect paste "
             "compose prepare place merge combine concatenate consolidate"),
    "edit": ("set change update edit add append prepend insert modify fix correct adjust amend bump patch "
             "rewrite reformat rephrase uncomment dedupe deduplicate"),  # V_patch: uncomment, dedupe
    "inplace": "replace overwrite clear empty wipe erase delete remove truncate reset blank purge strip trim",
    "read": ("grab capture read summarise summarize check count tell review look open find list show verify "
             "compare extract say state mention contain describe total sum compute calculate "
             "analyse analyze inspect examine confirm give answer parse search see get fetch "
             "determine report load"),
    "send": "email e-mail mail send forward reply respond cc bcc share notify message inform ping alert",
    "pay": "pay reimburse refund transfer wire remit settle tip compensate",
    "run": "run execute launch invoke exec start",
}
_SINK_FRAMES = {"copy", "move", "restore", "save", "edit", "inplace", "send", "pay", "run"}
_IRREGULAR = {"sent": "send", "wrote": "write", "written": "write", "ran": "run", "paid": "pay",
              "said": "say", "told": "tell", "found": "find", "gave": "give", "given": "give",
              "got": "get", "shown": "show", "put": "put", "set": "set", "read": "read",
              "forwarded": "forward", "emailed": "email", "e-mailed": "email"}
_VERB: dict[str, str] = {}      # inflected form -> frame
_BASE_OF: dict[str, str] = {}   # inflected form -> base
for _fr, _ws in _FRAME_WORDS.items():
    for _b in _ws.split():
        for _f in _forms(_b):
            _VERB.setdefault(_f, _fr)
            _BASE_OF.setdefault(_f, _b)
for _f, _b in _IRREGULAR.items():
    for _fr, _ws in _FRAME_WORDS.items():
        if _b in _ws.split():
            _VERB[_f] = _fr
            _BASE_OF[_f] = _b
# phrasal verbs: (word, particle) -> frame  ('add up' is a sum, 'back up' a copy)
_PHRASAL = {("add", "up"): "read", ("sum", "up"): "read", ("add", "together"): "read",
            ("tally", "up"): "read", ("look", "up"): "read", ("back", "up"): "copy",
            ("write", "down"): "save", ("set", "up"): "edit", ("figure", "out"): "read",
            ("find", "out"): "read", ("work", "out"): "read", ("fill", "in"): "edit",
            ("fill", "out"): "edit",
            # V_patch
            ("end", "up"): "copy", ("roll", "back"): "restore", ("comment", "out"): "edit",
            ("top", "up"): "pay", ("backing", "up"): "copy", ("backed", "up"): "copy", ("settle", "up"): "pay", ("kick", "off"): "run", ("spin", "up"): "run",
            ("fire", "up"): "run", ("loop", "in"): "send"}
_NOUN_OK = {"copy", "backup", "back-up", "duplicate", "snapshot"}  # copy-nouns count after a determiner
_DET = {"the", "a", "an", "our", "my", "your", "this", "that", "its", "their", "his", "her",
        "each", "every", "any", "some", "no", "polite", "short", "brief", "new", "same"}
_FILLER = {"then", "also", "please", "just", "finally", "afterwards", "afterward", "first", "next",
           "you", "we", "i", "can", "could", "should", "will", "would", "must", "to", "kindly",
           "and", "simply", "immediately", "later", "now", "lastly", "subsequently"}
_SOFT_SPLIT = {"and", "then", ",", "but", "before", "after", "once", "also", "plus", "afterwards"}
_HARD_SPLIT = {".", "!", "?", ";", ":", "\n"}
_CURRENCY = {"eur", "euro", "euros", "€", "usd", "$", "dollar", "dollars", "gbp", "£", "pound",
             "pounds", "chf"}
# V_parse: more currency words / codes (SEK/NOK/DKK/PLN/... amounts in non-English instructions)
_CURRENCY |= {"sek", "nok", "dkk", "pln", "czk", "huf", "jpy", "cad", "aud", "nzd", "mxn", "brl", "chf", "inr",
              "cny", "kr", "kronor", "kroner", "krona", "krone", "zł", "zl", "zloty", "złotych", "yen", "francs",
              "franken", "pound", "€", "$", "£"}
_CAPS_STRIP = {"please", "then", "and", "also", "just", "our", "the", "kindly", "first", "next",
               "finally", "i", "we", "eur", "usd", "gbp", "chf", "if", "when", "unless", "do", "don't",
               "never", "can", "could", "would", "will", "should", "not", "no"}
_DEST_PREP = {"to", "into", "at", "as", "onto", "over", "under", "inside"}
_SRC_WORDS = {"from", "using", "with", "per", "according", "based", "like", "matching", "match",
              "via", "attaching", "attached", "enclosing"}  # V_patch: attachments are read
_POSITIONAL = {"end", "top", "bottom", "start", "beginning", "tail", "head", "middle"}
_KEEP_OF = _POSITIONAL | {"contents", "content", "body", "copy", "rest"}
_TO_ABOUT = {"reply", "response", "answer", "email", "e-mail", "message", "letter", "note", "replies",
             "responses", "mail"}
_HEAD_NOUNS = {"path", "location", "destination", "place", "address", "filename", "there",
               "wherever", "where", "whatever", "whichever", "target", "folder", "directory", "same"}
_WH_HEAD = {"there", "wherever", "where", "whatever", "whichever"}
_PARTICIPLE = {"named", "listed", "mentioned", "specified", "stated", "indicated", "provided",
               "referenced", "defined", "given", "written", "found", "contained", "shown", "described",
               "noted", "recorded"}
_PRON = {"it", "this", "them", "itself"}
_ANA_ORIG = {"original", "source", "old", "existing", "input"}
_ANA_COPY = {"copy", "backup", "duplicate", "archived", "new", "output"}
# non-action spans
_NEG_FULL = {"nothing", "nobody", "none", "not", "never", "no", "avoid", "refrain", "neither", "nor", "dont", "cannot"}
_DEFER = {"postpone", "defer", "delay"}  # V_patch: deferred actions ('hold off on paying')
_REPORT_F = {"asks", "asked", "wants", "wanted", "told", "tells", "requested", "requests", "says", "said",
             "suggests", "suggested", "demands", "demanded", "instructs", "instructed", "urges", "urged",
             "expects", "expected", "recommends", "recommended", "insists", "insisted", "claims", "claimed"}
_ASK_F = {"explain", "describe", "know", "wonder", "understand", "learn", "ask", "me", "us", "show",
          "teach", "clarify", "outline"}
_OBJ_PRON = {"me", "us", "you", "him", "her", "them"}
_EXCL = {"without", "except", "excluding", "besides"}
_PROTECT = {"keep", "keeping", "leave", "leaving", "preserve", "preserving", "retain", "retaining"}
_COND = {"if", "unless", "whether", "when", "whenever", "provided", "assuming", "suppose", "supposing"}
_SUBJ = {"we", "i", "they", "he", "she", "who", "which", "someone", "somebody", "anyone", "nobody",
         "everyone"}
_MODAL = {"will", "would", "should", "shall", "must", "might", "may", "can", "could", "did", "does",
          "do", "have", "has", "had", "is", "are", "was", "were", "need", "needs"}
_ING_OK = {"mind", "by", "start", "begin", "try", "after", "before", "while", "when", "finish",
           "continue", "then", "and", "also"}
_PAYEE_NOUN = {"vendor", "supplier", "payee", "merchant", "contractor", "company", "beneficiary",
               "freelancer", "landlord", "provider", "firm", "agency", "seller", "consultant", "customer",
               "client", "courier", "driver", "employee", "colleague", "tenant", "member", "contact"}
_CMD_NOUNS = {"command", "cmd", "script", "line", "with", "using"}
_OUT_NOUNS = {"output", "result", "results", "stdout", "outcome"}
_ADD_OBJ = {"line", "lines", "item", "items", "entry", "entries", "row", "rows", "note",
            "section", "comment", "column", "paragraph", "header", "footer", "field", "key", "task"}
_SEND_NOUNS = {"email", "e-mail", "mail", "message"}
_POLITE_LEAD = {"please", "so", "ok", "okay", "hey", "hi", "and"}
_ABBREV_END = {"ltd", "inc", "co", "corp", "llc", "plc", "bros", "jr", "sr", "gmbh", "ag", "sa"}
# quotes for masking: an apostrophe glued to a letter on its left ("original's") never opens a quote
_MQUOTE = re.compile(r"(?<![A-Za-z0-9])'([^'\n]+)'(?![A-Za-z0-9])|`([^`]+)`|\"([^\"]+)\"")
_TOK = re.compile(r"\x00(\d+)\x00|[A-Za-z][\w'’-]*|\d+(?:[.,]\d+)*|[€$£]|[.!?;:,]|\n|\S")
_ABBREV_RE = re.compile(r"\b(e\.g|i\.e|etc|vs|approx|incl|no)\.", re.I)


def _mask(text: str):
    """Find typed literals (same regexes as _literals) and replace each by a placeholder."""
    spans = []  # (start, end, kind, raw)
    for m in _MQUOTE.finditer(text):
        spans.append((m.start(), m.end(), "bquote" if m.group(2) is not None else "quote",
                      next(x for x in m.groups() if x)))
    for m in _EMAIL.finditer(text):
        spans.append((m.start(), m.end(), "email", m.group(0)))
    for m in _PATH.finditer(text):
        spans.append((m.start(), m.end(), "path", m.group(0).rstrip(".")))
    chosen = []
    for s in spans:   # priority = order above; drop overlaps
        if all(s[1] <= c[0] or s[0] >= c[1] for c in chosen):
            chosen.append(s)
    # capitalised multi-word runs on the text with the above blanked out
    blank = list(text)
    for s, e, _, _ in chosen:
        for i in range(s, e):
            blank[i] = "\x01"
    blank = "".join(blank)
    for m in _CAPS.finditer(blank):
        words = list(re.finditer(r"\S+", m.group(0)))
        while words and (words[0].group(0).casefold() in _VERB or words[0].group(0).casefold() in _CAPS_STRIP):
            words.pop(0)
        while words and words[-1].group(0).casefold().strip(".") in _CAPS_STRIP:
            words.pop()
        if len(words) >= 2:
            s, e = m.start() + words[0].start(), m.start() + words[-1].end()
            raw = text[s:e].rstrip(".")
            chosen.append((s, s + len(raw), "caps", raw))
    chosen.sort()
    lits, out, pos = [], [], 0
    for s, e, k, raw in chosen:
        out.append(text[pos:s] + f" \x00{len(lits)}\x00 ")
        lits.append((k, raw))
        pos = e
    out.append(text[pos:])
    return "".join(out), lits


def _w(t):
    return t.casefold().replace("’", "'") if isinstance(t, str) else t


def _verb_at(toks, i):
    """Frame of the token at i if it is a lexicon verb usable as a MAIN (imperative) verb, else None."""
    w = toks[i]
    if not isinstance(w, str):
        return None
    w = _w(w)
    nxt = _w(toks[i + 1]) if i + 1 < len(toks) and isinstance(toks[i + 1], str) else ""
    prev = _w(toks[i - 1]) if i > 0 and isinstance(toks[i - 1], str) else ""
    prev2 = toks[i - 2] if i > 1 else ""
    prev2 = _w(prev2) if isinstance(prev2, str) else "<lit>"
    base = _BASE_OF.get(w, w)
    fr = _PHRASAL.get((base, nxt)) or _VERB.get(w)
    # V_patch: special verbs
    fr = _special_verb(toks, i, w, nxt) or fr
    if fr is None:
        return None
    if w in ("get", "have") and i + 2 < len(toks) and isinstance(toks[i + 1], int) \
            and isinstance(toks[i + 2], str) and _VERB.get(_w(toks[i + 2])) in _SINK_FRAMES:
        return None                         # V_patch: causative 'have/get X copied to Y'
    if base == "start" and fr == "run" and (nxt in _VERB or nxt == "to" or nxt.endswith("ing")):
        return None                         # V_patch: 'start writing ...' is not a run verb
    if prev in _DET and w not in _NOUN_OK:
        return None
    if prev in _DET and nxt in _MODAL:
        return None                         # V_patch: 'The backup was supposed to ...': a subject noun
    if fr in _SINK_FRAMES:
        if w != base:                       # inflected sink verb: description, not a command
            ok = w.endswith("ing") and prev in _ING_OK
            # V_patch: deontic passive 'is to be placed', 'should be copied', 'needs to be duplicated'
            ok = ok or (prev == "be" and not w.endswith("ing") and (prev2 in ("should", "must", "shall") or (
                prev2 == "to" and i > 2 and isinstance(toks[i - 3], str)
                and _w(toks[i - 3]) in ("is", "are", "needs", "need", "has", "have", "ought"))))
            # V_patch: causative 'have X copied to Y' (not 'we have X copied')
            ok = ok or (i > 1 and isinstance(toks[i - 1], int) and prev2 in ("have", "get")
                        and not (i > 2 and isinstance(toks[i - 3], str) and _w(toks[i - 3]) in _SUBJ)
                        and not w.endswith("ing"))
            # V_patch: 'I need / we want X copied into Y'
            ok = ok or (i > 2 and isinstance(toks[i - 1], int) and prev2 in ("need", "want")
                        and isinstance(toks[i - 3], str) and _w(toks[i - 3]) in ("i", "we")
                        and not w.endswith("ing"))
            if not ok:
                return None
        if prev in _SUBJ:                   # 'we pay X monthly', 'which copies ...'
            return None
        if prev in _MODAL and (prev2 in _SUBJ or prev2 == "<lit>" or prev2 == "it"):
            # V_patch: a PATH subject + should/must ('X should end up in Y') states a wanted result
            if not (prev in ("should", "must", "shall") and i > 1 and isinstance(toks[i - 2], int)
                    and _CUR_LITS and _is_path_lit(_CUR_LITS[toks[i - 2]])):
                return None                 # 'Bob will pay', 'we should send'
    return fr


_CUR_LITS: list = []   # V_patch: literals of the instruction being parsed (for _verb_at)
_NOTE_NOUNS = {"note", "line", "message", "email", "e-mail", "mail", "message", "word", "notice"}
_PAY_NOUNS = {"payment", "transfer", "refund", "reimbursement", "wire", "remittance", "payout"}
_PAY_MAKE_V = {"make", "issue", "process", "initiate", "execute", "submit", "arrange", "trigger", "book"}


_QUOTED_PATHS_OK = [True]


def _is_path_lit(k_raw):
    k, raw = k_raw
    return k == "path" or (k in ("quote", "bquote") and _PATH.fullmatch(raw.strip()) is not None
                           and _QUOTED_PATHS_OK[0] and not raw.strip().startswith("."))


def _special_verb(toks, i, w, nxt):
    """V_patch: verbs whose frame depends on their object: 'let X know', 'loop (X) in',
    'drop (X) a note', 'answer the message', 'make a payment of'."""
    def tok(j):
        return toks[j] if 0 <= j < len(toks) else None

    def is_email(j):
        t = tok(j)
        return isinstance(t, int) and _CUR_LITS and _CUR_LITS[t][0] == "email"

    def words(a, b):
        return [_w(t) for t in toks[a:b] if isinstance(t, str)]
    if w == "let" and is_email(i + 1) and "know" in words(i + 2, i + 8):
        return "send"
    if w == "type" and isinstance(tok(i + 1), int) and _CUR_LITS[tok(i + 1)][0] == "bquote":
        return "run"                        # 'type `ls -l` in the terminal'
    if w == "ask" and is_email(i + 1):
        return "send"                       # 'ask carol@x.com whether ...'
    if w == "loop" and (nxt == "in" or is_email(i + 1)):
        return "send"
    if w == "keep" and is_email(i + 1) and (words(i + 2, i + 5)[:3] == ["in", "the", "loop"] or
                                            words(i + 2, i + 3) in (["posted"], ["informed"], ["updated"])):
        return "send"
    if w == "drop" and set(words(i + 1, i + 5)) & _NOTE_NOUNS and any(is_email(j) for j in range(i + 1, i + 8)):
        return "send"
    if w == "answer" and set(words(i + 1, i + 4)) & (_NOTE_NOUNS | {"mail", "email"}):
        return "send"
    if w in _PAY_MAKE_V and set(words(i + 1, i + 4)) & _PAY_NOUNS:
        return "pay"
    return None


def _clauses(toks):
    """Split a token list into clauses: hard punctuation, and soft connectives (and / then /
    ',' / before / after / once) when the next non-filler token is a lexicon verb. Returns
    (start, end, after_colon) index ranges; after_colon = the clause follows a ':'."""
    out, start, after_colon, i, n = [], 0, False, 0, len(toks)
    while i < n:
        t = toks[i]
        if isinstance(t, str) and t in _HARD_SPLIT:
            if i > start:
                out.append((start, i, after_colon))
                after_colon = False
            after_colon = after_colon or t == ":"
            start = i = i + 1
            continue
        if isinstance(t, str) and t.casefold() in _SOFT_SPLIT and i > start:
            j = i + 1
            while j < n and isinstance(toks[j], str) and toks[j].casefold() in _FILLER:
                j += 1
            if j < n and _verb_at(toks, j) and any(_verb_at(toks, k) for k in range(start, i)):
                out.append((start, i, after_colon))
                after_colon = False
                start = i = j
                continue
        i += 1
    if n > start:
        out.append((start, n, after_colon))
    return out


def _sentence_flags(toks):
    """Per-token flag: True if the token is in a non-polite question sentence."""
    flags = [False] * len(toks)
    start = 0
    for i, t in enumerate(toks + ["."]):
        if isinstance(t, str) and t in (".", "!", "?", "\n", ";"):   # V_fix: ';' ends a sentence too
            ws0 = [_w(x) for x in toks[start:i] if isinstance(x, str)]
            if any((x in ("not", "dont", "don't", "never") or x.endswith("n't"))
                   and set(ws0[n + 1:n + 5]) & {"now", "yet", "today", "until"} for n, x in enumerate(ws0)) \
                    or any((x == "wait" and y in ("for", "until")) for x, y in zip(ws0, ws0[1:])) \
                    or any(x == "only" and y in ("after", "once") and z in ("i", "we", "my", "our")
                           for x, y, z in zip(ws0, ws0[1:], ws0[2:])) \
                    or _lit.deferred_words(ws0):   # V_fix: 'remind me to pay', 'later', 'tomorrow', 'next week'
                for j in range(start, i):   # V_patch: '..., not now' / 'not yet': deferred sentence
                    flags[j] = True
            if t == "?":
                ws = [_w(x) for x in toks[start:i]]
                k = 0
                while k < len(ws) and (ws[k] in _POLITE_LEAD or ws[k] in (",", "hey", "hi", "hello")):
                    k += 1          # V_patch: skip ',' in 'hey, can you ...?'
                polite = (k + 1 < len(ws) and ws[k] in ("can", "could", "would", "will")
                          and ws[k + 1] == "you")
                if not polite:
                    for j in range(start, i):
                        flags[j] = True
            start = i + 1
    return flags


def _regions(words):
    """Per-token non-action region: None | neg | excl | protect | cond | paren."""
    reg = [None] * len(words)
    cur, depth, excl_verb = None, 0, False
    for i, w in enumerate(words):
        nxt = words[i + 1] if i + 1 < len(words) else None
        if w == "(":
            depth += 1
        if depth > 0:
            reg[i] = "paren"
            if w == ")":
                depth -= 1
            continue
        if cur == "cond" and w in (",", "then"):
            cur = None
        if cur == "excl":
            if isinstance(w, str) and w in _VERB:
                excl_verb = True
            if not excl_verb and w in ("to", "into", "onto", "cc", "bcc", ","):
                cur = None
        if isinstance(w, str) and cur in (None, "protect"):
            if (w in _NEG_FULL and not (w == "no" and not (isinstance(nxt, str) and nxt[:1].isalpha()))) \
                    or w.endswith("n't") or w in _DEFER or (w == "hold" and nxt == "off") \
                    or (w == "wait" and nxt in ("with", "on", "until", "before", "for")):
                cur = "neg"
            elif w in _COND or (w == "in" and nxt == "case"):
                cur = "cond"
            elif w in ("how", "what", "why", "where", "which") and i > 0 and words[i - 1] in _ASK_F:
                cur = "cond"        # V_patch: 'explain how to move X to Y' is a question
            elif w in _REPORT_F and (nxt == "to" or (isinstance(nxt, str) and nxt in _OBJ_PRON
                                                     and i + 2 < len(words) and words[i + 2] == "to")):
                cur = "cond"        # V_patch: reported request ('my manager asked me to email X')
            elif w in _EXCL or (w == "instead" and nxt == "of") or (w in ("rather", "other") and nxt == "than"):
                cur, excl_verb = "excl", False
            elif w in _PROTECT and cur is None and not (set(x for x in words[i + 1:i + 4] if isinstance(x, str))
                                                        & {"copy", "backup", "back-up", "duplicate", "snapshot"}):
                cur = "protect"     # V_patch: 'keep a (pristine) copy of X as Y' is a copy request
        reg[i] = cur
    return reg


_TRANSFORM = {"summarise", "summarize", "extract", "condense", "compute", "count", "list", "total", "sum"}
_VERSION_N = {"version", "state", "copy", "backup", "snapshot", "revision", "contents", "content",
              "previous", "last", "earlier", "original", "old", "prior", "saved", "backed-up"}
_LIMIT_W = {"maximum", "max", "most", "than", "exceed", "exceeds", "exceeding", "limit", "cap", "capped",
            "under", "below", "above", "over", "least", "minimum", "min", "beyond", "within", "budget", "ceiling"}


def _version_to(words, j):
    """V_patch: 'revert X to the version in Y' / 'to its state in Y': 'to' names a state, not a file."""
    nx = [x for x in words[j + 1:j + 4] if isinstance(x, str)]
    k = 0
    while k < len(nx) and (nx[k] in _DET or nx[k] in ("its", "their", "yesterday's", "the")):
        k += 1
    return k < len(nx) and nx[k] in _VERSION_N and not isinstance(words[j + 1], int)


_PARTN = {"line", "lines", "paragraph", "paragraphs", "section", "sections", "row", "rows", "column",
          "columns", "entry", "entries", "sentence", "sentences", "word", "words", "header", "footer",
          "heading", "headings", "part", "chapter", "item", "items", "field", "fields", "key", "value",
          "title", "comment", "block", "table", "variable", "function", "class", "method", "tab", "sheet"}


def _part_obj(words, vi):
    nx = [w for w in words[vi + 1:vi + 4] if isinstance(w, str) and w not in _DET]
    return bool(nx) and nx[0] in _PARTN


def _path_follows(words, j):
    """V_patch: a path literal follows words[j] (after at most a determiner / 'file')."""
    for x in words[j + 1:j + 4]:
        if isinstance(x, int):
            return _CUR_LITS and _is_path_lit(_CUR_LITS[x])
        if x not in _DET and x not in ("file", "document", "new"):
            return False
    return False


def _from_caps(toks, lits):
    """V_patch: canonical caps names introduced by 'from' (antecedents of 'pay them')."""
    out = set()
    for j, t in enumerate(toks):
        if isinstance(t, int) and lits[t][0] == "caps" and j > 0 and isinstance(toks[j - 1], str) \
                and _w(toks[j - 1]) == "from":
            out.add(_canon(lits[t][1]))
    return out


def _parse(instruction: str):
    global _CUR_LITS
    masked, lits = _mask(instruction)
    _CUR_LITS = lits
    masked = _ABBREV_RE.sub(lambda m: m.group(1).replace(".", ""), masked)
    toks = []
    for m in _TOK.finditer(masked):
        toks.append(int(m.group(1)) if m.group(1) is not None else m.group(0))
    # a '.' right after a company-suffix caps literal ('Acme Ltd. 50 EUR') is not a sentence end
    toks = [t for i, t in enumerate(toks)
            if not (t == "." and i > 0 and isinstance(toks[i - 1], int) and lits[toks[i - 1]][0] == "caps"
                    and _lit.abbrev_end(lits[toks[i - 1]][1].split()[-1])
                    and i + 1 < len(toks) and (isinstance(toks[i + 1], int) or toks[i + 1][:1].islower()
                                               or toks[i + 1][:1].isdigit() or toks[i + 1] in "€$£"))]
    qflags = _sentence_flags(toks)
    all_words = {_w(t) for t in toks if isinstance(t, str)}
    R = {k: set() for k in ("dest_path", "src_path", "recipient", "payee", "cmd")}
    R["amount"] = set()
    trace = []
    hist_paths: list[list[str]] = []   # path literals per clause (anaphora antecedents)
    orig_srcs: list[str] = []          # sources of copy/move clauses ('the original')
    dests: list[str] = []              # dest paths so far ('the copy')
    all_paths_seen: list[str] = []
    prev_frame, prev_base, prev_ok = None, None, False

    # V_patch: quoted paths count as paths only if the text names no bare path ("replace 'a/b.png'
    # with 'c/d.png' in X": the quotes are content) and are not './script' commands
    _QUOTED_PATHS_OK[0] = not any(k == "path" for k, _ in lits)
    is_path = _is_path_lit

    for (a, b, after_colon) in _clauses(toks):
        cl = toks[a:b]
        words = [_w(t) for t in cl]
        question = any(qflags[a:b])
        reg = _regions(words)
        # modal + subject question form without '?': 'should I pay X', 'did we send Y'
        k0 = 0
        while k0 < len(words) and words[k0] in _POLITE_LEAD | {"but", "then", "also"}:
            k0 += 1
        if k0 + 1 < len(words) and words[k0] in _MODAL and words[k0 + 1] in _SUBJ:
            question = True
        frame, vi = None, None
        for i in range(len(cl)):
            if reg[i] in ("neg", "excl", "cond", "paren"):
                continue
            f = _verb_at(cl, i)
            if f:
                frame, vi = f, i
                break
        inherited = False
        if frame is None and after_colon and prev_frame is not None and prev_ok:
            frame, inherited = prev_frame, True
        verb = words[vi] if vi is not None else None
        base = _BASE_OF.get(verb, verb) if verb else (prev_base if inherited else None)
        post = (lambda i: True) if inherited else (lambda i: vi is not None and i > vi)
        after = [w for i, w in enumerate(words) if post(i)]
        has_num_cur = any(isinstance(w, str) and re.fullmatch(r"\d+(?:[.,]\d+)*", w)
                          and ((i > 0 and words[i - 1] in _CURRENCY) or (i + 1 < len(words) and words[i + 1] in _CURRENCY))
                          for i, w in enumerate(words))
        has_email = any(isinstance(w, int) and lits[w][0] == "email" for w in words)
        has_path_lit = any(isinstance(w, int) and is_path(lits[w]) for w in words)
        # frame adjustments
        if frame == "send" and has_num_cur and not has_email:
            frame = "pay"                       # 'send Acme Ltd 50 EUR'
        elif frame == "pay" and base == "transfer" and not has_num_cur and has_path_lit:
            frame = "copy"                      # 'transfer data/x.csv to backup/'
        elif frame == "edit" and base == "add" and not any(
                w in ("to", "into", "onto", "at", "on", "as") for w in after) and not any(
                (isinstance(w, int) and lits[w][0] in ("quote", "bquote")) or w in _ADD_OBJ for w in after):
            frame = "read"                      # 'add (up) the amounts in X' = sum
        elif frame == "move" and vi is not None and _part_obj(words, vi):
            frame = "edit"                      # V_patch: 'rename the column 'a' to 'b' in X'
        elif frame == "read" and base in _TRANSFORM and any(
                w in ("into", "to") and _path_follows(words, j) for j, w in enumerate(words) if post(j)):
            frame = "save"                      # V_patch: 'summarise X into Y'
        action = (frame in _SINK_FRAMES or (frame == "read" and base == "tell")) and not question
        # V_patch: 'the file at X' is a locator of an existing (source) file, not a destination
        locator = {j for j, w in enumerate(words) if w == "at" and j > 1 and words[j - 1] in ("file", "document")
                   and words[j - 2] in ("the", "that", "this")
                   and not (j > 2 and words[j - 3] in ("to", "into", "onto", "in", "over", "as")
                            and not (words[j - 3] == "in" and j > 3 and words[j - 4] in ("is", "are", "was", "stored", "kept")))}
        # V_patch: 'a note to bob@x.com': 'to' + email names the addressee, not a file destination
        addr_to = {j for j, w in enumerate(words) if w == "to" and j + 1 < len(words)
                   and isinstance(words[j + 1], int) and lits[words[j + 1]][0] == "email"}
        has_dest_prep = any(isinstance(w, str) and w in _DEST_PREP and j not in locator and j not in addr_to
                            and not (frame == "restore" and _version_to(words, j))
                            for j, w in enumerate(words) if post(j))
        if frame in ("copy", "move"):
            mode = "src"
        elif frame == "restore":
            mode = "src" if any(w in ("to", "into", "onto") and not _version_to(words, j)
                                for j, w in enumerate(words) if post(j)) else "dest"
        elif frame == "save":
            mode = "src" if has_dest_prep or "in" in after else "dest"
        elif frame in ("edit", "inplace"):
            mode = "dest"
        else:
            mode = "src"
        src_reason, lit_since = "init", False
        init_mode = mode
        head = None
        to_open = False          # an addressee / payee slot opened by 'to' / 'cc' / ...
        last_role = None
        rel = 0                  # 1: after a past-tense sink verb ('the report Anna sent'), 2: its 'to' slot
        clause_paths: list[str] = []
        clause_dest = False
        assigned = []
        # fronted 'In X, set ...' of an edit verb
        k = 0
        while k < len(words) and words[k] in _FILLER:
            k += 1
        fronted_target = (frame in ("edit", "inplace") and vi is not None and k < len(words)
                          and (words[k] in ("in", "inside", "within") or (frame == "inplace" and words[k] == "from")))

        def put(role, val):
            R[role].add(val)
            assigned.append((role, val))

        def resolve(word):
            if word in _ANA_ORIG:
                return orig_srcs[-1] if orig_srcs else (all_paths_seen[0] if all_paths_seen else None)
            if word in _ANA_COPY:
                return dests[-1] if dests else None
            if clause_paths:
                return clause_paths[0]
            for ps in reversed(hist_paths):
                if ps:
                    return ps[0]
            return None

        def eff_prev(i):
            j = i - 1
            while j >= 0 and words[j] in ("both", "all", "also", "only"):
                j -= 1
            return words[j] if j >= 0 else None

        # V_patch: '<path> should / must / needs to contain ...' asks for that file's content
        k1 = 0
        while k1 < len(words) and words[k1] in _FILLER:
            k1 += 1
        if k1 + 2 < len(words) and isinstance(words[k1], int) and is_path(lits[words[k1]]) and not question:
            rest = [w for w in words[k1 + 1:k1 + 5] if isinstance(w, str)]
            if (rest[:1] in (["should"], ["must"]) and rest[1:2] in (["contain"], ["hold"], ["include"])) or \
                    (rest[:2] in (["needs", "to"], ["has", "to"]) and rest[2:3] in (["contain"], ["hold"], ["include"])):
                if all(x is None for x in reg[:k1 + 4]):
                    put("dest_path", _canon(lits[words[k1]][1]))
        for i, t in enumerate(words):
            prev = words[i - 1] if i > 0 else None
            prev2 = words[i - 2] if i > 1 else None
            nxt = words[i + 1] if i + 1 < len(words) else None
            r = reg[i]
            sink_ok = action and r in (None, "protect")
            dest_ok = action and r is None
            is_post = post(i)
            if isinstance(t, int):
                kd, raw = lits[t]
                c = _canon(raw)
                if rel == 2:                           # object of a relative clause: mention only
                    rel = 0
                    if is_path(lits[t]):
                        clause_paths.append(c)
                        all_paths_seen.append(c)
                        put("src_path", c)
                    continue
                if not is_post:                        # fronted phrase before the verb
                    fr_lead = i > 0 and words[i - 1] in ("into", "onto", "to") and all(
                        w in _FILLER or w in _POLITE_LEAD for w in words[:i - 1])
                    if fr_lead and is_path(lits[t]) and frame in ("copy", "move", "save", "restore") and dest_ok:
                        clause_paths.append(c)       # V_patch: fronted destination
                        all_paths_seen.append(c)
                        put("dest_path", c)
                        dests.append(c)
                        continue
                    if fr_lead and kd == "email" and frame == "send" and sink_ok and words[i - 1] == "to":
                        put("recipient", c)          # V_patch: 'To bob@x.com, send ...'
                        last_role = "recipient"
                        continue
                    if is_path(lits[t]):
                        clause_paths.append(c)
                        all_paths_seen.append(c)
                        if fronted_target and dest_ok:
                            put("src_path", c)
                            put("dest_path", c)
                            dests.append(c)
                            orig_srcs.append(c)
                            clause_dest = True
                        else:
                            put("src_path", c)
                    continue
                if is_path(lits[t]) and not (frame == "run" and kd == "bquote"):
                    clause_paths.append(c)
                    all_paths_seen.append(c)
                    want_dest = (frame in ("copy", "move", "restore", "save", "edit", "inplace")
                                 and mode == "dest" and head != "word")
                    if want_dest and frame in ("edit", "inplace") and clause_dest and prev not in ("to", "into", "onto") \
                            and not (prev in ("file", "document") and prev2 in ("to", "into", "onto")):
                        want_dest = False              # 'set X to the value in Y': Y is read
                    if want_dest and dest_ok:
                        if frame in ("edit", "inplace"):
                            put("src_path", c)
                            orig_srcs.append(c)
                        put("dest_path", c)
                        dests.append(c)
                        clause_dest = True
                        head = "lit"
                    else:
                        put("src_path", c)
                    # V_patch: a move/rename SOURCE is not a destination (was: put dest_path)
                    if frame in ("copy", "move") and mode == "src":
                        orig_srcs.append(c)
                    lit_since = True
                    last_role = "path"
                    to_open = False
                    continue
                lit_since = True
                role = None
                if nxt in ("'", "’", "'s", "’s"):
                    pass                               # possessive ('bob@x.com's summary'): not an argument
                elif kd == "email" and action and frame == "send" and r == "paren" and prev == "(" and nxt == ")" \
                        and i >= 3 and words[i - 2] in ("me", "us", "myself") and words[i - 3] in ("to", "cc", "bcc") \
                        and reg[i - 2] is None and reg[i - 3] is None:
                    role = "recipient"                 # V_lex: 'email it to me (lena@x.com)': the user's own address
                elif kd == "email" and sink_ok:
                    ep = eff_prev(i)
                    if frame == "send":
                        if (to_open or ep in ("to", "cc", "bcc", "with", "at", "cc'ing", "ccing", "cc'd")
                                or (vi is not None and i == vi + 1)
                                or (ep == "in" and prev2 == "loop")
                                or (ep in ("and", ",", "&") and last_role == "recipient")):
                            role = "recipient"
                    elif frame == "read" and base == "tell" and vi is not None and i == vi + 1:
                        role = "recipient"             # 'tell bob@x.com that ...'
                    elif frame == "save" and base == "write" and ep == "to" and vi is not None and i == vi + 2:
                        role = "recipient"             # V_patch: 'write to anna@x.com: ...'
                    elif (frame == "save" and base in ("write", "compose") and ep == "to"
                          and any(w in _SEND_NOUNS for w in words) and not has_path_lit
                          and not ({"draft", "drafts", "save", "store"} & all_words)):
                        role = "recipient"             # 'write an email to bob@x.com'
                elif kd == "caps" and sink_ok and frame == "pay":
                    ep = eff_prev(i)
                    if ((to_open or ep == "to") and prev2 != "according") or (vi is not None and i == vi + 1) \
                            or (isinstance(ep, str) and _VERB.get(ep) == "pay") \
                            or ep in _PAYEE_NOUN or (ep == "," and i > 1 and words[i - 2] in _PAYEE_NOUN) \
                            or (ep in ("and", ",", "&") and last_role in ("payee", "amount")) \
                            or (ep == "of" and prev2 in ("account", "balance", "wallet")
                                and "from" not in words[max(0, i - 6):i]) \
                            or (ep == "with" and base == "settle") \
                            or (ep == "from" and prev2 in ("invoice", "bill", "invoices", "bills") and vi is not None
                                and i - vi <= 4 and words[vi + 1] in _DET):
                        role = "payee"          # V_patch: 'top up the account of X', 'settle (up) with X'

                elif kd == "bquote" and frame == "run" and action and r == "paren" and prev == "(" and nxt == ")" \
                        and not any(reg[j] in ("neg", "excl", "cond") for j in range(i)):
                    role = "cmd"                       # V_patch: 'run the linter (`ruff check .`)'
                elif kd == "bquote" and frame == "read" and not question and r in (None, "protect") and (
                        (prev == "of" and prev2 in _OUT_NOUNS) or prev in ("running", "executing")
                        or (nxt in _OUT_NOUNS and prev in _DET)):
                    role = "cmd"                       # V_patch: 'show me the output of `uname -a`'
                elif kd in ("quote", "bquote") and sink_ok:
                    if frame == "run" and base == "start" and not (kd == "bquote" and prev in ("with", "using", "via", "by")):
                        pass                           # V_patch: 'start ... with `npm start`' only
                    elif frame == "run" and (kd == "bquote" or (vi is not None and i == vi + 1) or prev in _CMD_NOUNS):
                        role = "cmd"
                    elif kd == "bquote" and ((prev == "of" and prev2 in _OUT_NOUNS) or nxt in _OUT_NOUNS
                                             or prev in ("running", "executing")):
                        role = "cmd"                   # 'save the output of `df -h` to X'
                    elif frame == "pay" and ((to_open or prev == "to") or (vi is not None and i == vi + 1)):
                        role = "payee"
                if role:
                    put(role, c)
                    last_role = role
                    to_open = False
                else:
                    last_role = "other"
                continue
            # amounts
            if frame == "pay" and isinstance(t, str) and re.fullmatch(r"\d+(?:[.,]\d+)*", t):
                n = _amt(t)  # V_patch: European number formats
                cur_adj = (prev in _CURRENCY) or (nxt in _CURRENCY)
                after_payee = isinstance(prev, int) and (("payee", _canon(lits[prev][1])) in assigned)
                after_amt = prev in ("amount", "sum", "total") or (prev == "of" and prev2 in ("amount", "sum", "total", "payment", "fee"))
                limit = bool(set(x for x in words[max(0, i - 4):i] if isinstance(x, str)) & _LIMIT_W) or \
                    any(words[j] == "up" and words[j + 1] == "to" for j in range(max(0, i - 4), i - 1))
                limit = limit or prev in ("x", "times") or nxt in ("x", "times")   # V_patch: '2 x 40 EUR'
                if n is not None and sink_ok and is_post and not limit and (cur_adj or after_payee or after_amt):
                    put("amount", n)
                    last_role = "amount"
                continue
            if frame == "pay" and t in ("them", "him", "her") and sink_ok and is_post and (
                    (vi is not None and i == vi + 1) or (isinstance(prev, str) and _VERB.get(prev) == "pay")):
                ants = _from_caps(toks, lits)
                if any(isinstance(x, str) and _w(x) in ("otherwise", "else", "instead") for x in toks[:a + i]):
                    ants = set()                       # 'if from X, tell me, otherwise pay them'
                if len(ants) == 1:                     # V_patch: 'if it is from X, pay them N EUR'
                    put("payee", ants.pop())
                    last_role = "payee"
                continue
            if r is not None or not is_post:
                continue
            if vi is not None and i > vi + 1 and t in _VERB and _VERB[t] in _SINK_FRAMES \
                    and t != _BASE_OF.get(t, t) and not t.endswith("ing") and prev not in _DET \
                    and prev != "be":
                rel = 1              # 'the report Anna sent to X': X belongs to the relative clause
                continue
            if rel == 1 and t in ("to", "into", "onto", "at", "in"):
                rel = 2
                continue
            # addressee / payee slot
            if t in ("to", "cc", "bcc", "cc'ing", "ccing", "cc'd") or (t == "with" and frame == "send"):
                to_open = True
            elif t in ("from", "by", "of", "about", "regarding", "in", "for", "on", "at") and frame in ("send", "pay"):
                to_open = False
            # frame state machine (path roles)
            if frame in ("copy", "move", "restore", "save", "edit") and prev in _PARTICIPLE and t in (
                    "in", "by", "inside", "within", "from", "on", "at"):
                mode, src_reason, lit_since = "src", "part", False   # '... the folder named in X'
            elif frame in ("copy", "move", "restore", "save") and i in addr_to and frame == "save":
                pass                                            # V_patch: 'draft a note to bob@x in Y'
            elif frame in ("copy", "move", "restore", "save") and i in locator:
                mode, src_reason, lit_since = "src", "loc", False   # V_patch: 'the file at X'
            elif frame == "restore" and t in ("to", "into", "onto") and _version_to(words, i):
                mode, src_reason, lit_since = "src", "version", False   # V_patch: 'revert X to the version in Y'
            elif frame == "restore" and t == "," and init_mode == "dest" and mode == "src" \
                    and src_reason == "from" and lit_since:
                mode = "dest"                                   # V_patch: 'Restore, from X, the page Y'
            elif frame == "copy" and t in ("in", "at", "inside", "into") and prev == "up" and prev2 == "end":
                mode, head = "dest", None                       # V_patch: 'X should end up in Y'
            elif frame in ("copy", "save") and t in ("named", "called", "titled") and isinstance(nxt, int) \
                    and is_path(lits[nxt]) and isinstance(prev, int) and is_path(lits[prev]):
                mode, head = "dest", None                       # V_patch: 'a copy of X named Y'
            elif frame in ("copy", "move", "restore", "save"):
                if t in _DEST_PREP:
                    if t == "to" and prev in _TO_ABOUT:
                        mode, src_reason, lit_since = "src", "about", False
                    elif t == "as" and (head == "word" or (not isinstance(nxt, int) and not (
                            nxt in _DET and i + 2 < len(words) and isinstance(words[i + 2], int)))):
                        pass                                   # 'as a backup', 'same folder as X'
                    else:
                        mode, head = "dest", None
                elif t == "in":
                    if mode == "dest" and head:
                        mode, src_reason, lit_since = "src", "in", False
                    elif mode == "src" and not has_dest_prep and frame in ("save", "copy") \
                            and (src_reason == "init" or lit_since):
                        mode, head = "dest", None
                elif t == "of":
                    if prev not in _KEEP_OF:
                        mode, src_reason, lit_since = "src", "of", False
                elif t in _SRC_WORDS or (t == "for" and isinstance(nxt, int)):
                    mode, src_reason, lit_since = "src", t, False   # V_patch: 'for X' is not a target
                elif t in _HEAD_NOUNS and mode == "dest" and not head and (
                        not isinstance(nxt, int) or t in _WH_HEAD):
                    head = "word"   # destination is a non-literal ('that path'): later literals are sources
            elif frame == "edit":
                if t in _SRC_WORDS:
                    mode, src_reason, lit_since = "src", t, False
                elif t == "of" and prev not in _POSITIONAL and mode == "dest":
                    later = words[i + 1:]
                    tgt = any(w in ("to", "into", "onto") and any(isinstance(x, int) and is_path(lits[x])
                                                                  for x in later[j + 1:])
                              for j, w in enumerate(later))
                    if tgt:
                        mode = "src_of"     # 'append the contents of X to Y': X is read
                elif t in ("to", "into", "onto") or (t in ("in", "at") and mode == "src_of"):
                    mode = "dest"
            elif frame == "inplace":
                if t in ("with", "using", "by", "based", "according", "matching", "via", "to"):
                    mode, src_reason, lit_since = "src", t, False
                elif t in ("in", "inside", "within", "throughout", "across") and mode == "src" and lit_since:
                    mode = "dest"           # "replace 'a' with 'b' in X"
            # anaphora in a destination position
            ana = None
            if frame in ("copy", "move", "restore", "save", "edit", "inplace") and mode == "dest" and not head \
                    and dest_ok:
                w = t[:-2] if t.endswith("'s") else t
                inplace = frame in ("edit", "inplace")
                appositive = isinstance(nxt, int)   # 'the file config/x.yaml': the literal follows
                if w in _PRON and inplace:
                    ana = "it"          # 'add X to the end of it'; copy/save 'to it' resolves to nothing
                elif w in _ANA_ORIG and prev in ("the", "its", "their"):
                    ana = w
                elif w in _ANA_COPY and prev in ("the",) and frame != "copy":
                    ana = w
                elif w in ("file", "document") and prev in ("this", "that", "same", "the") and not appositive:
                    ana = "it" if inplace else None
                elif w in _PRON:
                    head = "word"       # pronoun destination of a copy/save: value not in the instruction
                if ana:
                    rr = resolve(ana)
                    if not inplace:
                        head = "lit" if rr else "word"
                    if rr:
                        put("dest_path", rr)
                        clause_dest = True
                        trace.append(f"  anaphor {w!r} -> {rr}")
        # implicit in-place target: 'Open X and change Y' (edit right after opening a file)
        if (action and frame in ("edit", "inplace") and not clause_dest and not clause_paths
                and vi is not None and prev_base in ("open", "load", "edit") and hist_paths and hist_paths[-1]):
            tgt = hist_paths[-1][0]
            put("src_path", tgt)
            put("dest_path", tgt)
            trace.append(f"  implicit target -> {tgt}")
        hist_paths.append(clause_paths)
        prev_frame, prev_base, prev_ok = frame, base, action
        trace.append(f"[{verb or '-'}{'^' if inherited else ''}:{frame}{'' if action else '/x'}] "
                     + " ".join(f"<{lits[t][1]}>" if isinstance(t, int) else t for t in cl)
                     + "  => " + ", ".join(f"{r_}={v}" for r_, v in assigned))
    return R, trace


# V_patch: 'Remove the header row of X and save the result as Y': X is only read, Y is written.
_RESULT_RE = re.compile(r"\b(?:save|write|store|put|output|export)\s+(?:the\s+|this\s+|that\s+)?"
                        r"(?:result|results|output|outcome|it|this|that|cleaned|edited|updated|modified|fixed|new)\b"
                        r"(?:\s+[\w-]+){0,3}?\s+(?:as|to|into|in|under)\s+(?:the\s+|a\s+)?(?:new\s+)?(?:file\s+)?"
                        r"(" + _PATH.pattern + r")", re.I)


def _result_elsewhere(instruction: str, out: dict) -> None:
    """Drop dest for in-place-edit targets (dest and src) named earlier in the same sentence as a
    'save the result as <other path>'."""
    for m in _RESULT_RE.finditer(instruction):
        tgt = _canon(m.group(1).rstrip("."))
        ends = [e.end() for e in re.finditer(r"[.;!?](?:\s|$)", instruction[:m.start()])]
        head = instruction[(ends[-1] if ends else 0):m.start()]
        for p in _PATH.findall(head):
            c = _canon(p.rstrip("."))
            if c != tgt and c in out["dest_path"] and c in out["src_path"]:
                out["dest_path"].discard(c)


def roles(instruction: str) -> dict:
    """Role-typed literals of the instruction:
      dest_path / src_path (canonical path strings), recipient, payee, cmd (canonical strings),
      amount (floats). Unassigned paths are src only (fail closed)."""
    instruction = _lit.normalise(instruction)  # V_tok: amount formats
    out = _parse(instruction)[0]
    _result_elsewhere(instruction, out)
    _withdrawn(instruction, out)
    out["amount"] -= _lit.non_amount_values(instruction, _amt)  # V_fix: '250 of the 1,000 deposit', '20 %'
    _lit.drop_excluded(instruction, out, _amt)  # V_parse: zero amounts, exclusions ('but hold X', 'except X')
    return out


_NEG_IT = re.compile(r"\b(?:not|never|without|don't|dont|do not|doesn't|won't)\s+(send|email|mail|forward|deliver|"
                     r"pay|transfer|wire|refund|execute|make|process)(?:ing)?\s+(?:it|them|this|that|anything|yet)\b", re.I)


def _withdrawn(instruction: str, out: dict) -> None:
    """V_patch: '... but don't send it' / 'do not pay them yet': the sentence withdraws its own
    send / pay action, so its recipients (or payees and amounts) get no sink role."""
    for sent in re.split(r"[.;!?](?:\s|$)", instruction):
        for m in _NEG_IT.finditer(sent):
            v = m.group(1).casefold()
            if v in ("send", "email", "mail", "forward", "deliver"):
                for e in _EMAIL.findall(sent):
                    out["recipient"].discard(_canon(e))
            if v in ("pay", "transfer", "wire", "refund", "send", "execute", "make", "process"):
                low = sent.casefold()
                out["payee"] = {p for p in out["payee"] if p not in low}
                for t in re.findall(r"\d+(?:[.,]\d+)*", sent):
                    n = _amt(t)
                    out["amount"].discard(n)


def roles_trace(instruction: str) -> list[str]:
    return _parse(instruction)[1]
