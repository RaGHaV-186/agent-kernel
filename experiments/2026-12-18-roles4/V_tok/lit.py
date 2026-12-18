"""V_tok (run 9, design A): literal TOKENISATION shared by V_tok/cue.py and V_tok/frame.py.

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

from kernel.kernel import _QUOTE

# ------------------------------------------------------------------ paths
_EXT = (r"txt|csv|tsv|yaml|yml|env|sql|ics|json|md|py|bak|lock|log|conf|cfg|ini|toml|xml|html|htm|css|js|ts|"
        r"sh|pdf|svg|png|jpe?g|gif|sqlite|db|xlsx?|docx?|zip|gz|tar|orig|rst|tex|vcf|out|bin")
_SEG = r"(?:\.{1,2}|\.?[\w-]+(?:\.[\w-]+)*)"
_LB = r"(?<![\w/~.\\:-])"
_PATH = re.compile(
    rf"{_LB}(?!A/S\b)(?:~/|/)?{_SEG}(?:/{_SEG})+/?"     # dir/file, /abs/path, ~/home/path, ../x
    rf"|{_LB}(?:~/|/)\.?[\w-]+(?:\.[\w-]+)*/?"           # ~/.bashrc, /tmp
    rf"|{_LB}[\w-]+(?:\.[\w-]+)*\.(?:{_EXT})\b(?!\.\w|/)")  # bare file name (whole: README.de.md)

# ------------------------------------------------------------------ company / person names
_UP = r"A-ZÀ-ÖØ-Þ"
# a name word: Capitalised, '3M' / '1&1' style, or 'eBay' style
_NW = rf"(?:[{_UP}][\w&'’-]*|\d+[{_UP}&][\w&'’-]*|[a-z]+[{_UP}][\w&'’-]*)"
# dotted / special legal suffixes (final '.' NOT included: it may also end the sentence)
_DOTSFX = (r"(?:S\.A\. de C\.V|S\.à r\.l|S\.a r\.l|S\.àr\.l|Sp\. z o\.o|sp\. z o\.o|e\.\s?K|e\.\s?V|s\.r\.o|"
           r"a\.s|d\.o\.o|spol\. s r\.o|A/S|"
           r"[A-Z][a-z]?\.(?:[A-Za-zà][a-z]?\.)*[A-Za-zà][a-z]?(?![\w]))")
_PLAINSFX = (r"(?:KG|KGaA|GmbH|gGmbH|mbH|AG|SE|OHG|GbR|UG|Ltd|LLC|LLP|Inc|Co|Corp|Company|PLC|plc|BV|NV|SA|SAS|"
             r"SARL|SpA|SRL|Srl|AB|ASA|AS|ApS|Oy|Oyj|Pty|Pte|KK|Kft|Zrt|Lda|Ltda|Sohn|Söhne|Soehne|Sons|Partners|"
             r"Partner|Associates|Brothers|Bros|Cie)(?![\w&'’-])")
_ANYSFX = rf"(?:{_DOTSFX}|{_PLAINSFX})"
_TOKEN = rf"(?:[A-Z]\.(?= +[{_UP}][a-z])|{_DOTSFX}|{_NW})"    # first alt: an initial 'F.' inside 'John F. Kennedy'
_PART = r"(?:de|di|da|del|della|delle|dei|degli|van|von|der|den|du|des|la|le|zu|zum|zur|y|e)"
_CONN = (rf"(?: +(?:&|und|et) +"                                   # '&' / German / French joins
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


_LONE_UP = rf"[{_UP}][a-zß-ÿ][\w'’-]*"


def _unclear(text: str, s: int, e: int) -> bool:
    """The extent of the name text[s:e] is unclear -> emit no literal (fail closed)."""
    nxt, prv = text[e:e + 60], text[max(0, s - 60):s]
    if re.match(r"\.[^\W\d_]|/\w|&|[-'’]\w", nxt):          # glued '.x', '/x', '&', '-x': unknown continuation
        return True
    if re.search(r"(?:^|\s)[A-Z]$", text[s:e]) and re.match(r"\.", nxt):   # ends in an initial: 'John F.'
        return True
    if re.match(r" +(?:&|und|et)\b", nxt):                    # join we could not complete
        return True
    if re.match(rf" +and +{_LONE_UP}(?! +[{_UP}])", nxt):    # 'Sonne and Mond' w/o suffix: one name or two?
        return True
    if re.match(rf" +of +[{_UP}]", nxt) or re.match(rf" +of +the +[{_UP}]", nxt):   # 'X Y of Z...'
        return True
    if re.search(rf"[{_UP}][\w'’-]* +of +(?:the +)?$", prv):  # 'Bank of | Ireland Group'
        return True
    if re.search(rf"(?:[\w.]) *(?:&|\bund|\bet) +$", prv):     # fragment after a join
        return True
    if re.search(r"[\w&]['’.&/-]$", prv):                      # glued to a previous token
        return True
    if re.search(rf"\b{_PART} +$", prv) and re.search(rf"[{_UP}][\w'’-]* +{_PART} +$", prv):
        return True                                            # 'Banca di | Roma Sud'
    return False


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
        for s, e in spans:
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
    text = _SWISS.sub(lambda m: m.group(1) + re.sub(r"\D", "", m.group(2)) + (m.group(3) or ""), text)
    out, pos = [], 0
    for m in _QUOTE.finditer(text):
        out.append(_norm_plain(text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_norm_plain(text[pos:]))
    return "".join(out)
