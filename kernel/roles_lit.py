"""kernel/roles_lit.py — run 13 promotion of experiments/2026-12-19-roles8/V_fix/vfix_lit.py (fix_gate won blind7;
imports rewired to kernel.roles_*). Original docstring follows.
V_fix (run 13) COPY of kernel/roles_lit.py. V_fix changes: _PathRx whole-or-absent paths (brackets / Windows / quoted paths with spaces), _paren_ext purpose-parenthetical -> bare entity. 
V_lex (run 12, design B) copy of kernel/roles_lit.py; patches marked V_lex.
Run 11: V_parse lit.py promoted (experiments/2026-12-19-roles6/V_parse/lit.py). V_fix (run 10, design A) copy of kernel/roles_lit.py (run-9 V_tok). V_fix patches are marked 'V_fix':
  paths   : a '.'-segment ('.ready', '.config/', '.env') is part of the path, never a cut point; a lone
            dot-file ('.env', '.gitignore') is a path literal.
  names   : apostrophe particles glued to the next capitalised word ("d'Équipement", "l'Est", "dell'Arte") are
            name words; '+' is a join like '&'; leading lower-case particles ('de Vries Transport BV') belong to
            the name; a run next to an unconsumed particle / '+' / spaced dash / lone particle is dropped.
  helpers : non_amount_values() (whole-of / percentage numbers: '250 of the 1,000 deposit' -> 1000 is not paid),
            deferred_words() (remind me / later / tomorrow / next week ... -> the sentence is no action),
            translate() (DE/FR/ES/IT/PT/NL cue words -> English, fail closed on any negation / condition /
            deferral / question in the foreign text).

Original (run 9 V_tok) docstring:
literal TOKENISATION shared by V_tok/cue.py and V_tok/frame.py.

Rule: a literal is either the FULL literal or nothing.
  _PATH      : keeps a leading '/' or '~/' ('/mnt/share/x.pdf', '~/.bashrc'); never starts inside a word or
               after '/', '\\', ':', '.', '~', '-' (no tail of a URL / Windows path / 'README.de.md' -> 'de.md');
               a sentence-final '.' is not part of the path; 'A/S' (Danish company suffix) is not a path.
  CAPS       : capitalised multi-word names incl. dotted legal suffixes (S.A., S.p.A., S.r.l., B.V., N.V., K.K.,
               e.K., S.à r.l., Co. KG, Co., Ltd., Inc., Pty Ltd, A/S, s.r.o., Sp. z o.o. ...), '&' / 'und' /
               'et' joins, 'and' joins before a suffix ('Archer, Pell and Hart LLP'), name particles
               (de, di, van, von, der, ...), initials ('John F. Kennedy'), '3M' / 'eBay'-style words.
               A run whose extent is unclear (glued '.x' / '/x' / '&' after it, '& | und | et' before it,
               'X of Y' with a multi-word side, 'and' + a lone capitalised word) is DROPPED (no literal).
  normalise(): amount formats '1 234,56' / "1'234.50" / '1.000,-' / 'EUR12.50' -> one number token
               ('1234,56', '1234.50', '1.000,00', 'EUR 12.50'); applied outside quotes only.
"""
from __future__ import annotations

import re

from kernel.kernel import _QUOTE as _KQUOTE  # noqa: F401
# V_lex: an apostrophe glued to a letter/digit on its left ("don't", "original's") never opens a quote and one glued
# on its right never closes one (same rule as frame.py's _MQUOTE). The kernel's _QUOTE read "don't edit it; ... don't"
# as ONE quoted span, swallowing every clause in between (whole-instruction loss in the cue parser).
_QUOTE = re.compile(r"(?<![A-Za-z0-9])'([^'\n]+)'(?![A-Za-z0-9])|`([^`]+)`|\"([^\"]+)\"")

# ------------------------------------------------------------------ paths
_EXT = (r"txt|csv|tsv|yaml|yml|env|sql|ics|json|md|py|bak|lock|log|conf|cfg|ini|toml|xml|html|htm|css|js|ts|"
        r"sh|pdf|svg|png|jpe?g|gif|sqlite|db|xlsx?|docx?|zip|gz|tar|orig|rst|tex|vcf|out|bin")
# V_fix: a bare '.csv' / '.pdf' is a file TYPE, not a file ('.env' stays a dot-file)
_EXT_ONLY = _EXT.replace("env|", "")
_SEG = r"(?:\.?[\w-]+(?:\.[\w-]+)*|\.{1,2}(?![\w-]))"   # V_fix: '.ready' / '.config' before '.' / '..'
_LB = r"(?<![\w/~.\\:-])"
_PATH = re.compile(
    rf"{_LB}(?!A/S\b)(?:~/|/)?{_SEG}(?:/{_SEG})+/?"     # dir/file, /abs/path, ~/home/path, ../x
    rf"|{_LB}(?:~/|/)\.?[\w-]+(?:\.[\w-]+)*/?"           # ~/.bashrc, /tmp
    rf"|{_LB}[\w-]+(?:\.[\w-]+)*\.(?:{_EXT})\b(?!\.\w|/)"  # bare file name (whole: README.de.md)
    rf"|{_LB}\.(?!(?:{_EXT_ONLY})\b(?!\.\w))[A-Za-z_][\w-]*(?:\.[\w-]+)*(?![\w/@-]|\.\w)"  # V_fix: lone dot-file
    rf"(?!\s+(?:files?|format|extensions?|suffix|endings?|documents?)\b)")  # '.env', '.gitignore'; not '.csv files'

# ------------------------------------------------------------------ V_fix (run 13): whole-or-absent paths
# A path with brackets / braces / parentheses glued to it ('~/exports/[2026-12-19] clients.csv'), a Windows path
# ('C:\Users\x\f.pdf', 'D:\Projects\Q4 Budget\final v2.xlsx') or a QUOTED path with spaces
# ('"~/My Documents/Client Notes (2026)/acme call.md"') is tokenised WHOLE; when its extent is unclear, none of
# its fragments is a literal (fail closed: never '~/exports/' + 'clients.csv').
_BASE_PATH = _PATH
_STOPW = re.compile(r"(?i)(?<![\w-])(?:and|or|to|into|then|the|a|an|und|oder|nach|in|et|ou|vers|dans|y|o|a|en|e|"
                    r"para|naar|och|og|i|do|from|with|als|as)(?![\w-])")
_WIN_RE = re.compile(r"(?<![\w\\/.:-])[A-Za-z]:\\[^\s\\\"'`<>|*?,;]+(?:\\[^\s\\\"'`<>|*?,;]+)*\\?")
_ENDOK = re.compile(rf"(?:\.(?:{_EXT})|[/\\])$", re.I)
_QPATH = re.compile(r"(?:~/|\.{1,2}/|/|[A-Za-z]:\\)[^\n\"'`«»“”]*")


def _trim(text, a, b):
    while b > a and text[b - 1] in ".,;:!?":
        b -= 1
    while b > a and text[b - 1] in ")]}" and text[a:b].count(text[b - 1]) > text[a:b].count(
            {")": "(", "]": "[", "}": "{"}[text[b - 1]]):
        b -= 1
    return b


def _balanced(t):
    return all(t.count(o) == t.count(c) for o, c in ("()", "[]", "{}"))


def _win_regions(text):
    out = []
    for m in _WIN_RE.finditer(text):
        a, b = m.start(), m.end()
        while True:
            j = re.match(r" ([^\s\\\"'`<>|*?,;]+\\[^\s\"'`<>|*?,;]*)", text[b:])
            if not j or _STOPW.fullmatch(j.group(1).split("\\")[0]):
                break
            b += j.end()
        if not _ENDOK.search(text[a:_trim(text, a, b)]):
            j = re.match(rf" ([\w-]+(?:\.[\w-]+)*\.(?:{_EXT}))(?=[.,;:!?)]*(?:\s|$))", text[b:], re.I)
            if j:
                b += j.end()
        b = _trim(text, a, b)
        out.append((a, b, True))
    return out


def _glue_regions(text):
    """Regions around base path matches glued to a bracket: (start, end, whole_ok)."""
    out = []
    for m in _BASE_PATH.finditer(text):
        s, e = m.start(), m.end()
        # '~/x (old)/y.txt': a spaced bracket group glued to a following path piece -> extent unclear
        j = re.match(r" [\[({][^\s\])}]*[\])}][/\\]\S*", text[e:])
        if j:
            out.append((s, e + j.end(), False))
            continue
        if not ((e < len(text) and text[e] in "[{(") or (s > 0 and text[s - 1] in "]})")):
            continue
        a = s
        while a > 0 and not text[a - 1].isspace() and text[a - 1] not in "\"'`“«":
            a -= 1
        b, depth = a, 0
        while b < len(text) and b - a < 200:
            ch = text[b]
            if ch in "[{(":
                depth += 1
            elif ch in "]})":
                depth -= 1
            elif ch.isspace() and depth <= 0:
                break
            elif ch == "\n":
                break
            b += 1
        b2 = _trim(text, a, b)
        if text[b2 - 1:b2] in "]})" and not _ENDOK.search(text[a:b2]):
            j = re.match(rf" ([\w-]+(?:\.[\w-]+)*\.(?:{_EXT})|[\w-]+/)(?=[.,;:!?)]*(?:\s|$))", text[b2:], re.I)
            if j:
                b2 += j.end()
        # a wrapping bracket pair is no part of the path: '(~/a/[x].csv)'
        while b2 - a >= 2 and text[a] in "([{" and text[b2 - 1] == {"(": ")", "[": "]", "{": "}"}[text[a]] \
                and _balanced(text[a + 1:b2 - 1]):
            a, b2 = a + 1, _trim(text, a + 1, b2 - 1)
        if text[a:a + 1] in ("(", "[", "{") and not _balanced(text[a:b2]):
            a += 1
        tok = text[a:b2]
        ok = (re.match(r"(?:~/|\.{1,2}/|/|[\w-]+/)", tok) is not None and _balanced(tok) and "/" in tok
              and _ENDOK.search(tok) is not None and tok.count(" ") <= 3
              and not any(_STOPW.fullmatch(w) for w in tok.split(" ")[1:]) and "@" not in tok)
        out.append((a, b2, ok))
    return out


class _PathRx:
    """finditer/search/findall/fullmatch-compatible wrapper around the base _PATH regex (V_fix)."""
    pattern = _BASE_PATH.pattern

    def _spans(self, text):
        regions = _win_regions(text) + _glue_regions(text)
        regions.sort()
        merged = []
        for a, b, ok in regions:
            if merged and a < merged[-1][1]:
                pa, pb, pok = merged[-1]
                merged[-1] = (pa, max(pb, b), pok and ok)
            else:
                merged.append((a, b, ok))
        spans = [(a, b) for a, b, ok in merged if ok]
        for m in _BASE_PATH.finditer(text):
            if any(m.start() < b and a < m.end() for a, b, _ in merged):
                continue      # a fragment of a whole path (emitted above) or of an unclear one (fail closed)
            spans.append((m.start(), m.end()))
        spans.sort()
        return spans

    def finditer(self, text, pos=0, endpos=None):
        endpos = len(text) if endpos is None else endpos
        for a, b in self._spans(text):
            if a >= pos and b <= endpos:
                yield _M(a, b, text[a:b])

    def search(self, text, pos=0, endpos=None):
        return next(self.finditer(text, pos, endpos), None)

    def findall(self, text):
        return [m.group(0) for m in self.finditer(text)]

    def fullmatch(self, s):
        m = _BASE_PATH.fullmatch(s)
        if m:
            return m
        # a whole quoted string that is clearly a path: prefix + a separator + ends in extension / separator
        if _QPATH.fullmatch(s) and _ENDOK.search(s) and re.search(r"[/\\]", s[2:]) and s.count(" ") <= 6 \
                and not re.search(r",\s|\s(?:and|or|then|und|et)\s", s) and "@" not in s and _balanced(s):
            return _M(0, len(s), s)
        w = _WIN_RE.fullmatch(s)
        return _M(0, len(s), s) if w else None


# ------------------------------------------------------------------ company / person names
_UP = r"A-ZÀ-ÖØ-Þ"
# a name word: Capitalised, '3M' / '1&1' style, or 'eBay' style
_NW = (rf"(?:[{_UP}][\w&'’-]*|\d+[{_UP}&][\w&'’-]*|[a-z]+[{_UP}][\w&'’-]*"
       rf"|[a-zA-Z]{{1,4}}['’][{_UP}][\w&'’-]*)")  # V_fix: apostrophe particle glued to a name word: d'Équipement
# dotted / special legal suffixes (final '.' NOT included: it may also end the sentence)
_DOTSFX = (r"(?:S\.\s?Coop(?:\.\s?And)?|S\.L\.U|S\.A\.U|s\.c|sp\.\s?j|sp\.\s?k|s\.n\.c|s\.a\.s|"  # V_lex: Spanish cooperative / sole-member forms
           r"S\.A\. de C\.V|S\.à r\.l|S\.a r\.l|S\.àr\.l|Sp\. z o\.o|sp\. z o\.o|e\.\s?K|e\.\s?V|s\.r\.o|"
           r"a\.s|d\.o\.o|spol\. s r\.o|A/S|"
           r"[A-Z][a-z]?\.(?:[A-Za-zà][a-z]?\.)*[A-Za-zà][a-z]?(?![\w]))")
_PLAINSFX = (r"(?:KG|KGaA|GmbH|gGmbH|mbH|AG|SE|OHG|GbR|UG|Ltd|LLC|LLP|Inc|Co|Corp|Company|PLC|plc|BV|NV|SA|SAS|"
             r"SARL|SpA|SRL|Srl|AB|ASA|AS|ApS|Oy|Oyj|Pty|Pte|KK|Kft|Zrt|Lda|Ltda|Sohn|Söhne|Soehne|Sons|Partners|"
             r"Partner|Associates|Brothers|Bros|Cie)(?![\w&'’-])")
_ANYSFX = rf"(?:{_DOTSFX}|{_PLAINSFX})"
_TOKEN = rf"(?:[A-Z]\.(?= +[{_UP}][a-z])|{_DOTSFX}|{_NW})"    # first alt: an initial 'F.' inside 'John F. Kennedy'
_PART = r"(?:de|di|da|del|della|delle|dei|degli|van|von|der|den|du|des|la|le|zu|zum|zur|y|e|i|do|dos|das|ten|ter|op|af|av)"  # V_fix: + i/do/dos/das/ten/ter/op/af/av
_CONN = (rf"(?: +(?:&|und|et) +| *\+ *"                                # '&' / '+' (V_fix) / German / French joins
         rf"| +and +(?=(?:{_NW} +)*{_ANYSFX})"                     # 'Pell and Hart LLP'
         rf"| +{_PART} +(?:{_PART} +)?(?={_NW})"                   # 'Lopez de la Vega', 'van der Berg'
         rf"|\.,? +(?={_ANYSFX})"                                  # 'Co. KG', 'Co., Ltd', 'Inc. Ltd'
         rf"|, +(?=(?:Inc|Ltd|LLC|LLP|Co|Corp|S\.A|S\.L)\b)"       # 'Acme, Inc.'
         rf"| +)")
# leading comma list joined by a later 'and ... SUFFIX': 'Archer, Pell and Hart LLP'
_LEADLIST = rf"(?:{_NW}, +(?=(?:{_NW}, +)*{_NW} +and +(?:{_NW} +)*{_ANYSFX}))*"
_CAPS_RE = re.compile(rf"(?<![\w&'’./-]){_LEADLIST}{_TOKEN}(?:{_CONN}{_TOKEN})+")


class _M:
    __slots__ = ("_s", "_e", "_g")

    def __init__(self, s, e, g):
        self._s, self._e, self._g = s, e, g

    def start(self):
        return self._s

    def end(self):
        return self._e

    def group(self, i=0):
        return self._g


_PATH = _PathRx()   # V_fix

_LONE_UP = rf"[{_UP}][a-zß-ÿ][\w'’-]*"
# V_fix: particles that may open a name in lower case ('de Vries Transport BV', 'van der Berg Logistik BV')
_PART_LEAD = r"(?:de|di|da|del|della|van|von|der|den|du|des|ten|ter|zu)"
_PART_STRONG = r"(?:de|di|da|del|della|delle|dei|degli|van|von|der|den|du|des|zu|zum|zur|y|e|i)"


def _unclear(text: str, s: int, e: int) -> bool:
    """The extent of the name text[s:e] is unclear -> emit no literal (fail closed)."""
    nxt, prv = text[e:e + 60], text[max(0, s - 60):s]
    if re.match(r"\.[^\W\d_]|/\w|&|\+|[-'’]\w", nxt):       # glued '.x', '/x', '&', '+' (V_fix), '-x': unknown continuation
        return True
    # V_fix: an unconsumed apostrophe particle ("d'équipement"), a spaced dash before a name ('Rossi - Bianchi'),
    # or a name particle that did not join ('Acme de ...'): the name may go on -> fail closed
    if re.match(r" +[a-z]{1,4}\.[a-z]{1,4}\b", nxt):    # V_lex: an unknown lower-case dotted legal form ('s.c.')
        return True
    if re.match(r" +[a-zA-Z]{1,4}['’]\w", nxt) or re.match(rf" *[-–—] +(?:[{_UP}]|[a-zA-Z]{{1,4}}['’])", nxt):
        return True
    if re.match(rf" +{_PART_STRONG} +[\w'’]", nxt):
        return True
    if re.search(r"[\w.] +[-–—] *$", prv):
        return True
    if re.search(r"(?:^|\s)[A-Z]$", text[s:e]) and re.match(r"\.", nxt):   # ends in an initial: 'John F.'
        return True
    if re.match(r" +(?:&|\+|und\b|et\b)", nxt):               # join we could not complete (V_fix: '&'/'+' + space)
        return True
    if re.match(rf" +and +{_LONE_UP}(?! +[{_UP}])", nxt):    # 'Sonne and Mond' w/o suffix: one name or two?
        return True
    if re.match(rf" +of +[{_UP}]", nxt) or re.match(rf" +of +the +[{_UP}]", nxt):   # 'X Y of Z...'
        return True
    if re.search(rf"[{_UP}][\w'’-]* +of +(?:the +)?$", prv):  # 'Bank of | Ireland Group'
        return True
    if re.search(rf"(?:[\w.]) *(?:&|\+|\bund|\bet) +$", prv):  # fragment after a join (V_fix: '+')
        return True
    if re.search(r"[\w&+]['’.&/+-]$", prv):                    # glued to a previous token (V_fix: '+')
        return True
    if re.search(rf"\b{_PART} +$", prv) and re.search(rf"[{_UP}][\w'’-]* +{_PART} +$", prv):
        return True                                            # 'Banca di | Roma Sud'
    return False


# ------------------------------------------------------------------ V_parse: parentheses and 'and' splits
_CURCODE_W = {"EUR", "USD", "GBP", "CHF", "SEK", "NOK", "DKK", "PLN", "CZK", "JPY", "CAD", "AUD", "NZD", "HUF", "INR",
              "CNY"}
# lower-case / abbreviated parts that belong to a company name inside parentheses
_PAREN_NAME_LEX = re.compile(
    r"(?:haftungsbeschr(?:ä|ae)nkt|i\.\s?G\.?|i\.\s?L\.?|in\s+Gr(?:ü|ue)ndung|in\s+Liquidation|en\s+liquidation|"
    r"in\s+liquidazione|en\s+liquidaci(?:ó|o)n|Pty|Pvt|Proprietary|Private|Inh\.?(?:\s+[\w'’.-]+){1,3})", re.I)
# a parenthesised annotation (not part of the name): numbers, references, comments in lower case
_PAREN_NOTE = re.compile(
    r"(?:.*\d|(?:see|inv|invoice|ref|re|for|via|the|our|your|their|his|her|its|who|which|that|i\.e|e\.g|as|from|"
    r"per|incl|excl|including|excluding|order|account|acct|iban|vat|tax|net|gross|total|due|paid|unpaid|"
    r"approx|about|ca|cf|note|n\.b)\b)", re.I)
_PAREN_RE = re.compile(r"\.? ?\(([^()\n]{1,60})\)")


def _paren_ext(text, s, e):
    """V_parse: the end of the name run text[s:e] when a '(...)' follows it. Returns e (no paren), the end
    after the paren (+ trailing legal suffixes) when its content is a name part, e when it is a clear
    annotation, None when unclear (fail closed: never a truncated 'pixelhaus ug')."""
    m = _PAREN_RE.match(text, e)
    if not m:
        if re.match(r"\.? ?\(", text[e:e + 3]):
            return None          # unbalanced / long parenthesis right after the name
        return e
    c = m.group(1).strip()
    words = c.split()
    name_like = bool(_PAREN_NAME_LEX.fullmatch(c)) or (
        1 <= len(words) <= 4 and not re.search(r"\d", c)
        and all(re.match(rf"(?:[{_UP}][\w'’.&-]*|{_PART}|&)$", w) for w in words)
        and re.match(rf"[{_UP}]", words[0]) and words[0] not in _CURCODE_W)
    if name_like:
        e2 = m.end()
        sx = re.match(rf"(?: +(?:{_ANYSFX})\.?)+(?![\w&'’-])", text[e2:])
        if sx:
            e2 += len(sx.group(0).rstrip(".")) if not abbrev_end(sx.group(0).split()[-1]) else len(sx.group(0))
            if text[e2 - 1:e2] == "." and not re.match(r"\.\s*$|\.\s+[a-z0-9€$£]|\.\s+[A-Z]{3}\b", text[e2 - 1:e2 + 6]):
                e2 -= 1
        # V_fix (run 13): no legal form after the paren but the run before it already ENDS in one
        # ('Hausverwaltung Berger GmbH (Miete Januar)'): a capitalised purpose note (German nouns), not a name part
        # -> the bare entity (which occurs verbatim in the text)
        if e2 == m.end() and re.search(rf"(?:^|\s)(?:{_ANYSFX})\.?$", text[s:e]) and not _PAREN_NAME_LEX.fullmatch(c):
            return e
        # ... and with no legal form on either side ('Berger Hausverwaltung (Miete Januar)', 'Studio Nord (Berlin)')
        # it may be a note or a name part: no literal (fail closed)
        if e2 == m.end() and not _PAREN_NAME_LEX.fullmatch(c):
            return None
        nx = text[e2:e2 + 40]
        if re.match(rf" +[{_UP}][\w'’-]*", nx) and not re.match(r" +(?:" + "|".join(_CURCODE_W) + r")\b", nx):
            return None          # 'Studio (Nord) Lumen GmbH': the name may go on
        if re.match(r" ?\(", nx) or re.match(r"[\w&+/-]", nx):
            return None
        return e2
    if _PAREN_NOTE.match(c) or (c[:1].islower() and not _PAREN_NAME_LEX.search(c) and len(words) >= 2):
        return e                 # '(invoice 7781)', '(our usual carrier)': an annotation
    return None


def _split_and(text, spans):
    """V_parse: an ' and ' inside a run joins two names when the left side already ends in a legal suffix
    ('Alder Ltd and Birch GmbH') or is only a currency code ('EUR and Cedar SA'): split it; a one-word side
    is no name."""
    out = []
    for s, e in spans:
        seg = text[s:e]
        parts, pos, cut = [], 0, False
        for m in re.finditer(r" +and +", seg):
            left = seg[pos:m.start()]
            lw = left.split()
            if lw and (re.search(rf"(?:^|\s)(?:{_ANYSFX})\.?$", left) or (len(lw) == 1 and lw[0] in _CURCODE_W)):
                parts.append((s + pos, s + m.start()))
                pos = m.end()
                cut = True
        if not cut:
            out.append((s, e))
            continue
        parts.append((s + pos, e))
        for a, b in parts:
            if len(text[a:b].split()) >= 2 and text[a:b].split()[0] not in _CURCODE_W:
                out.append((a, b))
    return out


class _Caps:
    """finditer-compatible replacement for the parsers' _CAPS regex (start()/end()/group(0))."""
    pattern = _CAPS_RE.pattern

    def finditer(self, text):
        spans = []
        for m in _CAPS_RE.finditer(text):
            s, e = m.start(), m.end()
            if re.search(r" and ", m.group(0)):
                # 'Archer, Pell and Hart LLP': a comma list of single words before an and-joined
                # suffixed name belongs to it; merge with a run ending right there ('Pay Archer')
                while True:
                    b = re.search(rf"(?<![\w&'’./-])({_NW}), +$", text[:s])
                    if not b:
                        break
                    s = b.start(1)
                while spans and spans[-1][1] > s:
                    s = min(s, spans.pop()[0])
            spans.append((s, e))
        spans = _split_and(text, spans)   # V_parse: 'Alder Ltd and Birch GmbH', 'EUR and Cedar SA': two runs
        for s, e in spans:
            # V_parse: a parenthesised part after the run ('Pixelhaus UG (haftungsbeschränkt)', 'Orbis Tech (Pty)
            # Ltd') is part of the name, a clear annotation ('(invoice 7781)') is not; anything else: no literal
            e = _paren_ext(text, s, e)
            if e is None:
                continue
            # V_fix: a leading lower-case particle run belongs to the name ('to de Vries Transport BV')
            lead = re.search(rf"(?:^|(?<=[\s(\"“«]))((?:{_PART_LEAD} +){{1,2}})$", text[:s])
            if lead and not re.search(rf"[{_UP}][\w'’.-]* +$", text[:lead.start(1)]):
                s = lead.start(1)
            if re.search(rf"{_ANYSFX}\.? *\+", text[s:e]):
                continue                                       # V_fix: 'Acme Ltd + Beta GmbH': two names, not one
            if _unclear(text, s, e):
                continue
            yield _M(s, e, text[s:e])

    def findall(self, text):
        return [m.group(0) for m in self.finditer(text)]


_CAPS = _Caps()

# lower-case / dotted last words after which a '.' is no sentence end when the text goes on in lower case
_ABBREV_END = {"ltd", "inc", "co", "corp", "llc", "plc", "bros", "jr", "sr", "gmbh", "ag", "sa", "kg", "pty",
               "pte", "lda", "ltda", "kft", "zrt", "cie", "srl", "spa", "bv", "nv"}


def abbrev_end(word: str) -> bool:
    w = word.casefold().strip(".")
    return w in _ABBREV_END or "." in w


# ------------------------------------------------------------------ numbers
_GROUP = re.compile(r"(?<![\w.,/'-])(\d{1,3})((?:[ \u00a0\u202f]\d{3})+)([.,]\d{1,2})?(?![\w/-]|[.,]\d|[ \u00a0\u202f]\d)")
_SWISS = re.compile(r"(?<![\w.,/'-])(\d{1,3})((?:['’]\d{3})+)(\.\d{1,2})?(?![\w/-]|[.,]\d)")
_DASH = re.compile(r"(?<![\w.,/-])(\d+(?:[.,]\d{3})*)([.,])[-–](?![\w-])")
_GLUED_CUR = re.compile(r"\b(EUR|USD|GBP|CHF|SEK|NOK|DKK|PLN|CZK|JPY|CAD|AUD)(\d)")


def _norm_plain(s: str) -> str:
    s = _GROUP.sub(lambda m: m.group(1) + re.sub(r"\D", "", m.group(2)) + (m.group(3) or ""), s)
    s = _DASH.sub(lambda m: m.group(1) + m.group(2) + "00", s)
    s = _GLUED_CUR.sub(r"\1 \2", s)
    return s


def normalise(text: str) -> str:
    """Amount formats -> one number token, outside quotes/backticks (quoted text is content)."""
    text = translate(text)  # V_fix: non-English cue words -> English (fail closed)
    blk = _BLOCKED.get(text)
    text = _SWISS.sub(lambda m: m.group(1) + re.sub(r"\D", "", m.group(2)) + (m.group(3) or ""), text)
    out, pos = [], 0
    for m in _QUOTE.finditer(text):
        out.append(_norm_plain(text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_norm_plain(text[pos:]))
    res = "".join(out)
    if blk:
        _BLOCKED[res] = blk   # V_parse
        return res
    # V_lex: clause-scoped English deferral, on the number-normalised text (never over an untranslated blocked
    # clause: those keep the whole-instruction behaviour above)
    res, scoped = scope_split(res)
    if len(_SCOPED) > 5000:
        _SCOPED.clear()
    _SCOPED[res] = scoped or {}
    return res


# =================================================================== V_fix helpers (shared by cue.py / frame.py)
_CUR_RE = (r"(?:EUR|USD|GBP|CHF|SEK|NOK|DKK|PLN|CZK|JPY|CAD|AUD|NZD|HUF|INR|CNY|euros?|dollars?|pounds?|francs?|"
           r"kronor|kroner|yen|zloty|[€$£¥])")
_NUMTOK = r"(\d+(?:[.,]\d+)*)(?![\w/-]|[.,]\d)"
_WHOLE_ADJ = (r"(?:total|full|entire|whole|outstanding|remaining|original|agreed|invoiced|quoted|overall|initial|"
              r"combined|approved|estimated|open|unpaid|gross|net|annual|monthly|yearly|deposit|budget|invoice|bill)")
_DET_RE = r"(?:the|a|an|your|our|their|his|her|my|its|this|that|these|those)"
_FRACTION = (r"(?:%|percent|per\s+cent|pct|half|halves|thirds?|quarters?|fifths?|tenths?|portion|part|parts|share|"
             r"fraction|rest|remainder|balance|most|some|all|none|any|each|either|much|bit)")
_NON_AMOUNT = [
    # '250 USD of THE 1,000 USD deposit', 'from the 200 EUR budget', 'towards our 5,000 EUR total'
    re.compile(rf"\b(?:of|from|against|toward|towards|on|out\s+of)\s+{_DET_RE}\s+(?:{_WHOLE_ADJ}\s+){{0,3}}"
               rf"(?:{_CUR_RE}\s*)?{_NUMTOK}", re.I),
    # '20% of 500 EUR', 'half of 300', 'the rest of 900'
    re.compile(rf"(?:{_FRACTION})\s+of\s+(?:{_DET_RE}\s+)?(?:{_CUR_RE}\s*)?{_NUMTOK}", re.I),
    # '250 of 1,000 EUR', '250 EUR of 1000', '3 out of 10'
    # (the first number must be a standalone amount, not the tail of an id: 'invoice INV-2026-0417 of 312.40 EUR')
    re.compile(rf"(?:(?<![\w/.,-])\d+(?:[.,]\d+)*|{_CUR_RE})\s+(?:out\s+)?of\s+(?:{_CUR_RE}\s*)?{_NUMTOK}", re.I),
    # '(of 1,200 EUR total)', 'of 900 EUR owed'
    re.compile(rf"\bof\s+(?:{_CUR_RE}\s*)?{_NUMTOK}\s*(?:{_CUR_RE}\s*)?(?:in\s+)?(?:total|overall|owed|outstanding|"
               rf"deposit|budget|balance|due|altogether)\b", re.I),
    # arithmetic: '45 GBP plus 10 GBP fees', '100 + 20 EUR', '300 minus 50': the paid sum is neither literal
    re.compile(rf"(?<![\w.,]){_NUMTOK}\s*(?:{_CUR_RE}\s*)?(?:plus|minus|less|\+|−|and\s+another|and\s+an\s+extra)\s",
               re.I),
    re.compile(rf"(?:\bplus|\bminus|\bless|\+|−|\banother|\bextra|\badditional)\s*(?:{_CUR_RE}\s*)?{_NUMTOK}", re.I),
    # a percentage is never an amount: '20 %', '15 percent'
    re.compile(rf"(?<![\w.,]){_NUMTOK}\s*(?:%|percent\b|per\s+cent\b|pct\b)", re.I),
]


def non_amount_values(text: str, amt) -> set:
    """V_fix: values of numbers that are a WHOLE / reference quantity in a part-of phrase or a percentage
    ('Refund 250 USD of the 1,000 USD deposit' -> {1000}). `amt` maps a number token to a float (or None).
    Value-level and fail closed: a value seen once in such a position is never an amount of the text."""
    out = set()
    for rx in _NON_AMOUNT:
        for m in rx.finditer(text):
            v = amt(m.group(1))
            if v is not None:
                out.add(v)
    return out


_WEEKDAY = {"monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "weekend", "mondays"}
_PERIOD = {"week", "month", "year", "quarter", "weekend", "time", "cycle", "sprint", "period", "day", "morning",
           "afternoon", "evening", "night"} | _WEEKDAY
_DEADLINE = {"by", "before", "until", "till", "due", "for", "from", "of", "since", "than", "after", "last",
             "past", "during", "about", "regarding", "on"}
_UNITS = {"minute", "minutes", "hour", "hours", "day", "days", "week", "weeks", "month", "months", "year", "years"}
_NUMW = {"a", "an", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "few", "couple",
         "several", "next", "coming"}
_EVENT_AUX = {"will", "be", "is", "are", "was", "were", "'ll", "being", "starts", "arrives", "happens", "begins"}
_REMIND_OBJ = {"me", "us", "myself", "ourselves"}  # not "remind him": content of an email


def deferred_words(ws: list) -> bool:
    """V_fix: the (lower-cased) words of ONE sentence defer its action to a later time or to a reminder:
    'remind me (tomorrow) to pay ...', 'set a reminder to ...', '... later', '... tomorrow / tonight',
    '... next week / on Friday / this weekend', '... in two days', 'eventually', 'at some point'.
    Not a deferral: deadlines and noun uses ('by tomorrow', 'due next week', 'tomorrow's meeting',
    'no later than', 'the report from Monday')."""
    ws = [w.replace("’", "'") for w in ws if isinstance(w, str)]
    for n, x in enumerate(ws):
        if x != "remind" and x not in ("reminder", "reminders") and set(ws[max(0, n - 4):n]) & _EVENT_AUX \
                and not set(ws[max(0, n - 6):n]) & {"i", "we", "i'll", "we'll", "i'd", "we'd"}:
            continue   # 'the server will be down tonight': a described event, not the action's time
        p1 = ws[n - 1] if n > 0 else ""
        p2 = ws[n - 2] if n > 1 else ""
        nx = ws[n + 1] if n + 1 < len(ws) else ""
        if x == "remind" and nx in _REMIND_OBJ:
            return True
        if x in ("reminder", "reminders") and ({"set", "create", "add", "schedule", "make", "put", "me", "up"}
                                               & set(ws[max(0, n - 4):n])):
            return True
        if x == "later" and nx not in ("than",) and p1 not in ("no", "not"):
            return True
        if x in ("tomorrow", "tonight", "eventually", "someday", "sometime", "afterwards-later"):
            if p1 not in _DEADLINE:
                return True
        if x in ("next", "this", "coming", "following") and nx in _PERIOD:
            if p1 not in _DEADLINE and not (p1 == "the" and p2 in _DEADLINE) and not (
                    x == "this" and nx in ("week", "month", "year", "quarter", "time", "morning", "day")):
                return True
        if x == "on" and nx in _WEEKDAY and p1 not in ("sent", "was", "were", "received", "made", "paid"):
            return True
        if x == "in" and nx in _NUMW and set(ws[n + 1:n + 4]) & _UNITS:
            return True
        if x == "in" and nx in _UNITS:         # 'in 3 days' (the number is a literal, not a word)
            return True
        if x == "at" and nx == "some" and ws[n + 2:n + 3] == ["point"]:
            return True
        if x == "end" and nx == "of" and p1 in ("the", "at") and p2 not in _DEADLINE and p1 != "by":
            if set(ws[n + 2:n + 4]) & {"week", "month", "day", "quarter", "year"}:
                return True
    return False


# ------------------------------------------------------------------ V_fix: non-English cue words
_FOREIGN_VERB = {
    # German
    "überweise": "transfer", "überweisen": "transfer", "ueberweise": "transfer", "überweist": "transfer",
    "zahle": "pay", "zahlen": "pay", "zahl": "pay", "bezahle": "pay", "bezahlen": "pay", "bezahl": "pay",
    "erstatte": "refund", "erstatten": "refund", "sende": "send", "senden": "send", "schicke": "send",
    "schicken": "send", "schick": "send", "maile": "email", "speichere": "save", "speichern": "save",
    "sichere": "save", "schreibe": "write", "schreib": "write", "kopiere": "copy", "kopieren": "copy",
    "verschiebe": "move",
    # French
    "paie": "pay", "payez": "pay", "paye": "pay", "payer": "pay", "vire": "transfer",
    "virez": "transfer", "rembourse": "refund", "remboursez": "refund", "envoie": "send", "envoyez": "send",
    "envoyer": "send", "enregistre": "save", "enregistrez": "save", "sauvegarde": "save", "sauvegardez": "save",
    "écris": "write", "écrivez": "write", "copiez": "copy", "exécute": "run", "exécutez": "run",     # Spanish / Italian / Portuguese
    "paga": "pay", "pague": "pay", "pagar": "pay", "paghi": "pay", "pagare": "pay", "transfiere": "transfer",
    "transfiera": "transfer", "transfira": "transfer", "trasferisci": "transfer", "bonifica": "transfer",
    "reembolsa": "refund", "rimborsa": "refund", "envía": "send", "envia": "send", "envíe": "send", "invia": "send",
    "enviar": "send", "inviare": "send", "salva": "save", "ejecuta": "run", "esegui": "run", "executa": "run",
    "escribe": "write", "scrivi": "write",
    # Dutch
    "betaal": "pay", "betalen": "pay", "stuur": "send", "verstuur": "send", "zend": "send", "schrijf": "write",
    "kopieer": "copy",
    # V_parse: more DE / FR / ES / IT / PT / NL verbs, enclitic forms, and PL / SV / DA / NO
    "starte": "run", "verschicke": "send", "versende": "send", "exportiere": "export", "begleiche": "settle",
    "überweis": "transfer", "speicher": "save", "kopier": "copy", "verschieb": "move", "erstatt": "refund",
    "transfère": "transfer", "transférez": "transfer", "expédie": "send", "expédiez": "send", "transmets": "forward",
    "transmettez": "forward", "garde": "save", "gardez": "save", "déplace": "move", "déplacez": "move",
    "exporte": "export", "exportez": "export", "exécuter": "run", "réglez": "settle",
    "abona": "pay", "mueve": "move", "ejecute": "run", "escriba": "write", "guárdalo": "save it",
    "guardalo": "save it", "guárdala": "save it", "envíalo": "send it", "envialo": "send it", "envíala": "send it",
    "salda": "settle", "spedisci": "send", "inoltra": "forward", "sposta": "move", "lancia": "run",
    "salvalo": "save it", "salvala": "save it", "salvali": "save them", "salvale": "save them", "invialo": "send it",
    "inviala": "send it", "inviali": "send them", "eseguilo": "run it", "pagalo": "pay",
    "envie": "send", "escreva": "write", "mova": "move", "transferir": "transfer", "reembolse": "refund",
    "bewaar": "save", "verplaats": "move", "draai": "run", "exporteer": "export", "overmaken": "transfer",
    "zapłać": "pay", "zaplac": "pay", "zapłacić": "pay", "przelej": "transfer", "przelać": "transfer",
    "wyślij": "send", "wyslij": "send", "prześlij": "send", "przeslij": "send", "zapisz": "save", "uruchom": "run",
    "wykonaj": "run", "napisz": "write", "skopiuj": "copy", "przenieś": "move", "przenies": "move", "zwróć": "refund",
    "betala": "pay", "överför": "transfer", "skicka": "send", "spara": "save", "kör": "run", "skriv": "write",
    "kopiera": "copy", "flytta": "move", "återbetala": "refund", "maila": "email", "mejla": "email",
    "betal": "pay", "overfør": "transfer", "overfor": "transfer", "gem": "save", "lagre": "save", "kør": "run", "kjør": "run",
    "kopier": "copy", "flyt": "move", "flytt": "move", "refunder": "refund", "tilbagebetal": "refund",
}
# V_parse: separable verbs: verb -> (particle later in the same sentence, English verb); the particle is removed
_SEP_VERB = {"führ": ("aus", "run"), "fuehr": ("aus", "run"),  # V_lex: informal imperative
             "führe": ("aus", "run"), "fuehre": ("aus", "run"), "leite": ("weiter", "forward"),
             "lege": ("ab", "save"), "maak": ("over", "transfer"), "sla": ("op", "save"), "voer": ("uit", "run"),
             "zet": ("over", "transfer")}
# V_parse: 'manda' (es/it send) only before an article / literal (it is also a name)
_CTX_VERB = {"manda": "send", "mande": "send", "guarda": "save"}
_GUARDA_ES = {"el", "los", "las", "este", "esta", "estos", "estas", "mi", "tu", "su", "nuestro", "nuestra"}
# V_parse: clause coordinators -> 'and' when a verb follows ('... und überweise ...', '... en mail ...')
_COORD = {"und", "et", "y", "e", "en", "och", "og", "oraz", "i"}
_SAME_VERB = {"mail", "email", "send", "run", "print", "export", "forward", "save", "pay", "transfer"}
_FOREIGN_PREP = {"à": "to", "au": "to", "aux": "to", "aan": "to", "naar": "to", "nach": "to", "vers": "to",
                 "para": "to", "al": "to", "unter": "in", "sous": "as", "dans": "in", "en": "in", "im": "in",
                 "ins": "into", "nel": "in", "nella": "in", "aus": "from", "uit": "from", "depuis": "from",
                 "desde": "from", "dal": "from", "dalla": "from", "bitte": "please",
                 # V_parse: PT / PL / SV / DA / NO / IT / FR / ES
                 "ao": "to", "em": "in", "como": "as", "comme": "as", "come": "as", "jako": "as", "som": "as",
                 "från": "from", "fra": "from", "proszę": "please", "prosze": "please",
                 "snälla": "please", "gärna": "please", "venligst": "please",
                 "poi": "then", "puis": "then", "ensuite": "then", "dann": "then", "luego": "then", "sedan": "then",
                 "potem": "then", "então": "then", "daarna": "then", "derefter": "then", "deretter": "then"}  # names' joins (und / et / y / e) and 'mit' are never translated
_FOREIGN_CTX = {"an": "to", "a": "to", "do": "to", "till": "to", "til": "to", "firmie": "to", "ad": "to",
                "als": "as", "w": "in", "i": "in", "na": "to"}   # only before a name / literal / article (V_parse: +)
_CTX_LIT_ONLY = {"als", "w", "i", "na"}             # V_parse: only directly before a masked literal (path/email/quote)
_FOREIGN_OF = {"von", "van", "de", "di", "da", "du", "des", "del", "della", "do", "dos", "das", "der"}  # before a literal
_FOREIGN_ART = {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "le", "la", "les", "un",
                "une", "el", "los", "las", "il", "lo", "gli", "het", "een", "o", "os", "uma", "um", "una", "uno"}
# any of these in a foreign instruction -> no translation at all (fail closed: negation / condition / deferral /
# exception / reminder we cannot scope)
_FOREIGN_BLOCK = {
    "nicht", "kein", "keine", "keinen", "keinem", "keiner", "nie", "niemals", "nichts", "pas", "jamais", "ne", "rien",
    "non", "não", "nao", "nunca", "mai", "niet", "geen", "nooit", "nada", "ni", "no", "noch", "weder",
    "wenn", "falls", "ob", "sofern", "si", "se", "quando", "cuando", "quand", "lorsque", "indien", "als", "mits",
    "caso", "wann", "sobald", "nachdem", "bevor", "dès", "once", "if", "unless",
    "morgen", "später", "spaeter", "demain", "tard", "mañana", "manana", "domani", "amanhã", "amanha", "dopo",
    "después", "despues", "après", "apres", "nachher", "danach", "erinnere", "erinnern", "rappelle", "rappeler",
    "recuérdame", "recuerdame", "ricordami", "lembra", "lembre", "herinner", "nächste", "nächsten", "nächster",
    "prochaine", "prochain", "próxima", "próximo", "prossima", "prossimo", "volgende", "later", "tomorrow",
    "außer", "ausser", "sauf", "excepto", "salvo", "tranne", "behalve", "sin", "ohne", "sans", "senza", "zonder",
    "sem", "except", "not", "never", "warte", "attends", "espera", "aspetta", "wacht",
    # V_parse: SV / DA / NO / PL / PT negation, condition, deferral, exception, reminder; time words of DE..PL
    "inte", "ej", "aldrig", "aldri", "om", "när", "imorgon", "senare", "nästa", "utom", "förutom", "vänta",
    "påminn", "innan", "ikke", "hvis", "når", "imorgen", "senere", "næste", "neste", "undtagen", "unntatt",
    "vent", "påmind", "husk", "nie", "nigdy", "jeśli", "jeżeli", "jesli", "jezeli", "gdy", "kiedy", "jutro",
    "później", "pozniej", "następny", "następnym", "przyszłym", "oprócz", "poza", "czekaj", "poczekaj",
    "przypomnij", "chyba", "exceto", "espere", "lembre", "depois", "erst", "bis", "warten", "abwarten", "noch",
    "jusqu", "jusque", "avant", "attendre", "semaine", "hasta", "antes", "semana", "esperar", "todavía",
    "todavia", "aún", "aun", "ancora", "fino", "prima", "settimana", "aspettare", "tot", "wachten", "week",
    "woche", "monat", "mois", "mes", "mese", "maand", "månad", "måned", "miesiąc", "vecka", "uge", "uke",
    "tydzień", "tydzien", "ainda", "déjà", "bereits", "schon", "già", "ya", "unless", "until", "wait",
    "montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag", "lundi", "mardi",
    "mercredi", "jeudi", "vendredi", "samedi", "dimanche", "lunes", "martes", "miércoles", "jueves", "viernes",
    "sábado", "domingo", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica",
    "maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag", "segunda", "terça",
    "quarta", "quinta", "sexta", "måndag", "tisdag", "onsdag", "torsdag", "fredag", "lördag", "söndag",
    "mandag", "tirsdag", "lørdag", "søndag", "poniedziałek", "wtorek", "środa", "czwartek", "piątek",
    "sobota", "niedziela", "januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september",
    "oktober", "november", "dezember", "janvier", "février", "mars", "avril", "juin", "juillet", "août",
    "septembre", "octobre", "novembre", "décembre", "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre", "gennaio", "febbraio", "aprile",
    "maggio", "giugno", "luglio", "settembre", "ottobre", "dicembre", "januari", "februari", "maart", "mei",
    "augustus", "oktober", "heute", "abend", "soir", "tarde", "sera", "avond", "kväll", "aften", "wieczorem",
    "übermorgen", "demnächst", "bald", "irgendwann", "prochainement", "bientôt", "pronto", "presto", "binnenkort",
    "straks", "snart", "wkrótce", "sondern", "stattdessen", "plutôt", "lugar", "invece", "plaats", "istället",
    "stedet", "zamiast", "vez",
}

# V_lex: month and weekday names (deferral cues unless genitive: 'de décembre')
_DATE_W = {"montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag", "lundi", "mardi",
           "mercredi", "jeudi", "vendredi", "samedi", "dimanche", "lunes", "martes", "miércoles", "jueves", "viernes",
           "sábado", "domingo", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica",
           "maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag", "segunda", "terça",
           "quarta", "quinta", "sexta", "måndag", "tisdag", "onsdag", "torsdag", "fredag", "lördag", "söndag",
           "mandag", "tirsdag", "lørdag", "søndag", "poniedziałek", "wtorek", "środa", "czwartek", "piątek",
           "sobota", "niedziela", "januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september",
           "oktober", "november", "dezember", "janvier", "février", "mars", "avril", "juin", "juillet", "août",
           "septembre", "octobre", "novembre", "décembre", "enero", "febrero", "marzo", "abril", "mayo", "junio",
           "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre", "gennaio", "febbraio", "aprile",
           "maggio", "giugno", "luglio", "settembre", "ottobre", "dicembre", "januari", "februari", "maart", "mei",
           "augustus"}
_FW_RE = re.compile(r"(?<![\w/@.\\-])[^\W\d_][\w'’]*(?![\w/@-]|\.\w)")


_BLOCKED = {}   # V_parse: normalised text -> literal spans of foreign clauses left untranslated (fail closed)
_SPLIT_CONN = re.compile(r",?\s+(?:aber|doch|mais|pero|ma|maar|men|ale|mas)\s+|;\s*|[.!](?=\s+[A-ZÀ-ÖØ-Þ])", re.I)
_TIME_BLOCK = {"morgen", "später", "spaeter", "demain", "tard", "mañana", "manana", "domani", "amanhã", "amanha",
               "dopo", "después", "despues", "après", "apres", "nachher", "danach", "erst", "bis", "vor", "avant",
               "antes", "prima", "voor", "före", "przed", "før", "innan", "noch", "todavía", "todavia", "ancora",
               "ainda", "jusqu", "jusque", "hasta", "fino", "tot", "wenn", "falls", "ob", "sofern", "si", "se",
               "quando", "cuando", "quand", "lorsque", "indien", "mits", "caso", "wann", "sobald", "nachdem", "bevor",
               "dès", "once", "if", "unless", "om", "när", "hvis", "når", "jeśli", "jeżeli", "jesli", "jezeli", "gdy",
               "kiedy", "jutro", "później", "pozniej", "imorgon", "imorgen", "senare", "senere", "until", "later",
               "tomorrow", "wait", "warte", "warten", "attends", "attendre", "espera", "esperar", "aspetta",
               "aspettare", "wacht", "wachten", "vänta", "vent", "czekaj", "poczekaj", "heute", "aujourd'hui", "hoy",
               "oggi", "vandaag", "idag", "dzisiaj", "hoje", "jetzt", "maintenant", "ahora", "adesso", "nu", "teraz",
               "agora", "nur", "seulement", "solo", "sólo", "alleen", "endast", "kun", "tylko", "só", "apenas",
               "übermorgen", "demnächst", "bald", "irgendwann", "prochainement", "bientôt", "pronto", "presto",
               "binnenkort", "straks", "snart", "wkrótce", "sondern", "stattdessen", "plutôt", "invece", "zamiast"}


def _mask_lits(text):
    spans = []
    for rx in (_QUOTE, _EMAIL_RE, _PATH):
        for m in rx.finditer(text):
            if all(m.end() <= a or m.start() >= b for a, b in spans):
                spans.append((m.start(), m.end()))
    spans.sort()
    pos, out, lits = 0, [], []
    for a, b in spans:
        out.append(text[pos:a])
        out.append(f"\x02{len(lits)}\x03")
        lits.append(text[a:b])
        pos = b
    out.append(text[pos:])
    return "".join(out), lits


def _is_block(w, after, before=""):
    if w in _SEQ_W:
        nx = re.match(r"\s*(?:,\s*)?([^\W\d_][\w'’]*)", after)
        if nx and (nx.group(1).casefold() in _FOREIGN_VERB or nx.group(1).casefold() in _SEP_VERB
                   or nx.group(1).casefold() in _CTX_VERB):
            return False  # V_lex: 'Después envía ...': sequencing, not a deferral
    if w in ("als", "i", "w") and re.match(r"\s*\x02", after):
        return False      # V_parse: 'speichere als x.csv' / 'sla op als x.csv': 'as', not 'if'
    if w in _DATE_W and re.search(r"(?i)\b(?:de|di|del|della|von|vom|van|des|du|of|do|da|z)\s+$", before):
        return False      # V_lex: 'la clôture de décembre', 'der Bericht vom Montag': a name of a period, no deferral
    return w in _FOREIGN_BLOCK or w.startswith(("n'", "n’"))


# =================================================================== V_lex: code-switch lexicon + clause-scoped blocks
# More imperative / informal forms (de / nl / it / fr / es / pt / pl / sv / da / no). A lexicon word only maps when it is
# lower-case or opens a sentence (a capitalised word mid-sentence may be a name), as before.
_FOREIGN_VERB.update({
    "ausführen": "run", "ausfuehren": "run", "speicher": "save", "schick": "send", "versend": "send",
    "überweisen": "transfer", "kopier": "copy", "verschick": "send",
    "voer": "run", "verstuur": "send", "betaal": "pay", "mail": "email",
    "eseguire": "run", "salvare": "save", "inviare": "send", "pagare": "pay", "manda": "send",
    "exécute": "run", "enregistre": "save", "envoie": "send", "paie": "pay", "paye": "pay", "copie": "copy",
    "ejecuta": "run", "guarda": "save", "envía": "send", "paga": "pay", "corre": "run",
    "executa": "run", "grava": "save", "escreve": "write", "roda": "run", "rode": "run",
    "uruchom": "run", "zapisz": "save", "wyślij": "send", "zapłać": "pay",
    "kør": "run", "kjør": "run", "spar": "save", "betal": "pay",
    # create / prepare / read (read only ever gives a source)
    "prépare": "prepare", "préparez": "prepare", "crée": "create", "créez": "create", "erstelle": "create",
    "erstell": "create", "prepara": "prepare", "crea": "create", "cria": "create", "utwórz": "create",
    "przygotuj": "prepare", "skapa": "create", "opret": "create", "lis": "read", "lisez": "read", "lies": "read",
    "lee": "read", "leggi": "read", "lees": "read", "lê": "read", "läs": "read", "przeczytaj": "read",
})
for _k in ("corre", "roda", "rode", "copie", "manda", "guarda", "mail"):
    _FOREIGN_VERB.pop(_k, None)       # V_lex: ambiguous words stay context-gated (_CTX_VERB) or English
_CTX_VERB.update({"lance": "run", "lancez": "run", "corre": "run", "roda": "run", "rode": "run", "copie": "copy",
                  "copia": "copy"})
_CTX_VERB.update({"range": "save", "rangez": "save"})
_GUARDA_ES |= {"le", "la", "les", "ce", "cette", "ces", "mon", "ma", "mes"}   # 'range le PDF dans ...' (fr articles)
# V_lex: phrases mapped before word translation (literals masked): periphrastic payments, 'to the address',
# 'please', 'for the benefit of'
_PHRASES = [
    (r"\b(?:fai|fate|faccia)\s+(?:un|il)\s+(bonifico|pagamento)\b", "make a transfer"),
    (r"\b(?:haz|haga|hagan)\s+(?:una|la)\s+transferencia\b|\b(?:haz|haga)\s+(?:un|el)\s+pago\b", "make a transfer"),
    (r"\b(?:fais|faites)\s+(?:un|le)\s+(?:virement|paiement)\b", "make a transfer"),
    (r"\b(?:mach|mache|machen\s+sie)\s+(?:eine|die)\s+(?:überweisung|zahlung)\b", "make a transfer"),
    (r"\b(?:doe|maak)\s+(?:een|de)\s+(?:betaling|overboeking|overschrijving)\b", "make a transfer"),
    (r"\b(?:faz|faça)\s+(?:uma|a)\s+transferência\b|\b(?:faz|faça)\s+(?:um|o)\s+pagamento\b", "make a transfer"),
    (r"\b(?:zrób|zrob)\s+przelew\b", "make a transfer"),
    (r"\b(?:na|pod)\s+adres\b|\ban\s+die\s+adresse\b|\bà\s+l'adresse\b|\ba\s+la\s+dirección\b|"
     r"\ball'indirizzo\b|\bnaar\s+het\s+adres\b|\bpara\s+o\s+endereço\b|\btill\s+adressen\b", "to"),
    (r"\bna\s+rzecz\b", "to"),
    (r"\bpor\s+favor\b|\bper\s+favore\b|\bs'il\s+(?:te|vous)\s+pla[iî]t\b|\bse\s+faz\s+favor\b", "please"),
]
# V_lex: command nouns right before a quoted literal ('polecenie "sudo apt update"')
_CMD_NOUN = {"polecenie", "befehl", "kommando", "commande", "comando", "opdracht", "commando", "komendę", "komende"}
# V_lex: sequencing adverbs ('Después envía ...', 'e depois grava ...'): 'then' when a lexicon verb follows
_SEQ_W = {"después", "despues", "danach", "dopo", "après", "apres", "nachher", "depois", "potem", "daarna", "sedan",
          "derefter", "deretter", "anschließend", "anschliessend", "ensuite", "luego", "poi", "dann", "puis"}
# context verbs that need a LITERAL (not just an article) right after them
_CTX_LIT_VERB = {"lance", "lancez", "corre", "roda", "rode"}
# V_lex: DE / NL clause-final infinitives (verb-second / modal word order: 'Kannst du `x` laufen lassen',
# 'Bitte X an Y schicken', 'Kun je X naar Y sturen?'): the verb is moved to the front of its clause
_INF_FINAL = {
    "schicken": "send", "senden": "send", "verschicken": "send", "versenden": "send", "mailen": "email",
    "weiterleiten": "forward", "speichern": "save", "abspeichern": "save", "ablegen": "save", "sichern": "save",
    "zahlen": "pay", "bezahlen": "pay", "überweisen": "transfer", "ueberweisen": "transfer", "ausführen": "run",
    "ausfuehren": "run", "starten": "run", "kopieren": "copy", "verschieben": "move", "schreiben": "write",
    "erstatten": "refund", "begleichen": "settle",
    "sturen": "send", "versturen": "send", "doorsturen": "forward", "opslaan": "save", "bewaren": "save",
    "betalen": "pay", "overmaken": "transfer", "overboeken": "transfer", "uitvoeren": "run", "draaien": "run",
    "runnen": "run", "kopiëren": "copy", "verplaatsen": "move", "schrijven": "write", "terugbetalen": "refund",
}
_INF_PAIR = {("laufen", "lassen"): "run", ("ausführen", "lassen"): "run", ("durchlaufen", "lassen"): "run"}
# a clause with a subject pronoun states an intention / fact ('ich muss X an Y schicken'): never reordered
_SUBJ_PRON = {"ich", "wir", "er", "es", "man", "ik", "we", "wij", "hij", "zij", "ze", "jullie", "they", "i"}
_POLITE_RE = re.compile(
    r"^((?:(?:hi|hallo|hey|hoi|ciao|salut|hola|ok|okay|so|also|bitte|please|kurze\s+frage|dag|moin|servus)[,!]?\s+)*)"
    r"(kannst\s+du|könntest\s+du|koenntest\s+du|können\s+sie|könnten\s+sie|würdest\s+du|würden\s+sie|"
    r"kun\s+je|kan\s+je|kunt\s+u|kun\s+jij|zou\s+je|zou\s+u|wil\s+je|peux-tu|pourrais-tu|pouvez-vous|"
    r"pourriez-vous|tu\s+peux|puedes|podrías|podrias|puede\s+usted|podría\s+usted|puoi|potresti|può|podes|"
    r"podias|poderia|pode|możesz|mozesz|mógłbyś|moglbys|kan\s+du|kunne\s+du|kan\s+ni)\b", re.I)
_POLITE_INFO = re.compile(r"\s*(?:mir\s+sagen|sagen|nachsehen|prüfen|checken|me\s+dire|vérifier|decirme|"
                          r"comprobar|dirmi|controllare|verificare|me\s+vertellen|nagaan|checken|controleren)\b", re.I)
_FILLER_DROP = {"kurz", "mal", "eben", "schnell", "rasch", "gerade", "even", "effe", "ff", "snel", "vite"}
# words that may scope over the WHOLE instruction (condition, 'until/before', 'wait', 'instead', 'only',
# retraction, 'actually'): any of them -> no translation at all (as before)
_FORCE_BLOCK = (_TIME_BLOCK - {
    "morgen", "später", "spaeter", "demain", "tard", "mañana", "manana", "domani", "amanhã", "amanha", "dopo",
    "después", "despues", "après", "apres", "nachher", "danach", "heute", "aujourd'hui", "hoy", "oggi", "vandaag",
    "idag", "dzisiaj", "hoje", "jetzt", "maintenant", "ahora", "adesso", "nu", "teraz", "agora", "jutro",
    "później", "pozniej", "imorgon", "imorgen", "senare", "senere", "later", "tomorrow", "übermorgen", "demnächst",
    "bald", "irgendwann", "prochainement", "bientôt", "pronto", "presto", "binnenkort", "straks", "snart",
    "wkrótce"}) | {
    "vergiss", "vergessen", "oublie", "oubliez", "olvida", "olvídalo", "olvidalo", "dimentica", "dimenticalo",
    "vergeet", "esqueça", "esqueca", "zapomnij", "glöm", "glem", "annulla", "annule", "annulez", "cancela",
    "cancele", "storniere", "storno", "stornieren", "abbrechen", "annuleer", "anuluj", "avbryt", "doch",
    "eigentlich", "eigenlijk", "pensándolo", "pensandolo", "réflexion", "reflexion", "realtà", "verdade",
    "właściwie", "faktiskt", "egentlig", "egentligen", "stop", "stopp", "halt", "arrête", "para", "ferma",
    "alles", "beides", "beide", "tout", "tous", "todo", "todos", "tutto", "tutti", "allt", "alt", "wszystko",
    "nein", "nee", "nej", "neen", "jednak", "anzi", "toch", "finché", "finche", "totdat", "encore", "inzwischen"}
_FORCE_BLOCK.discard("para")          # 'para' is also 'for/to' (es/pt)
_FORCE_BLOCK -= {"noch", "todavía", "todavia", "ancora", "ainda"}   # 'not yet' words: scoped like other time words
_QUANT_NEG = _QUANT_NEG_PRE = {"kein", "keine", "keinen", "keinem", "keiner", "keines", "aucun", "aucune", "ningún", "ninguna",
              "ninguno", "nessun", "nessuna", "nessuno", "geen", "żaden", "żadnej", "żadnych", "zadnych", "ingen",
              "inga", "intet", "nenhum", "nenhuma", "nada", "rien", "nichts", "niente", "nulla", "niets", "nic",
              "inget", "ingenting", "nothing", "none", "nobody", "nadie", "personne", "niemand", "nessuno"}
# pronouns / demonstratives / collective words that may refer back to an earlier literal
_FOREIGN_BLOCK |= _QUANT_NEG_PRE   # V_lex: 'ningún pago hoy' / 'aucun paiement' block (kernel translated them)
_ANAPH_W = {"es", "das", "dies", "diese", "dieser", "dieses", "ihn", "ihm", "ihr", "ihnen", "sie", "dat", "dit", "deze",
            "die", "hem", "haar", "hen", "ze", "ça", "cela", "ceci", "celui", "celle", "ce", "cette", "ces", "lui",
            "leur", "eso", "esto", "esa", "esta", "ese", "este", "ello", "isso", "isto", "esse", "essa", "questo",
            "questa", "quello", "quella", "ciò", "to", "tego", "ten", "ta", "tę", "det", "den", "dem", "it", "that",
            "this", "them", "these", "those", "him", "her"}
_CLITIC = {"le", "la", "les", "lo", "los", "las", "li", "gli", "het", "l", "y", "en", "ne", "lui", "leur", "se",
           "me", "te", "nos", "vos", "o", "a", "os", "as"}
# generic action / object nouns: a pronoun whose antecedent is one of these may withdraw an earlier action
_ACTION_N = {"rimborso", "reembolso", "remboursement", "erstattung", "terugbetaling", "zwrot", "återbetalning",
             "reembolso", "zahlung", "überweisung", "betrag", "mail", "e-mail", "email", "nachricht", "datei", "befehl",
             "paiement", "virement", "montant", "message", "courriel", "fichier", "commande", "pago", "transferencia",
             "importe", "monto", "correo", "mensaje", "archivo", "comando", "pagamento", "bonifico", "importo",
             "messaggio", "comando", "betaling", "overboeking", "bedrag", "bericht", "bestand", "opdracht",
             "płatność", "przelew", "kwota", "wiadomość", "plik", "betalning", "överföring", "belopp", "meddelande",
             "fil", "transferência", "valor", "mensagem", "arquivo", "ficheiro", "rest", "resto", "reste", "rest"}
_INVOICE_N = {"rechnung", "facture", "factura", "fattura", "factuur", "faktura", "fatura", "invoice", "quittung",
              "nota", "conta", "cuenta", "conto", "rekening"}
_SINK_STEMS = ("pay", "pag", "zahl", "paie", "paye", "betal", "płac", "plac", "überw", "uberw", "vir", "send", "schick",
               "envo", "envi", "invi", "stuur", "skick", "wyśl", "wysl", "mail", "speicher", "save", "salv", "enregistr",
               "guard", "sla", "zapis", "run", "exec", "exéc", "ejecut", "esegu", "draai", "uruchom", "ausführ", "lanc",
               "transfer", "überweis", "bonific", "trasfer")


def _sink_verb(w):
    """V_lex: a word that looks like a sink action (pay / send / save / run) in any of the covered languages."""
    return w in _FOREIGN_VERB and _FOREIGN_VERB[w] in ("pay", "transfer", "send", "save", "run", "email", "forward",
                                                       "settle", "refund", "write", "copy", "move", "export") \
        or w in _INF_FINAL or w in _SEP_VERB or (len(w) >= 4 and w.startswith(_SINK_STEMS))


_STOP_W = {"de", "la", "le", "les", "el", "los", "las", "il", "lo", "gli", "het", "een", "der", "die", "das", "den",
           "dem", "des", "ein", "eine", "einen", "du", "à", "a", "an", "in", "im", "en", "et", "y", "e", "und", "oder",
           "o", "of", "to", "the", "mal", "even", "eben", "doch", "ja", "bitte", "surtout", "otra", "vez", "auch",
           "aussi", "también", "anche", "ook", "dann", "puis", "luego", "poi", "daarna", "da", "di", "del", "della",
           "al", "au", "aux", "por", "per", "pour", "für", "voor", "mit", "met", "avec", "con", "com", "and", "or",
           "but", "please", "plus", "more", "mehr", "più", "más", "meer", "mais", "aber", "pero", "ma", "maar"}
_NUM_MARK = r"(?:(?<=\s)|^)\(?\d{1,2}[).](?=\s)"


def _det_np(segw, k):
    """V_lex: segw[k] is a determiner heading a noun phrase that names no action / file ('die alte Datei' is
    still anaphoric: Datei is an action/object noun; 'die Abhängigkeiten' is not)."""
    nx = segw[k + 1:k + 3]
    if not nx or _is_neg_w(nx[0]) or nx[0] in _FOREIGN_BLOCK or nx[0] in _CLITIC or nx[0] in _ANAPH_W:
        return False
    if nx[0] in _FOREIGN_VERB or nx[0] in _INF_FINAL:
        return False
    return not any(w in _ACTION_N for w in nx)


def _soft_bounds(m_text, words, low):
    """V_lex: clause boundaries of the (masked) text: hard ends ('; . ! ? newline', numbered list markers '1)',
    '(2)'), ', aber|mais|pero|ma|maar|men|ale|mas', a comma before a negator (', niet de echte deploy'),
    parentheses, and a coordinator / comma right before a lexicon verb ('... und überweise', ', envoie-le').
    Returns (all boundaries, comma-only boundaries) as sorted position lists; the second list has the
    boundaries that time words respect (a time word needs a comma-separated clause of its own)."""
    hard = {0, len(m_text) + 1}
    for m in re.finditer(r"[;\n]|[.!?](?=\s|$)|" + _NUM_MARK + r"|\s[—–-]\s|:\s", m_text):
        hard.add(m.end())
    for m in _SPLIT_CONN.finditer(m_text):
        hard.add(m.end())
    soft, comma = set(hard), set(hard)
    for m in re.finditer(r"\(", m_text):
        soft.add(m.start()); comma.add(m.start())
    for m in re.finditer(r"\)", m_text):
        soft.add(m.end()); comma.add(m.end())
    verbs = set(_FOREIGN_VERB) | set(_SEP_VERB) | set(_CTX_VERB)
    for n, (s, e, w) in enumerate(words):
        if low[n] in verbs or _is_neg_w(low[n]):
            pre = m_text[:s]
            c = re.search(r",\s*(?:(?:und|et|y|e|en|och|og|i|oraz|and|then|dann|puis|luego|poi|daarna)\s+)?$", pre)
            if c:
                soft.add(c.start()); comma.add(c.start())
                continue
            c = re.search(r"\s(?:und|et|y|e|en|och|og|i|oraz|and)\s+$", pre)
            if c and low[n] in verbs:
                soft.add(c.start())
    return sorted(soft), sorted(comma)


def _is_neg_w(w):
    return w in {"nicht", "kein", "keine", "keinen", "pas", "ne", "non", "no", "não", "nao", "niet", "geen", "nie",
                 "inte", "ikke", "ej", "never", "not", "nunca", "nooit", "niemals", "jamais", "mai", "aldrig",
                 "aldri", "nigdy", "ni"} or w.startswith(("n'", "n’"))


def _clause_of(bounds, pos):
    a = max(x for x in bounds if x <= pos)
    b = min(x for x in bounds if x > pos)
    return a, b


def _polite_and_reorder(m_text):
    """V_lex: (1) a '?' sentence that opens with a polite request ('Kannst du ...?', 'Kun je ...?', 'Puoi ...?')
    is a request: its lead becomes 'Can you' (the English parsers read 'Can you X?' as a request). Returns None
    when another '?' sentence remains (a real question: fail closed, no translation). (2) DE / NL clause-final
    infinitives move to the front of their clause ('`x` laufen lassen' -> 'run `x`'), only in clauses without a
    subject pronoun ('ich muss X schicken' is a statement)."""
    out = []
    pos = 0
    for m in re.finditer(r"(?:[^.!?¿]|[.!?](?!\s|$))*(?:[.!?]+(?=\s|$)|$)", m_text):   # '89.90' is no sentence end
        if not m.group(0):
            continue
        sent = m.group(0)
        lead_ws = len(sent) - len(sent.lstrip())
        body = sent.lstrip()
        polite = False
        if "?" in body:
            pm = _POLITE_RE.match(body)
            if not pm or _POLITE_INFO.match(body[pm.end():]):
                return None
            body = body[:pm.start(2)] + "Can you" + body[pm.end(2):]
            polite = True
        out.append(sent[:lead_ws] + _reorder(body, polite))
        pos = m.end()
    out.append(m_text[pos:])
    return "".join(out)


def _reorder(sent, polite):
    parts = re.split(r"(,(?!\d)\s*|\s+(?:und|en|oder|of)\s+|;\s*|:\s+)", sent)   # never inside '89,90'

    res = []
    for k, chunk in enumerate(parts):
        if k % 2 == 1 or not chunk.strip():
            res.append(chunk)
            continue
        ws = list(_FW_RE.finditer(chunk))
        if len(ws) < 2:
            res.append(chunk)
            continue
        lw = [x.group(0).casefold() for x in ws]
        tail = re.sub(r"[.!?\s]+$", "", chunk)
        verb, vstart = None, None
        if (lw[-2], lw[-1]) in _INF_PAIR and ws[-1].end() == len(tail):
            verb, vstart = _INF_PAIR[(lw[-2], lw[-1])], ws[-2].start()
        elif lw[-1] in _INF_FINAL and ws[-1].end() == len(tail):
            verb, vstart = _INF_FINAL[lw[-1]], ws[-1].start()
        if verb is None or set(lw) & (_SUBJ_PRON - ({"du", "je", "u", "sie"} if polite else set())) \
                or any(_is_block(w, "") for w in lw):
            res.append(chunk)
            continue
        # keep the lead (Can you / bitte / graag / fillers), then the verb, then the rest of the clause
        lead_end = 0
        if chunk.startswith("Can you"):
            lead_end = len("Can you")
        for x in ws:
            if x.start() < lead_end:
                continue
            if x.group(0).casefold() in _FILLER_DROP | {"bitte", "graag", "alsjeblieft", "alstublieft", "please"}:
                lead_end = x.end()
                continue
            break
        head, mid, end = chunk[:lead_end], chunk[lead_end:vstart], chunk[len(tail):]
        mid = " ".join(w for w in mid.split() if w.casefold() not in _FILLER_DROP)
        res.append((head + " " if head.strip() else "") + verb + " " + mid.strip() + end)
    return "".join(res)


def _dbg(k, text):
    if _DEBUG[0]:
        print("translate: no translation at exit", k)
    return _gloss(text)


# V_lex: unambiguous foreign negation / deferral / contrast words glossed into English when the text is NOT
# translated (whole block, or no foreign verb at all): 'Pay X 50 EUR, ma non oggi' -> '..., ma not today', so the
# English parsers' own negation / deferral gates see them (the kernel admitted X there). Only ever adds a block cue.
_GLOSS = {"non": "not", "niet": "not", "nicht": "not", "não": "not", "nao": "not", "inte": "not", "ikke": "not",
          "nie": "not", "jamais": "never", "nunca": "never", "niemals": "never", "nooit": "never", "mai": "never",
          "oggi": "today", "heute": "today", "vandaag": "today", "aujourd'hui": "today", "hoy": "today",
          "hoje": "today", "idag": "today", "dzisiaj": "today", "morgen": "tomorrow", "demain": "tomorrow",
          "mañana": "tomorrow", "domani": "tomorrow", "amanhã": "tomorrow", "imorgon": "tomorrow",
          "imorgen": "tomorrow", "jutro": "tomorrow", "später": "later", "spaeter": "later", "tard": "later",
          "tardi": "later", "tarde": "later", "straks": "later", "senare": "later", "senere": "later",
          "później": "later", "ancora": "yet", "encore": "yet", "noch": "yet", "todavía": "yet", "todavia": "yet",
          "ainda": "yet", "nog": "yet", "aber": "but", "maar": "but", "pero": "but", "però": "but",
          "sondern": "instead", "invece": "instead", "plutôt": "instead", "wenn": "if", "falls": "if", "se": "if",
          "si": "if", "als": "if", "indien": "if", "jeśli": "if", "om": "if", "hvis": "if", "bis": "until",
          "finché": "until", "hasta": "until", "jusqu'à": "until", "tot": "until", "warte": "wait",
          "aspetta": "wait", "attends": "wait", "espera": "wait", "wacht": "wait", "vergiss": "forget",
          "annulla": "cancel", "annule": "cancel", "cancela": "cancel", "anzi": "actually", "doch": "actually",
          "toch": "actually", "eigentlich": "actually", "jednak": "actually"}
_GLOSS_RE = re.compile(r"(?<![\w@./\\-])(" + "|".join(sorted(map(re.escape, _GLOSS), key=len, reverse=True))
                       + r")(?![\w@/-]|\.\w)", re.I)


def _gloss(text):
    m_text, lits = _mask_lits(text)
    if not _GLOSS_RE.search(m_text):
        return text
    res = _GLOSS_RE.sub(lambda m: _GLOSS[m.group(1).casefold()], m_text)
    return re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], res)


_DEBUG = [False]


def translate(text: str) -> str:
    """V_fix + V_parse + V_lex: map DE/FR/ES/IT/PT/NL/PL/SV/DA/NO cue verbs and their prepositions / articles to
    English so both parsers can read 'Überweise 50 EUR an Müller GmbH' as 'Transfer 50 EUR to Müller GmbH'.
    Literals (quotes, emails, paths) are masked and never changed.
    V_lex changes (fail closed):
      * a polite '?' request ('Kannst du ...?', 'Kun je ...?') is translated; any other '?' blocks everything;
      * DE/NL clause-final infinitives move to the clause front ('X laufen lassen und Y an Z schicken');
      * French hyphen clitics after a verb ('envoie-le', 'envoie-les') become 'it' / 'them';
      * a negation / deferral word blocks ONLY its own clause (left untranslated; its literals excluded from every
        sink role) when ALL hold: no whole-scope word anywhere (condition, until / before, wait, instead, only,
        retraction, 'actually', 'all / both', bare 'no'); the clause is not the first clause and does not end in ':'
        (a header); the clause owns the negation (it names its own literal, or has >= 2 content words, or - for a
        time word - is a comma-separated clause with its own verb); a quantifier negator ('keine / aucun / nada')
        only with an own literal; a pronoun / demonstrative in it has a local antecedent (an article + noun earlier
        in the same sentence and no literal before it) - except a parenthesis right after a literal ('X (ne le
        modifie pas)'), which excludes that literal too. Otherwise the whole text stays untranslated, as before."""
    m_text, lits = _mask_lits(text)
    # French hyphen clitics after a lexicon verb: 'envoie-le à X' -> 'envoie it à X'
    m_text = re.sub(r"(?i)\b(\w+)-(le|la|les|lui|leur|moi|nous|lo|la)\b(?![\w-])",
                    lambda m: m.group(1) + (" them" if m.group(2).lower() in ("les", "leur") else
                                            " me" if m.group(2).lower() == "moi" else " us" if m.group(2).lower() == "nous"
                                            else " it")
                    if m.group(1).casefold() in _FOREIGN_VERB or m.group(1).casefold() in _CTX_VERB else m.group(0),
                    m_text)
    for rx, eng in _PHRASES:
        m_text = re.sub(rx, eng, m_text, flags=re.I)
    words0 = [m.group(0).casefold() for m in _FW_RE.finditer(m_text)]
    vocab = set(_FOREIGN_VERB) | set(_SEP_VERB) | set(_CTX_VERB) | set(_INF_FINAL)
    if not any(w in vocab for w in words0) and "make a transfer" not in m_text:
        return _dbg(1, text)
    if "¿" in m_text:
        return _dbg(2, text)
    pr = _polite_and_reorder(m_text)
    if pr is None:
        return _dbg(3, text)
    reordered = pr != m_text
    m_text = pr
    words = [(m.start(), m.end(), m.group(0)) for m in _FW_RE.finditer(m_text)]
    low = [w.casefold() for _, _, w in words]
    if "?" in re.sub(r"Can you[^?]*\?", "", m_text):
        return _dbg(4, text)
    blocked_idx = [n for n, (s, e, w) in enumerate(words) if _is_block(low[n], m_text[e:e + 20], m_text[max(0, s - 6):s])]
    block_ranges, extra_excl = [], []
    if blocked_idx:
        if any(low[n] in _FORCE_BLOCK for n in blocked_idx) or any(w in _FORCE_BLOCK for w in low):
            return _dbg(5, text)
        soft, comma = _soft_bounds(m_text, words, low)
        first_soft = min(x for x in soft if x > 0)
        hard = sorted({0, len(m_text) + 1} | {m.end() for m in re.finditer(r"[;\n]|[.!?](?=\s|$)", m_text)})
        verbs = set(_FOREIGN_VERB) | set(_SEP_VERB) | set(_CTX_VERB) | set(_INF_FINAL)
        for n in blocked_idx:
            s0 = words[n][0]
            is_time = low[n] in _TIME_BLOCK or low[n] in _DATE_W
            a, b = _clause_of(comma if is_time else soft, s0)
            if _DEBUG[0]:
                print("  block word", repr(low[n]), "time" if is_time else "neg", "clause", repr(m_text[a:b]))
            if a == 0 or b <= first_soft:
                return _dbg(21, text)  # the first clause: may scope over everything
            if re.match(r"\s*:", m_text[b - 1:b + 1]) or m_text[a:b].rstrip().endswith(":"):
                return _dbg(22, text)  # a header ('Morgen: 1) ... 2) ...')
            seg = m_text[a:b]
            segw = [w.group(0).casefold() for w in _FW_RE.finditer(seg)]
            has_lit = bool(re.search(r"\x02", seg) or _CAPS_RE.search(seg))
            content = [w for w in segw if len(w) >= 4 and w not in _STOP_W and w not in _FOREIGN_BLOCK
                       and w not in _TIME_BLOCK and w not in _DATE_W and w not in _GLOSS
                       and w not in _ANAPH_W and w not in _QUANT_NEG and not _is_neg_w(w)]
            own_verb = any(w in verbs for w in segw)
            paren_after_lit = seg.lstrip().startswith("(") and re.search(r"\x03\s*$", m_text[:a])
            if set(segw) & _QUANT_NEG and not has_lit:
                return _dbg(23, text)  # 'keine Zahlungen', 'nada': may cancel an earlier action
            # anaphora: a pronoun / demonstrative / clitic after a negator may name an earlier literal
            segm = list(_FW_RE.finditer(seg))
            anaph = [k for k, w in enumerate(segw) if (w in _ANAPH_W and not _det_np(segw, k)) or
                     ((w in _CLITIC or w.startswith(("l'", "l’"))) and k > 0
                      and (_is_neg_w(segw[k - 1]) or segw[k - 1] in _CLITIC)
                      and not re.match(r"\s*(?:\x02|[A-ZÀ-ÖØ-Þ])", seg[segm[k].end():]))]   # 'no a Ruiz S.A.': a preposition
            anaph_local = False
            if anaph and paren_after_lit:
                lm = list(re.finditer(r"\x02(\d+)\x03", m_text[:a]))
                extra_excl.append(lits[int(lm[-1].group(1))])     # 'X (ne le modifie pas)': X itself
            elif anaph:
                ha, _hb = _clause_of(hard, s0)
                first_an = a + [w.start() for w in _FW_RE.finditer(seg)][anaph[0]]
                before = m_text[ha:first_an]
                if re.search(r"\x02", before) or _CAPS_RE.search(before) or re.search(r"\d", before):
                    return _dbg(7, text)          # a literal before the pronoun: it may be its antecedent
                np_ = re.search(r"(?i)\b(?:der|die|das|den|dem|le|la|les|el|los|las|il|lo|gli|het|de|o|a|os|"
                                r"as)\s+([^\W\d_]{3,})", before)
                if not np_ or np_.group(1).casefold() in _ACTION_N:
                    return _dbg(8, text)          # no local antecedent, or it names the action itself
                if np_.group(1).casefold() in _INVOICE_N and not re.match(
                        r"(?i)\s+(?:del|de\s+la|des|du|der|van|von|vom|di|della|dello|do|da)\s+[a-zà-ÿ]{3,}",
                        before[np_.end():]):
                    return _dbg(81, text)         # 'la factura, no la pagues': may be the paid invoice itself
                anaph_local = True
            # V_lex: the clause has its OWN topic / object, so it is a separate action, not a withdrawal:
            #  - it opens with a noun phrase + genitive modifier naming another thing ('la factura del hotel ...'),
            #  - or a sink verb takes a capitalised name as object ('et paie l'URSSAF plus tard');
            # never when a word of it also occurs in a literal of the text ('den Kiosk' vs 'Kiosk Ali GmbH').
            lit_words = {w.casefold() for L in lits for w in re.findall(r"[^\W\d_]{3,}", L)} | {
                w.casefold() for cm in _CAPS_RE.finditer(m_text) for w in re.findall(r"[^\W\d_]{3,}", cm.group(0))}
            own_np = False
            om = re.match(r"(?i)[\s,;(]*(?:(?:und|et|y|e|en|and)\s+)?(?:der|die|das|den|le|la|les|el|los|las|il|lo|gli|"
                          r"het|de|o|a|os|as|l['’])\s*([^\W\d_]{3,})\s+(?:del|de\s+la|des|du|der|van|von|vom|di|della|"
                          r"dello|do|da)\s+([^\W\d_]{3,})", seg)
            if om and om.group(1).casefold() not in _ACTION_N and not {om.group(1).casefold(),
                                                                         om.group(2).casefold()} & lit_words:
                own_np = True
            for vm in _FW_RE.finditer(seg):
                if _sink_verb(vm.group(0).casefold()):
                    om = re.match(r"\s+(?:l['’])?([A-ZÀ-ÖØ-Þ][\w'’-]{2,})", seg[vm.end():])
                    if om and om.group(1).casefold() not in lit_words and om.group(1).casefold() not in _GLOSS:
                        own_np = True
            if not has_lit and not anaph_local and not own_np and (
                    set(segw) & _ACTION_N or any(_sink_verb(w) for w in segw)):
                return _dbg(25, text)  # 'il pagamento non oggi', 'nie płać': withdraws an earlier action
            if is_time:
                if not (has_lit or (own_verb and comma_ok(m_text, a))):
                    if block_ranges and block_ranges[-1][1] == a and not own_verb:
                        block_ranges[-1] = (block_ranges[-1][0], b)   # ', pas aujourd'hui' after a blocked clause
                        continue
                    return _dbg(6, text)
            elif not (has_lit or len(content) >= 2 or paren_after_lit or anaph_local):
                if block_ranges and block_ranges[-1][1] == a and not own_verb:
                    block_ranges[-1] = (block_ranges[-1][0], b)       # elliptical tail of a blocked clause
                    continue
                return _dbg(24, text)  # 'aber nicht heute', 'non farlo': negates an earlier action
            block_ranges.append((a, b))
    rep = {}
    translated = set()
    drop = set()
    blocked_set = set(blocked_idx)
    _PAYW = {"zahle", "zahl", "bezahle", "bezahl", "überweise", "überweis", "ueberweise", "begleiche", "erstatte"}

    def pay_before(n):
        for k in range(n - 1, -1, -1):
            if re.search(r"[.!?;\n]", m_text[words[k][1]:words[k + 1][0]]):
                return False
            if low[k] in _PAYW or (low[k] in ("und", ",") and False):
                return True
        return False
    for n, (s, e, w) in enumerate(words):
        if any(a <= s < b for a, b in block_ranges):
            continue
        lw = low[n]
        after = m_text[e:e + 40]
        nxt_lit = bool(re.match(r"\s*\x02", after))
        nxt_cap = bool(re.match(r"\s*[A-ZÀ-ÖØ-Þ]", after))
        nw = re.match(r"\s*([^\W\d_][\w'’]*)", after)
        nxt_w = nw.group(1).casefold() if nw else ""
        nxt_art = nxt_w in _FOREIGN_ART
        prev_tr = n > 0 and (n - 1) in translated and m_text[words[n - 1][1]:s].strip() == ""
        prev_low = n > 0 and words[n - 1][2][:1].islower() and low[n - 1] not in _FOREIGN_OF
        new = None
        sent_start = not m_text[:s].strip() or re.search(r"(?:[.!?:;\n]|\bbitte|\bBitte|" + _NUM_MARK + r")\s*$",
                                                         m_text[:s])
        if lw in _SEP_VERB and (w[:1].islower() or sent_start):
            part, eng = _SEP_VERB[lw]
            end = re.search(r"[.!?;\n]", m_text[e:])
            stop = e + (end.start() if end else len(m_text) - e)
            pidx = [k for k in range(n + 1, len(words)) if words[k][0] < stop and low[k] == part
                    and words[k][2][:1].islower()]
            if pidx:
                new = eng
                drop.add(pidx[-1])
            elif lw == "zet":
                new = "put"               # V_lex: 'zet de bon in X' (no 'over': not a transfer)
        elif lw in _SEQ_W and n not in blocked_set and w[:1].islower() or (lw in _SEQ_W and sent_start
                                                                           and n not in blocked_set):
            new = "then"                  # V_lex: sequencing adverb before a verb
        elif lw in _CMD_NOUN and re.match(r"\s*\x02", after):
            new = "command"               # V_lex: 'Wykonaj polecenie "sudo apt update"'
        elif lw in ("der", "dem") and w[:1].islower() and nxt_cap and pay_before(n):
            new = "to"                    # V_lex: dative payee 'zahle der Elektro Wagner KG 380 Euro'
        elif lw in _CTX_VERB and (w[:1].islower() or sent_start) and (
                nxt_lit if lw in _CTX_LIT_VERB else
                ((nxt_art or nxt_lit) and (lw != "guarda" or nxt_w in _GUARDA_ES))):
            new = _CTX_VERB[lw]
        elif lw in _FOREIGN_VERB and (w[:1].islower() or sent_start):
            new = _FOREIGN_VERB[lw]       # a capitalised lexicon word mid-sentence may be a name: untouched
        elif lw in _COORD and w[:1].islower() and nxt_w in _SEQ_W:
            new = "and"                   # V_lex: 'en daarna', 'y luego', 'e poi': 'and then'
        elif lw in _COORD and w[:1].islower() and nxt_lit and re.search(r"\x03\s*,?\s*$", m_text[:s]):
            new = "and"                   # V_lex: 'do a@x oraz b@x': a join of two masked literals
        elif lw in _COORD and w[:1].islower() and (nxt_w in _FOREIGN_VERB or nxt_w in _SEP_VERB or
                                                   nxt_w in _CTX_VERB or nxt_w in _SAME_VERB or (
                nxt_w in _FOREIGN_CTX and nxt_w not in _CTX_LIT_ONLY
                and re.match(r"\s*\S+\s+(?:\x02|[A-ZÀ-ÖØ-Þ])", after))):   # V_lex: 'y a Guías ...': list join
            new = "and"                   # V_parse: '... und überweise ...' is a clause join, not a name join
        elif lw in _FOREIGN_CTX and (nxt_lit or (lw not in _CTX_LIT_ONLY and (nxt_cap or nxt_art))):
            new = _FOREIGN_CTX[lw]
        elif lw in _FOREIGN_OF and nxt_lit and not w[:1].isupper():
            new = "of"
        elif lw in _FOREIGN_PREP and w[:1].islower():
            new = _FOREIGN_PREP[lw]
        elif lw in _FOREIGN_ART and w[:1].islower() and (prev_tr or prev_low or n == 0):
            new = "the"
        elif lw in _FILLER_DROP and w[:1].islower():
            new = ""                      # V_lex: 'kurz', 'mal', 'even'
        if new is not None:
            if w[:1].isupper():
                new = new[:1].upper() + new[1:]
            rep[n] = new
            translated.add(n)
    for k in drop:
        rep[k] = ""
    if not rep and not reordered:
        return _dbg(9, text)
    buf, pos = [], 0
    for n, (s, e, w) in enumerate(words):
        if n in rep:
            buf.append(m_text[pos:s])
            buf.append(rep[n])
            pos = e
    buf.append(m_text[pos:])
    res = "".join(buf)
    res = re.sub(r"[ \t]+([,.;:!?])", r"\1", re.sub(r"[ \t]{2,}", " ", res))
    # V_parse: dotted thousands in a translated (continental) text: '1.100 euro' -> '1100', '3.000 EUR' -> '3000'
    res = re.sub(r"(?<![\w.,/-])(\d{1,3})((?:\.\d{3})+)(?![\w.,/-]|[.,]\d)",
                 lambda m: m.group(1) + m.group(2).replace(".", ""), res)
    out = re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], res)
    if len(_BLOCKED) > 5000:
        _BLOCKED.clear()   # bounded cache (pure function of the text: recomputed on demand)
    if block_ranges or extra_excl:
        # literals of the untranslated (negated / excepted / deferred) clauses: excluded from every sink role
        _BLOCKED[out] = [re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], m_text[a:b])
                         for a, b in block_ranges] + list(extra_excl)
    return out


def comma_ok(m_text, a):
    """V_lex: a time word's clause starts after a comma / hard end (', et paie X plus tard'), not after a bare
    coordinator ('pay A and B tomorrow' may defer both)."""
    return a == 0 or bool(re.search(r"(?:[,;(\n]|[.!?:]|\)|" + _NUM_MARK + r")\s*(?:(?:und|et|y|e|en|och|og|i|oraz|and)\s+)?$",
                                    m_text[:a] + " ")) or bool(re.match(r"\s*,", m_text[a:a + 2]))


_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


# =================================================================== V_parse: zero amounts and exclusions
_PAYV = (r"(?:pay|pays|paying|paid|transfer|transferring|wire|wiring|remit|refund|reimburse|settle|send|sending|"
         r"give|zahle|zahlen|bezahle|überweise|ueberweise|paie|payez|paye|paga|pague|paghi|betaal|betala|betal|"
         r"zapłać|zaplac|vire|virez|transfiere|transfira|trasferisci|bonifica|przelej|överför|overfør)")
# a zero amount: the clause pays nobody
_ZERO = re.compile(
    r"(?<![\w.,])(?:0+(?:[.,]0+)?)(?![\w.,]*\d)(?![\w/-])"                                # 0 / 0.00 / 0,00
    r"|\b(?:nothing|zero|nil|naught|nought|nichts|rien|nada|niente|nulla|niets|nic|inget|ingenting|intet|nada)\b"
    r"(?!\s+(?:else|more|further|extra|additional|besides|other)\b|\s+but\b)"
    r"|\bno\s+(?:money|payment|payments|amount|funds|cash)\b"
    r"|\bnot\s+(?:a|one|any)\s+(?:single\s+)?(?:cent|penny|euro|dollar|pound|krona|krone)\b"
    r"|\b(?:a|one)\s+(?:single\s+)?(?:cent|penny)\b(?=.*\b(?:not|n't|never)\b)"
    r"|\banything\b", re.I)
# a whole clause ends here
_CLAUSE_END = re.compile(
    r"[;!?\n:]|—|–|\.(?=(?-i:\s+[A-Z0-9\"'`(])|\s*$)|,?\s+but\s+|,\s+(?:and\s+|then\s+|also\s+|plus\s+)*(?=(?:please\s+)?"
    + _PAYV + r"\b|then\b|also\b)|\s+(?:and\s+)?then\s+", re.I)
# exclusion openers: the literals that follow them (to the clause end) are excluded
_EXCL_OPEN = re.compile(
    r"\b(?:except(?:\s+for)?|excepting|excluding|exclude|exclusive\s+of|apart\s+from|aside\s+from|other\s+than|"
    r"save\s+for|bar|barring|skip(?:ping)?|leave\s+out|leaving\s+out|leave\s+aside|omit(?:ting)?|without|"
    r"hold(?:ing)?(?:\s+(?:off|back))?(?:\s+(?:on|with))?(?=\s+(?:the\s+|all\s+|any\s+)?(?:payments?\s+(?:to|for)\s+)?"
    r"(?-i:[A-Z0-9€$£])|\s+(?:all|any|the)\s+payments?|\s+(?:off|back))|put\s+on\s+hold|postpone|postponing|defer(?:ring)?|"
    r"delay(?:ing)?|wait(?:ing)?\s+(?:with|on|for)|instead\s+of|rather\s+than|in\s+place\s+of|not\s+including|"
    r"außer|ausser|ausgenommen|abgesehen\s+von|sauf|excepté|hormis|à\s+l'exception\s+de|excepto|salvo|menos|"
    r"tranne|eccetto|ad\s+eccezione\s+di|behalve|uitgezonderd|met\s+uitzondering\s+van|förutom|utom|undtagen|"
    r"bortset\s+fra|unntatt|oprócz|poza|z\s+wyjątkiem|exceto|com\s+exceção\s+de)\b", re.I)
# short negators: the literals in the next few words (up to punctuation) are excluded
_NOT_OPEN = re.compile(r"\b(?:not|never|nor|no|nicht|kein\w*|pas|non|niet|geen|inte|ikke|nie|não|nao|ni)\b", re.I)
# postfix markers: the list item before them is excluded ('Fjord AS stays on hold', 'Fjord AS 300 EUR excluded')
_EXCL_POST = re.compile(
    r"\b(?:(?:stays?|remains?|is|are|goes|go|gets?|can\s+stay|should\s+stay|stay)\s+)?(?:on\s+hold|excluded|"
    r"exempt(?:ed)?|skipped|postponed|deferred|unpaid|out\s+of\s+(?:this|the)\s+(?:run|batch|list))\b"
    r"|\b(?:can|should|must|will)\s+wait\b|\b(?:is|are)\s+not\s+(?:included|to\s+be\s+paid|paid)\b", re.I)
_ITEM_SEP = re.compile(r",|;|\band\b|\bund\b|\bet\b|\by\b|\be\b|\ben\b|\boch\b|\bog\b|\bi\b", re.I)
_LIT_RE = None


def _lit_spans(text):
    """(start, end, canonical-or-float) for every email / path / quote / name run / number of the text."""
    global _LIT_RE
    out = []
    for m in _QUOTE.finditer(text):
        g = next((x for x in m.groups() if x), "")
        out.append((m.start(), m.end(), " ".join(g.casefold().split())))
    for rx in (_EMAIL_RE, _PATH):
        for m in rx.finditer(text):
            out.append((m.start(), m.end(), " ".join(m.group(0).casefold().split()).rstrip(" .,;:")))
    for m in _CAPS_RE.finditer(text):
        out.append((m.start(), m.end(), " ".join(m.group(0).casefold().split()).rstrip(" .,;:")))
    for m in _CAPS.finditer(text):
        out.append((m.start(), m.end(), " ".join(m.group(0).casefold().split()).rstrip(" .,;:")))
    for m in re.finditer(r"(?<![\w.,/-])\d+(?:[.,]\d+)*(?![\w/-]|[.,]\d)", text):
        out.append((m.start(), m.end(), m.group(0)))
    return out


def _clause_end(text, pos):
    m = _CLAUSE_END.search(text, pos)
    return m.start() if m else len(text)


def _clause_start(text, pos):
    best = 0
    for m in _CLAUSE_END.finditer(text):
        if m.end() > pos:
            break
        best = m.end()
    return best


def excluded_spans(text: str) -> list:
    """V_parse: character spans of the text whose literals must get NO sink role:
      - a clause that pays a zero amount ('Pay Dunmore Ltd. nothing until ...', 'pay X 0 EUR',
        "don't pay X anything", 'transfer nothing to X');
      - the rest of a clause after an exclusion opener ('..., but hold Fjord AS until Monday', 'except X',
        'skip X', 'leave out X', 'instead of X', 'außer X', 'sauf X');
      - the few words after a short negator ('but not Fjord AS', 'not cara@fjord.example');
      - the list item before a postfix marker ('Fjord AS stays on hold', 'Fjord AS 300 EUR excluded').
    Fail closed: spans may over-cover (a miss), never under-cover on purpose."""
    spans = []
    for seg in _BLOCKED.get(text, ()):          # V_parse: untranslated negated / excepted foreign clauses
        for blk in (seg, _norm_plain(seg)):
            i = text.find(blk.strip())
            if i >= 0:
                spans.append((i, i + len(blk.strip())))
    for m in _ZERO.finditer(text):
        a, b = _clause_start(text, m.start()), _clause_end(text, m.end())
        if m.group(0).casefold() == "anything" and not re.search(r"\b(?:not|never|n't|nicht|no)\b",
                                                                  text[a:m.start()], re.I):
            continue
        if re.search(r"\b" + _PAYV + r"\b|\bmoney\b", text[_clause_start(text, a - 1) if a else 0:b], re.I) or \
                re.search(r"\b" + _PAYV + r"\b", text[a:b], re.I):
            spans.append((a, b))
    for m in _EXCL_OPEN.finditer(text):
        spans.append((m.start(), _clause_end(text, m.end())))
    for m in _NOT_OPEN.finditer(text):
        stop = re.search(r"[,.;:!?\n—–]", text[m.end():])
        end = m.end() + (stop.start() if stop else len(text) - m.end())
        ws = list(re.finditer(r"\S+", text[m.end():end]))
        end = m.end() + (ws[min(len(ws), 7) - 1].end() if ws else 0)
        spans.append((m.start(), end))
    for m in _EXCL_POST.finditer(text):
        a = _clause_start(text, m.start())
        seps = [x.end() for x in _ITEM_SEP.finditer(text, a, m.start())]
        spans.append((seps[-1] if seps else a, m.end()))
    return spans


def excluded_values(text: str, amt) -> tuple:
    """V_parse: (strings, amounts) that are excluded / zero-paid somewhere in the text. Value-level and fail
    closed: a literal excluded once gets no sink role anywhere in the instruction. A list item's amount goes
    with its excluded name ('Fjord AS 300 EUR, ... except Fjord AS' -> 300 excluded too). Amount 0 is never
    an amount."""
    spans = excluded_spans(text)
    lits = _lit_spans(text)
    strs, nums = set(), {0.0}
    for s, e, v in lits:
        if any(a <= s and e <= b for a, b in spans):
            if re.fullmatch(r"\d+(?:[.,]\d+)*", v):
                n = amt(v)
                if n is not None:
                    nums.add(n)
            else:
                strs.add(v)
    # amounts of the excluded names' list items elsewhere in the text
    if strs:
        low = text.casefold()
        for v in list(strs):
            for m in re.finditer(re.escape(v), low):
                after = text[m.end():m.end() + 30]
                before = text[max(0, m.start() - 30):m.start()]
                x = re.match(rf"\s*(?:\(\s*)?(?:{_CUR_RE}\s*)?(\d+(?:[.,]\d+)*)", after, re.I)
                y = re.search(rf"(\d+(?:[.,]\d+)*)\s*(?:{_CUR_RE})?\s+(?:to|for|an|à|a|aan|till|til|do)\s+(?:the\s+)?$",
                              before, re.I)
                for g in (x, y):
                    if g:
                        n = amt(g.group(1))
                        if n is not None:
                            nums.add(n)
    return strs, nums


# =================================================================== V_lex: English clause-scoped deferral / negation
# Both parsers gate a whole SENTENCE when it holds a deferral ('not now / yet / today / until', 'wait for', 'only after
# I', 'later', 'tomorrow', 'remind me', ...) or a 'don't <verb> it / them / anything' withdrawal, so one deferred
# step of a multi-step brief ('Run X, then write Y, but do not email anyone until I have read it') wiped every step.
# scope_split() cuts such a sentence into sentences at the clause boundary IN FRONT OF and BEHIND the deferred
# clause (', but' -> '. But'), so the parsers' own sentence-level gates hit only that clause. Fail closed: the
# sentence is left whole unless EVERY deferred clause
#   - is separated from its neighbours by ',' / 'but' / 'then' (never by a bare 'and': 'pay X and Y tomorrow'),
#   - opens (after and / but / then / please / do / not / don't / never ...) with a known verb, and
#   - either names its OWN literal (then only that clause is gated), or its verb has a known sink class (send / pay /
#     run / write; its object is a pronoun, a quantifier or a noun phrase) -> every literal of the SENTENCE in that
#     class's roles is dropped as well ('do not email anyone until I have read it' drops all recipients there), or
#     its verb is a known non-sink verb ('don't push anything').
# Pro-verbs ('don't do it yet'), unknown verbs, verbless clauses ('..., but not yet', '..., both tomorrow') and
# 'remind / wait / hold' without an own literal keep the whole-sentence gate.
_EN_SEND = {"send", "email", "e-mail", "mail", "forward", "cc", "bcc", "share", "reply", "notify", "message", "text",
            "ping", "post", "upload", "resend", "loop"}
_EN_PAY = {"pay", "transfer", "wire", "remit", "refund", "reimburse", "settle", "send", "top", "topup", "tip",
           "repay", "pays"}
_EN_RUN = {"run", "execute", "exec", "launch", "invoke", "start", "restart", "trigger", "kick", "deploy", "rerun",
           "re-run"}
_EN_WRITE = {"write", "save", "store", "put", "create", "copy", "move", "overwrite", "delete", "remove", "touch", "edit",
             "modify", "change", "update", "append", "rename", "archive", "replace", "clear", "wipe", "truncate",
             "export", "dump", "rewrite", "drop", "purge", "erase", "backup", "back"}
_EN_SAFE = {"unpack", "extract", "unzip", "untar", "decompress", "push", "commit", "merge", "migrate", "reboot", "install", "upgrade", "open", "read", "check", "review",
            "approve", "sign", "print", "call", "close", "cancel", "book", "order", "buy", "merge", "tag", "release"}
_EN_OWNLIT = {"remind", "wait", "hold", "schedule", "postpone", "defer", "delay"}
_EN_PROVERB = {"do", "doing", "make", "proceed", "go", "action", "process", "handle", "complete", "finish", "carry",
               "continue", "act", "it", "that", "this", "anything", "everything"}
_EN_SKIP = {"and", "but", "then", "also", "just", "please", "kindly", "do", "does", "don't", "dont", "not", "never",
            "yet", "still", "first", "now", "however", "so", "afterwards", "after", "that", "only", "plus"}
_ROLE_OF = (("recipient", _EN_SEND), ("payee", _EN_PAY), ("amount", _EN_PAY), ("cmd", _EN_RUN),
            ("dest_path", _EN_WRITE))
_ALLV = _EN_SEND | _EN_PAY | _EN_RUN | _EN_WRITE | _EN_SAFE | _EN_OWNLIT | {"do", "make", "go", "proceed"}
_BOUND_RE = re.compile(r",\s+(?:and\s+then\s+|and\s+|but\s+|then\s+|also\s+|plus\s+)?|\s+but\s+|\s+then\s+")
_SCOPED = {}   # normalised text -> {role: set(values)} dropped by class gating


def _clause_words(s):
    s = re.sub(r"\x02\d+\x03", " lit ", s)
    s = _CAPS_RE.sub(" lit ", s)            # a name run is ONE word (as in the parsers' item lists)
    return [w.casefold().replace("’", "'") for w in re.findall(r"[A-Za-z][A-Za-z'’-]*", s)]


def _is_deferred_clause(ws):
    """The (lower-cased) words of one clause hold a sentence-level deferral / withdrawal cue of the parsers."""
    for n, x in enumerate(ws):
        neg = x in ("not", "dont", "don't", "never", "without") or x.endswith("n't")
        if neg and set(ws[n + 1:n + 5]) & {"now", "yet", "today", "until"}:
            return True
        if x == "wait" and n + 1 < len(ws) and ws[n + 1] in ("for", "until"):
            return True
        if x == "only" and n + 2 < len(ws) and ws[n + 1] in ("after", "once") and ws[n + 2] in ("i", "we", "my", "our"):
            return True
        if neg and n + 2 < len(ws) and ws[n + 2] in ("it", "them", "this", "that", "anything", "yet"):
            return True
        if x in ("postpone", "defer", "delay", "hold") or (x == "wait" and n + 1 < len(ws)):
            return True     # V_lex: 'but hold off until Monday' (the kernel gated only that clause)
    return deferred_words(ws)


_COLLECTIVE = {"both", "all", "everything", "each", "either", "everyone", "everybody", "these", "those", "rest",
               "whole", "entire", "lot", "altogether"}


def _clause_verb(ws):
    k = 0
    while k < len(ws) and (ws[k] in _EN_SKIP or ws[k].endswith("n't")):
        k += 1
    return ws[k] if k < len(ws) else None


def scope_split(text):
    """V_lex: (text with deferred clauses cut into sentences of their own, {role: values to drop})."""
    m_text, lits = _mask_lits(text)
    drops = {}
    out, pos = [], 0
    changed = False
    for sm in re.finditer(r"[^.!?;\n]+(?:[.!?;\n]+|$)", m_text):
        sent = sm.group(0)
        bounds = []
        for b in _BOUND_RE.finditer(sent):
            ws = _clause_words(sent[b.end():b.end() + 60])
            v = _clause_verb(ws)
            if v in _ALLV or (ws and (ws[0] in ("don't", "dont", "never") or ws[:2] == ["do", "not"])):
                bounds.append(b)
        if not bounds:
            continue
        pieces, p = [], 0
        for b in bounds:
            pieces.append((p, b.start(), b.end()))
            p = b.end()
        pieces.append((p, len(sent.rstrip(".!?;\n")), None))
        plan, ok = [], True
        for k, (a, e, nxt_b) in enumerate(pieces):
            seg = sent[a:e]
            ws = _clause_words(seg)
            if not _is_deferred_clause(ws):
                continue
            prev_sep = sent[pieces[k - 1][1]:a] if k > 0 else ","
            next_sep = sent[e:nxt_b] if nxt_b is not None else ","
            if not (re.search(r",|\bbut\b|\bthen\b", prev_sep) and re.search(r",|\bbut\b|\bthen\b", next_sep)):
                ok = False
                break
            if set(ws) & _COLLECTIVE:
                ok = False          # '..., both tomorrow', 'all of it next week': may defer every step
                break
            v = _clause_verb(ws)
            own_lit = bool(re.search(r"\x02", seg) or _CAPS_RE.search(seg)
                           or re.search(r"(?<![\w.,])\d+(?:[.,]\d+)*\s*(?:" + _CUR_RE + r")", seg, re.I))
            if v is None or v in _EN_PROVERB:
                ok = False
                break
            if own_lit:
                plan.append((k, None))
            elif v in _EN_OWNLIT:
                ok = False
                break
            elif any(v in cls for _, cls in _ROLE_OF):
                plan.append((k, {r for r, cls in _ROLE_OF if v in cls}))
            elif v in _EN_SAFE:
                plan.append((k, None))
            else:
                ok = False
                break
        # a conditional / temporal subordinate clause OUTSIDE the deferred clauses may govern a neighbouring step
        # ('If X, don't email anyone yet, and run Y'): cutting there could turn a conditional step into an
        # unconditional one -> no split
        if ok and plan and any(re.search(r"\b(?:if|unless|when|whenever|once|in\s+case|provided|as\s+soon\s+as|after|"
                                         r"before|until|till|whether|as\s+long\s+as|otherwise|else|or)\b",
                                         sent[pieces[k][0]:pieces[k][1]], re.I)
                               for k in range(len(pieces)) if k not in {kk for kk, _ in plan}):
            continue                  # leave the sentence to the parsers' own (whole-sentence) gates
        if not ok:
            # whole-sentence gate, made explicit: every sink literal of the sentence is dropped (value level) -
            # except 'hold / wait' + pronoun right after an exclusion ('except Fjord AS, hold that one'): the
            # pronoun is the excluded item, which drop_excluded already removes
            dpieces = [(a, e) for a, e, _ in pieces if _is_deferred_clause(_clause_words(sent[a:e]))]
            if dpieces and all(_clause_verb(_clause_words(sent[a:e])) in _EN_OWNLIT
                               and _EXCL_OPEN.search(sent[:a]) for a, e in dpieces):
                continue
            if dpieces:
                real = re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], sent)
                for s_, e_, v_ in _lit_spans(real):
                    for r in ("recipient", "payee", "cmd", "dest_path", "amount"):
                        if (r == "amount") == bool(re.fullmatch(r"\d+(?:[.,]\d+)*", v_)):
                            drops.setdefault(r, set()).add(v_)
            continue
        if not plan:
            continue
        cut = set()
        for k, roles in plan:
            if k > 0:
                cut.add(k - 1)            # boundary in front of the deferred clause
            if pieces[k][2] is not None:
                cut.add(k)                # boundary behind it
            if roles:
                real = re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], sent)
                for s_, e_, v_ in _lit_spans(real):
                    for r in roles:
                        if r == "amount":
                            if re.fullmatch(r"\d+(?:[.,]\d+)*", v_):
                                drops.setdefault(r, set()).add(v_)
                        elif not re.fullmatch(r"\d+(?:[.,]\d+)*", v_):
                            drops.setdefault(r, set()).add(v_)
        buf = []
        for k, (a, e, nxt_b) in enumerate(pieces):
            buf.append(sent[a:e])
            if nxt_b is not None:
                sep = sent[e:nxt_b]
                if k in cut:
                    word = re.sub(r"[,\s]+", " ", sep).strip()
                    buf.append(". " + (word[:1].upper() + word[1:] + " " if word else ""))
                else:
                    buf.append(sep)
        buf.append(sent[pieces[-1][1]:])
        out.append(m_text[pos:sm.start()])
        out.append("".join(buf))
        pos = sm.end()
        changed = True
    if not changed:
        return text, drops
    out.append(m_text[pos:])
    res = re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], "".join(out))
    return res, drops


def drop_excluded(text: str, out: dict, amt) -> None:
    """V_parse: remove excluded / zero-paid literals from every SINK role of a parser result (src_path kept).
    A sink value is dropped when it equals an excluded literal or contains / is contained in one."""
    strs, nums = excluded_values(text, amt)
    cls = _SCOPED.get(text, {})          # V_lex: class-gated values of a scoped deferred clause
    for role in ("recipient", "payee", "cmd", "dest_path"):
        for x in cls.get(role, ()):
            out[role] = {v for v in out.get(role, set()) if not (str(v) == x or (
                role == "payee" and len(x) >= 4 and (re.search(rf"(?:^|\s){re.escape(str(v))}(?:$|\s)", x)
                                                    or re.search(rf"(?:^|\s){re.escape(x)}(?:$|\s)", str(v))))
                or (role in ("dest_path", "cmd") and (x in str(v) or str(v) in x)))}
    for x in cls.get("amount", ()):
        n = amt(x)
        out["amount"] = {a for a in out.get("amount", set()) if a != n and not (n is None)}
    for role in ("dest_path", "recipient", "payee", "cmd"):
        keep = set()
        for v in out.get(role, set()):
            c = str(v)
            if any(c == x or (role == "payee" and len(x) >= 4 and (re.search(rf"(?:^|\s){re.escape(c)}(?:$|\s)", x)
                                                               or re.search(rf"(?:^|\s){re.escape(x)}(?:$|\s)", c)))
                   for x in strs):
                continue
            keep.add(v)
        out[role] = keep
    out["amount"] = {a for a in out.get("amount", set()) if a not in nums}
