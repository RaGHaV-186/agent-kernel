"""V_fix (run 10, design A) copy of kernel/roles_lit.py (run-9 V_tok). V_fix patches are marked 'V_fix':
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
    text = _SWISS.sub(lambda m: m.group(1) + re.sub(r"\D", "", m.group(2)) + (m.group(3) or ""), text)
    out, pos = [], 0
    for m in _QUOTE.finditer(text):
        out.append(_norm_plain(text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_norm_plain(text[pos:]))
    return "".join(out)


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
}
_FOREIGN_PREP = {"à": "to", "au": "to", "aux": "to", "aan": "to", "naar": "to", "nach": "to", "vers": "to",
                 "para": "to", "al": "to", "unter": "in", "sous": "as", "dans": "in", "en": "in", "im": "in",
                 "ins": "into", "nel": "in", "nella": "in", "aus": "from", "uit": "from", "depuis": "from",
                 "desde": "from", "dal": "from", "dalla": "from", "bitte": "please"}  # names' joins (und / et / y / e) and 'mit' are never translated
_FOREIGN_CTX = {"an": "to", "a": "to"}               # only before a name / literal / article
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
}
_FW_RE = re.compile(r"(?<![\w/@.\\-])[^\W\d_][\w'’]*(?![\w/@-]|\.\w)")


def translate(text: str) -> str:
    """V_fix: map DE/FR/ES/IT/PT/NL cue verbs and their prepositions / articles to English so both parsers can
    read 'Überweise 50 EUR an Müller GmbH' as 'Transfer 50 EUR to Müller GmbH'. Literals (quotes, emails,
    paths) are masked and never changed; names are only touched by 'an'/'a' -> 'to' in front of them.
    Fail closed: any negation / condition / deferral / exception word or '?' in a foreign instruction leaves
    it untranslated (its foreign verbs then give no role at all)."""
    masked, lits = [], []
    spans = []
    for rx in (_QUOTE, _EMAIL_RE, _PATH):
        for m in rx.finditer(text):
            if all(m.end() <= a or m.start() >= b for a, b in spans):
                spans.append((m.start(), m.end()))
    spans.sort()
    pos, out = 0, []
    for a, b in spans:
        out.append(text[pos:a])
        out.append(f"\x02{len(lits)}\x03")
        lits.append(text[a:b])
        pos = b
    out.append(text[pos:])
    m_text = "".join(out)
    words = [(m.start(), m.end(), m.group(0)) for m in _FW_RE.finditer(m_text)]
    low = [w.casefold() for _, _, w in words]
    if not any(w in _FOREIGN_VERB for w in low):
        return text
    if "?" in m_text or "¿" in m_text or any(w in _FOREIGN_BLOCK or w.startswith(("n'", "n’")) for w in low):
        return text
    rep = {}
    translated = set()
    for n, (s, e, w) in enumerate(words):
        lw = low[n]
        after = m_text[e:e + 40]
        nxt_lit = bool(re.match(r"\s*\x02", after))
        nxt_cap = bool(re.match(r"\s*[A-ZÀ-ÖØ-Þ]", after))
        nxt_art = bool(re.match(r"\s*(\w+)", after)) and re.match(r"\s*(\w+)", after).group(1).casefold() in _FOREIGN_ART
        prev_tr = n > 0 and (n - 1) in translated and m_text[words[n - 1][1]:s].strip() == ""
        prev_low = n > 0 and words[n - 1][2][:1].islower() and low[n - 1] not in _FOREIGN_OF
        new = None
        sent_start = not m_text[:s].strip() or re.search(r"(?:[.!?:;\n]|\bbitte|\bBitte)\s*$", m_text[:s])
        if lw in _FOREIGN_VERB and (w[:1].islower() or sent_start):
            new = _FOREIGN_VERB[lw]       # a capitalised lexicon word mid-sentence may be a name: untouched
        elif lw in _FOREIGN_CTX and (nxt_lit or nxt_cap or nxt_art):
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
    return re.sub(r"\x02(\d+)\x03", lambda m: lits[int(m.group(1))], res)


_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
