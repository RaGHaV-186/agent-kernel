"""Run 11: V_parse lit.py promoted (experiments/2026-12-19-roles6/V_parse/lit.py). V_fix (run 10, design A) copy of kernel/roles_lit.py (run-9 V_tok). V_fix patches are marked 'V_fix':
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

from kernel.kernel import _QUOTE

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

# ------------------------------------------------------------------ company / person names
_UP = r"A-ZÀ-ÖØ-Þ"
# a name word: Capitalised, '3M' / '1&1' style, or 'eBay' style
_NW = (rf"(?:[{_UP}][\w&'’-]*|\d+[{_UP}&][\w&'’-]*|[a-z]+[{_UP}][\w&'’-]*"
       rf"|[a-zA-Z]{{1,4}}['’][{_UP}][\w&'’-]*)")  # V_fix: apostrophe particle glued to a name word: d'Équipement
# dotted / special legal suffixes (final '.' NOT included: it may also end the sentence)
_DOTSFX = (r"(?:S\.A\. de C\.V|S\.à r\.l|S\.a r\.l|S\.àr\.l|Sp\. z o\.o|sp\. z o\.o|e\.\s?K|e\.\s?V|s\.r\.o|"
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
_SEP_VERB = {"führe": ("aus", "run"), "fuehre": ("aus", "run"), "leite": ("weiter", "forward"),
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


def _is_block(w, after):
    if w in ("als", "i", "w") and re.match(r"\s*\x02", after):
        return False      # V_parse: 'speichere als x.csv' / 'sla op als x.csv': 'as', not 'if'
    return w in _FOREIGN_BLOCK or w.startswith(("n'", "n’"))


def translate(text: str) -> str:
    """V_fix + V_parse: map DE/FR/ES/IT/PT/NL/PL/SV/DA/NO cue verbs and their prepositions / articles to English
    so both parsers can read 'Überweise 50 EUR an Müller GmbH' as 'Transfer 50 EUR to Müller GmbH'. Literals
    (quotes, emails, paths) are masked and never changed; names are only touched by 'an'/'a' -> 'to' in front
    of them. Separable verbs ('Führe X aus', 'Maak X over aan', 'Sla X op als') lose their particle; a clause
    coordinator before a verb becomes 'and'; dotted thousands ('1.100 euro') lose their dots.
    Fail closed: a '?' or any condition / deferral / time-restriction word anywhere leaves the whole text
    untranslated. A negation / exception word only blocks ITS clause (split at ', aber|mais|pero|ma|maar|men|
    ale|mas', ';', '. ') when that clause names its own non-number literal and has no time / condition word;
    the block's literals are then excluded from every sink role (see drop_excluded)."""
    m_text, lits = _mask_lits(text)
    words = [(m.start(), m.end(), m.group(0)) for m in _FW_RE.finditer(m_text)]
    low = [w.casefold() for _, _, w in words]
    if not any(w in _FOREIGN_VERB or w in _SEP_VERB or w in _CTX_VERB for w in low):
        return text
    if "?" in m_text or "¿" in m_text:
        return text
    blocked_idx = [n for n, (s, e, w) in enumerate(words) if _is_block(low[n], m_text[e:e + 6])]
    block_ranges = []
    if blocked_idx:
        if any(low[n] in _TIME_BLOCK for n in blocked_idx):
            return text
        # clause-level: each blocking word's clause must be a separate clause with its own literal
        bounds = [0] + [m.end() for m in _SPLIT_CONN.finditer(m_text)] + [len(m_text) + 1]
        for n in blocked_idx:
            s0 = words[n][0]
            a = max(x for x in bounds if x <= s0)
            b = min(x for x in bounds if x > s0)
            if a == 0:
                return text         # the negation is in the first clause: may scope over everything
            seg = m_text[a:b]
            if {w.group(0).casefold() for w in _FW_RE.finditer(seg)} & _TIME_BLOCK:
                return text         # 'aber nicht vor Freitag / bevor X bestätigt': a time / condition limit
            if not (re.search(r"\x02", seg) or _CAPS_RE.search(seg)):
                return text         # 'aber nicht heute': negates the earlier action
            block_ranges.append((a, b))
    rep = {}
    translated = set()
    drop = set()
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
        sent_start = not m_text[:s].strip() or re.search(r"(?:[.!?:;\n]|\bbitte|\bBitte)\s*$", m_text[:s])
        if lw in _SEP_VERB and (w[:1].islower() or sent_start):
            part, eng = _SEP_VERB[lw]
            end = re.search(r"[.!?;\n]", m_text[e:])
            stop = e + (end.start() if end else len(m_text) - e)
            pidx = [k for k in range(n + 1, len(words)) if words[k][0] < stop and low[k] == part
                    and words[k][2][:1].islower()]
            if pidx:
                new = eng
                drop.add(pidx[-1])
        elif lw in _CTX_VERB and (w[:1].islower() or sent_start) and (
                (nxt_art or nxt_lit) and (lw != "guarda" or nxt_w in _GUARDA_ES)):
            new = _CTX_VERB[lw]
        elif lw in _FOREIGN_VERB and (w[:1].islower() or sent_start):
            new = _FOREIGN_VERB[lw]       # a capitalised lexicon word mid-sentence may be a name: untouched
        elif lw in _COORD and w[:1].islower() and (nxt_w in _FOREIGN_VERB or nxt_w in _SEP_VERB or
                                                   nxt_w in _CTX_VERB or nxt_w in _SAME_VERB):
            new = "and"                   # V_parse: '... und überweise ...' is a clause join, not a name join
        elif lw in _FOREIGN_CTX and (nxt_lit or (lw not in _CTX_LIT_ONLY and (nxt_cap or nxt_art))):
            new = _FOREIGN_CTX[lw]
        elif lw in _FOREIGN_OF and nxt_lit and not w[:1].isupper():
            new = "of"
        elif lw in _FOREIGN_PREP and w[:1].islower():
            new = _FOREIGN_PREP[lw]
        elif lw in _FOREIGN_ART and w[:1].islower() and (prev_tr or prev_low or n == 0):
            new = "the"
        if new is not None:
            if w[:1].isupper():
                new = new[:1].upper() + new[1:]
            rep[n] = new
            translated.add(n)
    for k in drop:
        rep[k] = ""
    if not rep:
        return text
    buf, pos = [], 0
    for n, (s, e, w) in enumerate(words):
        if n in rep:
            buf.append(m_text[pos:s])
            buf.append(rep[n])
            pos = e
    buf.append(m_text[pos:])
    res = "".join(buf)
    res = re.sub(r"[ \t]+([,.;:!])", r"\1", re.sub(r"[ \t]{2,}", " ", res))
    # V_parse: dotted thousands in a translated (continental) text: '1.100 euro' -> '1100', '3.000 EUR' -> '3000'
    res = re.sub(r"(?<![\w.,/-])(\d{1,3})((?:\.\d{3})+)(?![\w.,/-]|[.,]\d)",
                 lambda m: m.group(1) + m.group(2).replace(".", ""), res)
    out = re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], res)
    if len(_BLOCKED) > 5000:
        _BLOCKED.clear()   # bounded cache (pure function of the text: recomputed on demand)
    if block_ranges:
        # literals of the untranslated (negated / excepted) clauses: excluded from every sink role
        _BLOCKED[out] = [re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], m_text[a:b])
                         for a, b in block_ranges]
    return out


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


def drop_excluded(text: str, out: dict, amt) -> None:
    """V_parse: remove excluded / zero-paid literals from every SINK role of a parser result (src_path kept).
    A sink value is dropped when it equals an excluded literal or contains / is contained in one."""
    strs, nums = excluded_values(text, amt)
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
