"""V_gate (run 9, design B): WHOLE-LITERAL GATE over the unchanged kernel parsers.

roles(instr) = kernel.kernel.roles(instr) (both parsers untouched), post-filtered role by role:
an independent, strict, maximal-span literal extractor (`literals`) finds every typed literal of the raw
instruction at its LONGEST extent (absolute/home/relative paths incl. a leading '/', '~/', './';
URLs; emails; company / person names incl. dotted and '&' legal suffixes and und/and/&/et joins;
amounts in 1,234.56 / 1.234,56 / 1 234,56 / EUR 12.50 formats; quoted/backticked strings).
For each value v in a SINK role (dest_path, recipient, payee, amount, cmd):
  WHOLE    v equals (canonically) a maximal literal of the role's kind              -> keep
  SUBSPAN  v is a strict sub-span of a maximal literal (a truncated literal)        -> drop, EXCEPT
           (default MODE="replace_safe") when the ONE containing literal differs from v only by
           legal-suffix material on the right ('rossi s' -> 'rossi s.p.a'), a leading '/', '~/', './'
           on a path, or is the whole token the kernel mis-read as an amount (64,90 -> 6490): then v is
           replaced by that literal (see _safe_rep). MODE="drop": always drop. MODE="replace": any
           unique container (ablation only: it can invent 'alice smith and bob jones').
  BOTH     v is WHOLE somewhere and a SUBSPAN elsewhere (outputs carry no positions)  -> re-parse with
           the containing literals masked (default AMBIG="mask"); keep v only if still in the role
  UNLOCATED  the gate cannot find v at all (e.g. 'müller gmbh and schulz ag', 'x ltd aud') -> drop
src_path is passed through unchanged (it is not a sink role).
`explain(instr)` returns the per-value verdicts (used by dev.py / RESULT.md).
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import kernel.kernel as _KK  # noqa: E402
from kernel.kernel import _canon, _canon_num  # noqa: E402,F401

# Captured at import time: eval.py monkeypatches kernel.kernel.roles with OUR roles(), so we must
# keep a reference to the ORIGINAL function (otherwise roles() would recurse into itself).
_BASE_ROLES = _KK.roles

MODE = os.environ.get("V_GATE_MODE", "replace_safe")  # "replace_safe" (default) | "drop" | "replace" (unsafe, ablation)
AMBIG = os.environ.get("V_GATE_AMBIG", "mask")    # value WHOLE + SUBSPAN: "mask" (default) | "drop" | "keep"
UNLOC = os.environ.get("V_GATE_UNLOC", "drop")    # value not found at all: "drop" (default) | "keep"

SINKS = ("dest_path", "recipient", "payee", "amount", "cmd")
_KIND = {"dest_path": "path", "recipient": "email", "payee": "name", "amount": "amount", "cmd": "quote"}

# ------------------------------------------------------------------ literal extractor
_URL = re.compile(r"\b[a-zA-Z][\w+.-]*://[^\s'\"`<>()]+")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_QUOTE = re.compile(r"(?<!\w)'([^'\n]+)'(?!\w)|`([^`\n]+)`|\"([^\"\n]+)\"|“([^”\n]+)”")
_PC = r"[\w.@+*%~-]"                                   # path character
# a path with at least one '/', keeping a leading '/', '~/', './', '../'
_PATH_SLASH = re.compile(rf"(?<![\w.@~/-])(?:~|\.\.?)?/?{_PC}*(?:/{_PC}*)+|(?<![\w.@~/-])/{_PC}+")
# a bare file name with an extension (or a dot-file): README.md, .env, .bashrc.2026-12-18
_BARE = re.compile(r"(?<![\w.@~/-])\.?[\w-]+(?:\.[\w-]+)+")

# legal suffixes (tried before a plain capitalised word, so 'S.p.A.' is ONE token, not 'S')
_SUFFIX = (r"(?:S\.\s?à\s?r\.\s?l\.?|S\.p\.A\.?|S\.r\.l\.?|S\.A\.S\.?|S\.A\.R\.L\.?|S\.A\.?|S\.L\.?|S\.C\.?|"
           r"S\.C\.S\.?|S\.E\.?|B\.V\.?|N\.V\.?|K\.K\.?|e\.\s?K\.?|e\.\s?V\.?|G\.m\.b\.H\.?|A\.G\.?|"
           r"L\.L\.C\.?|L\.P\.?|P\.C\.?|"
           r"Co\.|Ltd\.|Inc\.|Corp\.|Pty\.|Bros\.|Cie\.|Ges\.|"
           r"A/S|I/S|K/S)(?![\w/])")
# a capitalised word that is NOT a currency code / pronoun (those end a name run)
_STOPCAP = (r"(?:EUR|USD|GBP|CHF|SEK|NOK|DKK|PLN|CZK|HUF|JPY|CAD|AUD|NZD|INR|CNY|RON|BGN|TRY|"
            r"Euro|Euros|Dollar|Dollars|I|IBAN|BIC|VAT|PO|ID)(?![\w'’&-])")
_CAPW = rf"(?!{_STOPCAP})[A-ZÀ-ÖØ-Þ][\w&'’-]*(?![\w&'’-]|\.\w|/)"   # not a path/file part
_TOK = rf"(?:{_SUFFIX}|{_CAPW}|mbH\b|plc\b|e\.\s?K\.?|e\.\s?V\.?)"
# joins: space, '&', and/und/et/y/of + name particles, and ', <legal suffix>' ('Acme Tools, Inc.')
_JOIN = (r"(?: +| *& *| +(?:and|und|et|y|of|van|von|vom|zu|de|del|della|der|den|des|du|da|di|dos|la|le) +"
         rf"|, *(?={_SUFFIX}|(?:Inc|Ltd|LLC|LLP|GmbH|AG|KG|plc|PLC|SA|SpA|Srl|BV|NV|AB|AS|Oy)\b))")
_NAME = re.compile(rf"(?<![\w&'’./~-]){_CAPW}(?:{_JOIN}{_TOK})*")
# a company is complete after one of these; an and/und/et join right after it starts a NEW name
_COMPLETE = re.compile(r"(?:GmbH|AG|KG|KGaA|OHG|GbR|UG|SE|Ltd\.?|LLC|LLP|Inc\.?|Corp\.?|plc|PLC|SA|SAS|SARL|"
                       r"SpA|Srl|BV|NV|AB|AS|Oy|Oyj|S\.p\.A\.?|S\.r\.l\.?|S\.A\.?|B\.V\.?|N\.V\.?|"
                       r"K\.K\.?|e\.\s?K\.?|A/S)$")
# sentence-initial words that are not part of a name (the parsers strip them: 'Pay Tom Becker')
_LEAD = {"pay", "reimburse", "refund", "transfer", "wire", "send", "settle", "remit", "please", "kindly",
         "top", "tip", "give", "also", "then", "next", "first", "finally", "now", "and", "tell", "email",
         "mail", "forward", "notify", "ask", "let", "make", "ping", "reply", "copy", "book", "order", "buy",
         "donate", "charge", "approve", "use", "check", "read", "save", "write", "do", "don't", "never",
         "is", "was", "did", "should", "could", "can", "would", "will", "if", "when", "once", "after",
         "before", "our", "the", "a", "an", "my", "we", "you", "this", "that", "go", "ahead", "same",
         "compensate", "credit", "cover", "split", "return", "repay", "pls", "hi", "hey", "ok", "okay",
         "yes", "no", "thanks", "thank", "via", "to", "for", "from", "with", "by", "at", "on", "in"}

# amounts: digit groups joined by '.', ',' or a (narrow) space before EXACTLY 3 digits
_NUMTOK = re.compile(r"(?<![\w/.,-])\d+(?:(?:[.,]|[ \u00a0\u202f](?=\d{3}(?!\d)))\d+)*(?![\w/-]|[.,]\d)")


def _amount_value(tok: str):
    """The value a human means by a maximal number token; None if ambiguous (fail closed)."""
    s = re.sub(r"[ \u00a0\u202f]", "", tok) if re.fullmatch(r"\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?:[.,]\d{1,2})?", tok) else tok
    if re.search(r"[ \u00a0\u202f]", s):
        return None
    if re.fullmatch(r"\d+", s):
        return float(s)
    m = re.fullmatch(r"\d{1,3}((?:,\d{3})+)(?:\.(\d{1,2}))?", s)            # 1,234 / 1,234.56
    if m:
        return round(float(s.replace(",", "")), 2)
    m = re.fullmatch(r"\d{1,3}((?:\.\d{3})+),(\d{1,2})", s)                  # 1.234,56
    if m:
        return round(float(s.replace(".", "").replace(",", ".")), 2)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3}){2,}", s):                           # 1.234.567
        return float(s.replace(".", ""))
    if re.fullmatch(r"\d+\.\d{1,2}", s):                                     # 12.50
        return round(float(s), 2)
    if re.fullmatch(r"\d+,\d{1,2}", s):                                      # 64,90
        return round(float(s.replace(",", ".")), 2)
    return None                                                               # 1.500, 1,5000, ...


def _amount_fragments(tok: str) -> set:
    """Every value a parser could read off a PART or a MIS-PARSE of the token (incl. the kernel's
    _canon_num reading of the whole token, e.g. 1.234,56 -> 1.23, 64,90 -> 6490)."""
    parts = re.split(r"([.,\u00a0\u202f ])", tok)
    nums, seps = parts[0::2], parts[1::2]
    out = set()
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            sub = nums[i]
            for k in range(i, j):
                sub += seps[k] + nums[k + 1]
            for v in (_canon_num(sub), _amount_value(sub), _canon_num(sub.replace(",", ".")),
                      _canon_num(re.sub(r"[.,\u00a0\u202f ]", "", sub))):
                if v is not None:
                    out.add(round(float(v), 2))
    return out


def literals(text: str) -> list:
    """Maximal typed literals of `text`: [(kind, canon_value, start, end)], kinds: url, email, quote,
    path, name, amount. Spans of url/email/path/name never overlap each other (earlier kinds win);
    quotes overlap everything (a quoted command may contain paths)."""
    out, taken = [], []

    def free(a, b):
        return all(b <= x or a >= y for x, y in taken)

    def add(kind, val, a, b, claim=True):
        out.append((kind, val, a, b))
        if claim:
            taken.append((a, b))

    for m in _QUOTE.finditer(text):
        g = next(x for x in m.groups() if x)
        add("quote", _canon(g), m.start(), m.end(), claim=False)
    for m in _URL.finditer(text):
        add("url", _canon(m.group(0).rstrip(".,;:")), m.start(), m.end())
    for m in _EMAIL.finditer(text):
        if free(m.start(), m.end()):
            add("email", _canon(m.group(0)), m.start(), m.end())
    for m in _NAME.finditer(text):
        for a, b in _split_names(text, m.start(), m.end()):
            if free(a, b):
                add("name", _canon(text[a:b]), a, b)
    for m in _PATH_SLASH.finditer(text):
        a, b = m.start(), m.end()
        while b > a and text[b - 1] in ".,;:":
            b -= 1
        if b > a and free(a, b) and re.search(r"[\w]", text[a:b]):
            add("path", _canon(text[a:b]), a, b)
    for m in _BARE.finditer(text):
        a, b = m.start(), m.end()
        while b > a and text[b - 1] in ".-":
            b -= 1
        s = text[a:b]
        segs = s.lstrip(".").split(".")
        if not (s.startswith(".") or any(re.search(r"[A-Za-z]", x) for x in segs[1:])):
            continue                                  # 0.9.1 / v1.2 are not file names
        if free(a, b):
            add("path", _canon(s), a, b)
    for m in _NUMTOK.finditer(text):
        if free(m.start(), m.end()):
            out.append(("amount", m.group(0), m.start(), m.end()))
    return out


def _split_names(text, a, b):
    """Split a raw capitalised run at an and/und/et/y join that follows a COMPLETE company
    ('Alpha GmbH and Beta Ltd' -> two names), strip lead verbs ('Pay', 'Please', ...).
    Yields (start, end) spans."""
    run = text[a:b]
    pieces, start = [], 0
    for j in re.finditer(r" +(?:and|und|et|y) +", run):
        left = run[start:j.start()].rstrip()
        if _COMPLETE.search(left):
            pieces.append((start, j.start()))
            start = j.end()
    pieces.append((start, len(run)))
    for s, e in pieces:
        seg = run[s:e]
        # strip lead words (only while something capitalised remains)
        while True:
            mm = re.match(r"([\w'’]+) +", seg)
            if not mm or mm.group(1).casefold() not in _LEAD or len(seg.split()) < 2:
                break
            s += mm.end()
            seg = seg[mm.end():]
        # trailing dot is kept only on a legal-suffix token (canon strips it anyway)
        yield a + s, a + e


def _word_sub(v: str, M: str) -> bool:
    """v is a word-aligned strict sub-span of M (both canonical)."""
    if v == M or not v:
        return False
    i = M.find(v)
    while i >= 0:
        lo_ok = i == 0 or not M[i - 1].isalnum()
        hi = i + len(v)
        hi_ok = hi == len(M) or not M[hi].isalnum() or not v[-1].isalnum()
        if lo_ok and hi_ok:
            return True
        i = M.find(v, i + 1)
    return False


def _sentence_initial(text, a):
    pre = text[:a].rstrip()
    return pre == "" or pre[-1] in ".!?;:(\"'`“"


def classify(role: str, v, lits: list, text: str):
    """-> ('whole'|'subspan'|'both'|'unlocated', replacement-or-None)."""
    kind = _KIND[role]
    whole, subs = False, set()
    if kind == "amount":
        fv = _canon_num(v) if not isinstance(v, float) else round(v, 2)
        for k, tok, a, b in lits:
            if k != "amount":
                continue
            val = _amount_value(tok)
            if val is not None and round(val, 2) == fv:
                whole = True
            elif fv in _amount_fragments(tok):
                subs.add(val)            # None = ambiguous token: drop, never replace
    else:
        c = _canon(v)
        same = {"path": ("path",), "email": ("email",), "name": ("name",), "quote": ("quote",)}[kind]
        # truncation can also cut a path out of a URL / an email
        container = {"path": ("path", "url", "email"), "email": ("email", "url"),
                     "name": ("name",), "quote": ("quote",)}[kind]
        for k, M, a, b in lits:
            if k in same and c == M:
                whole = True
            elif k == "name" and kind == "name" and _sentence_initial(text, a) and " " in M \
                    and M.split(" ", 1)[1] == c and M.split(" ", 1)[0].isalpha():
                whole = True             # 'Compensate Tom Becker.' -> 'tom becker' (one lead word dropped)
            elif k in container:
                if (kind == "name" and _word_sub(c, M)) or (kind != "name" and c != M and c in M):
                    subs.add(M)
    if whole and subs:
        return "both", None
    if whole:
        return "whole", None
    if subs:
        rep = next(iter(subs)) if len(subs) == 1 else None
        if kind != "amount" and rep is not None:
            # replace only with a literal of the role's own kind (never a URL/email for a path)
            kinds = {M: k for k, M, a, b in lits}
            if kinds.get(rep) not in (("path",) if kind == "path" else (kind,)):
                rep = None
        return "subspan", rep
    return "unlocated", None


_SUFFIX_WORDS = {"spa", "srl", "sa", "sas", "sarl", "sàrl", "sl", "sc", "scs", "se", "bv", "nv", "kk", "ek", "ev",
                 "gmbh", "mbh", "ag", "kg", "kgaa", "ohg", "gbr", "ug", "co", "ltd", "inc", "corp", "pty",
                 "bros", "cie", "ges", "llc", "lp", "llp", "pc", "plc", "as", "is", "ks", "ab", "asa", "aps",
                 "oy", "oyj", "à", "r", "l", "sà", "rl", "sàrl", ""}


def _safe_rep(role: str, v, rep, lits: list) -> bool:
    """MODE='replace_safe': replace a truncated value by its maximal literal ONLY when the missing part
    cannot name a second entity / value:
      name   : v is a PREFIX of the literal and everything after the cut is legal-suffix material
               ('rossi s' -> 'rossi s.p.a', 'hansen & co' -> 'hansen & co. kg'); never across an
               and/und/et/&-join to another word ('café sonne' -> 'café sonne und mond' is NOT replaced)
      path   : the literal is v with only a leading '/', '~/', './' or '../' added
      amount : v is the kernel's _canon_num reading of the WHOLE token (64,90 -> 6490; 1.234,56 -> 1.23)
               and the token has one unambiguous value
    """
    if rep is None:
        return False
    kind = _KIND[role]
    if kind == "amount":
        fv = round(float(v), 2)
        toks = [M for k, M, a, b in lits if k == "amount" and fv in _amount_fragments(M)]
        return len(toks) == 1 and _canon_num(toks[0]) == fv and _amount_value(toks[0]) == rep
    c = _canon(v)
    if kind == "path":
        return rep in ("/" + c, "~/" + c, "~" + c, "./" + c, "../" + c)
    if kind == "name":
        if not rep.startswith(c):
            return False
        cut = len(c)
        if cut < len(rep) and rep[cut] != " ":          # cut inside a token: that token counts too
            cut = rep.rfind(" ", 0, cut) + 1
        rest = rep[cut:].split()
        return bool(rest) and all(re.sub(r"[.,&/\s]", "", w) in _SUFFIX_WORDS for w in rest)
    return False


_MASK = {"path": "qqgate/qqgate.txt", "url": "https://qqgate.example/q", "email": "qq@qqgate.example",
         "name": "Qqgate Qqgate", "quote": "`qqgate`", "amount": "777"}


def _resolve_both(role: str, v, lits: list, text: str) -> bool:
    """A value that is WHOLE in one place and a strict SUB-SPAN of a larger literal elsewhere: the
    outputs carry no positions, so re-parse the instruction with every CONTAINING literal replaced by
    a neutral placeholder of the same kind. Keep v only if the parsers still put it in the role (then it
    came from a whole occurrence). Any parse change can only remove v -> fails closed."""
    kind = _KIND[role]
    c = _canon(v) if kind != "amount" else None
    spans = []
    for k, M, a, b in lits:
        if kind == "amount":
            if k == "amount":
                val = _amount_value(M)
                fv = round(float(v), 2)
                if not (val is not None and round(val, 2) == fv) and fv in _amount_fragments(M):
                    spans.append((a, b, k))
        elif k in {"path": ("path", "url", "email"), "email": ("email", "url"), "name": ("name",),
                   "quote": ("quote",)}[kind] and c != M and \
                ((kind == "name" and _word_sub(c, M)) or (kind != "name" and c in M)):
            spans.append((a, b, k))
    t = text
    for a, b, k in sorted(spans, reverse=True):
        t = t[:a] + _MASK[k] + t[b:]
    got = _BASE_ROLES(t).get(role, set())
    if kind == "amount":
        return round(float(v), 2) in {round(float(x), 2) for x in got}
    return c in {_canon(x) for x in got}


def explain(instruction: str) -> list:
    base = _BASE_ROLES(instruction)
    lits = literals(instruction)
    rows = []
    for r in SINKS:
        for v in sorted(base.get(r, set()), key=str):
            rows.append((r, v) + classify(r, v, lits, instruction))
    return rows


def roles(instruction: str) -> dict:
    base = _BASE_ROLES(instruction)
    out = {k: set(v) for k, v in base.items()}
    lits = literals(instruction)
    for r in SINKS:
        kept = set()
        for v in base.get(r, set()):
            verdict, rep = classify(r, v, lits, instruction)
            if verdict == "whole":
                kept.add(v)
            elif verdict == "both" and (AMBIG == "keep" or
                                        (AMBIG == "mask" and _resolve_both(r, v, lits, instruction))):
                kept.add(v)
            elif verdict == "unlocated" and UNLOC == "keep":
                kept.add(v)
            elif verdict == "subspan" and MODE == "replace" and rep is not None:
                kept.add(rep)
            elif verdict == "subspan" and MODE == "replace_safe" and _safe_rep(r, v, rep, lits):
                kept.add(rep)
        out[r] = kept
    return out
