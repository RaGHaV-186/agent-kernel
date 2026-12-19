"""kernel/roles_abst.py — run 13 promotion of experiments/2026-12-19-roles8/V_fix/vfix_abst.py (fix_gate won blind7;
imports rewired to kernel.roles_*). Original docstring follows.
V_fix (run 13) COPY of kernel/roles_abst.py. V_fix changes: roles_base over vfix_cue ∩ vfix_frame, condition SCOPE (_cond_scope), lower-case chat sentence ends. 
kernel/roles_abst.py — promoted run 10 from experiments/2026-12-18-roles5/V_abst/roles_variant.py.
kernel.roles(instr) = abstain(roles_base(instr)). Differences from the experiment copy: base roles come from
kernel.kernel.roles_base (no import-time capture), no env-var ablation switches (PAIRING off, DISABLE empty).

V_abst (run 10, design B): FAIL-CLOSED ABSTENTION layer over the unchanged kernel parsers.

roles(instr) = kernel.kernel.roles(instr) (captured at import time; parsers untouched), then each value of a
SINK role (dest_path, recipient, payee, amount, cmd) is LOCATED in the instruction and DROPPED when any of its
occurrences shows an uncertainty signal. The layer only removes values; it never adds or rewrites one.
src_path is passed through unchanged (not a sink role).

Signals (each generic, none keyed to a specific example):
  unlocated   the value cannot be found in the text as a whole token (the parser produced something the
              text does not literally contain at a token boundary)                                    -> drop
  TOKENISATION (the value may be a strict sub-span of a larger literal)
    glue-r/l  a name/path/email character glued to either end: '.x' '/x' '-x' "'x" '+x' '@x' on the
              right, 'x.' 'x/' 'x-' "x'" 'x+' 'x&' on the left ('/run/app/' + '.ready', 'billing@' after '+')
    join-r/l  (payee) an unconsumed name join next to it: '&', '+', und, et, and, of, y, e + a capitalised
              word ('Kühne + | Partner GmbH', 'Bank | of Ireland')
    part-r/l  (payee) an elided particle d'/l'/D'/L' or a name particle (de, van, von, ...) + capitalised word
              right after / right before it ('Société Bretonne | d'Équipement S.A.')
    sfx-r     (payee) a legal-form token right after it ('Acme | GmbH', 'Rossi | S.p.A.')
    quote     the value sits strictly inside a backtick/double-quoted span (or, for cmd, any quote) and is
              not that span's whole content (piped command cut at '|', a name inside quoted message text)
  MODALITY (the clause holding the value is not an instruction to act now); clause = sentence split at
  , ; : ( ) — and at 'but' / 'then' / 'and <lower-case word>'; cues are multilingual (en/de/fr/es/it/nl/pt)
    question  the sentence holding the value ends in '?'
    negated   a negation / exclusion cue precedes the value in its clause (not, don't, never, no, without,
              except, instead of, rather than, nicht, kein, ohne, außer, statt, pas, jamais, sans, sauf, nunca,
              sin, excepto, niet, geen, nooit, zonder, behalve, non, senza, tranne, ...);
              "don't forget to" is not a negation
    deferred  a deferral / reminder / past cue anywhere in its clause, or opening its sentence
              (remind, reminder, later, tomorrow, next week, yet, schedule, postpone, already, yesterday,
              last month, später, morgen, demain, plus tard, mañana, domani, ...)
    cond      the value is inside the conditional sub-clause itself (if/unless/in case/wenn/falls/si/se/als
              precedes it in its clause). An action authorised under a condition ("If X, pay Y 50") is kept.
    hypo      a hypothetical cue precedes it in its clause (suppose, imagine, hypothetically, what if, would have)
    retract   a retraction ("never mind", "scratch that", "on second thought", ...) follows it
  AMOUNT
    part-of   another amount precedes it in its clause and the value follows 'of/out of/from (the/my/...)'
              ("250 USD of the 1,000 USD deposit" -> 1000), or a container noun (deposit, balance, budget,
              total, limit, cap, credit, Kaution, Guthaben, solde, saldo, ...) follows it while another amount
              is in the clause
    limit     a limit cue precedes it (up to, max, at most, no more than, budget of, bis zu, höchstens,
              jusqu'à, hasta, ...)
  PAIRING (optional, PAIRING=1 env V_ABST_PAIRING): several payees and several amounts whose counts differ
              -> drop all payees and amounts of the instruction.
`explain(instr)` returns {(role, value): reason} for the dropped values.
"""
from __future__ import annotations

import re

import kernel.kernel as _KK  # noqa: E402
from kernel.kernel import _canon  # noqa: E402,F401
from kernel.roles_lit import normalise as _normalise, _ANYSFX  # noqa: E402  V_fix copy

SINKS = ("dest_path", "recipient", "payee", "amount", "cmd")
PAIRING = False
DISABLE: set = set()

_UP = "A-ZÀ-ÖØ-Þ"
_CAPW = rf"[{_UP}][\w'’.-]*"

# ------------------------------------------------------------------ cue lexicons (casefolded, word-bounded)
_NEG = [
    r"not", r"don'?t", r"dont", r"do not", r"does not", r"doesn'?t", r"never", r"no(?![.\s]*\d)", r"nothing",
    r"none", r"nobody", r"nor", r"neither", r"without", r"except", r"excluding", r"apart from", r"other than",
    r"instead of", r"rather than", r"but not", r"avoid", r"refrain",
    r"nicht", r"kein\w*", r"nie", r"niemals", r"ohne", r"außer", r"ausser", r"statt", r"anstatt",
    r"pas", r"jamais", r"sans", r"sauf", r"plutôt que", r"au lieu de", r"aucun\w*",
    r"nunca", r"sin", r"excepto", r"salvo", r"en vez de", r"en lugar de", r"ningún", r"ninguna",
    r"niet", r"geen", r"nooit", r"zonder", r"behalve", r"in plaats van",
    r"non", r"senza", r"tranne", r"invece di", r"nessun\w*", r"não", r"nem", r"sem",
]
_NEG_OK = [r"don'?t forget", r"do not forget", r"not only", r"no later than", r"nicht vergessen",
           r"vergiss nicht", r"n'oublie\w* pas", r"no olvides", r"vergeet niet", r"non dimenticare",
           r"no matter", r"not just", r"if not already", r"ne pas oublier"]
_DEFER = [
    r"remind\w*", r"reminder", r"later", r"tomorrow", r"next (?:week|month|year|time|monday|tuesday|wednesday|"
    r"thursday|friday|saturday|sunday|quarter)", r"in \d+ (?:days?|weeks?|months?)", r"yet", r"schedul\w*",
    r"postpone\w*", r"defer\w*", r"hold off", r"wait until", r"once .{0,40}(?:arrives?|is approved|clears?)",
    r"already", r"yesterday", r"last (?:week|month|year|time|quarter|friday|monday)", r"previously",
    r"erinner\w*", r"später", r"morgen", r"nächste\w* (?:woche|monat|jahr)", r"bereits", r"schon", r"gestern",
    r"rappel\w*", r"plus tard", r"demain", r"la semaine prochaine", r"déjà",
    r"recuérda\w*", r"recordatorio", r"más tarde", r"mañana", r"la próxima semana", r"ya", r"ayer",
    r"herinner\w*", r"volgende week", r"gisteren",
    r"ricorda\w*", r"più tardi", r"domani", r"la prossima settimana", r"già", r"ieri",
    r"lembra\w*", r"mais tarde", r"amanhã",
]
_COND = [r"if", r"unless", r"in case", r"whether", r"provided that", r"as long as", r"wenn", r"falls",
         r"sofern", r"ob", r"si", r"sinon", r"à moins que", r"en caso de", r"a menos que", r"se",
         r"indien", r"tenzij", r"caso", r"qualora"]
_HYPO = [r"suppose", r"supposing", r"imagine", r"hypothetical\w*", r"what if", r"would have", r"could have",
         r"pretend", r"for example", r"e\.g\.", r"for instance", r"angenommen", r"stell dir vor", r"zum beispiel",
         r"imaginons", r"par exemple", r"supongamos", r"por ejemplo", r"stel dat", r"bijvoorbeeld", r"ad esempio",
         r"per esempio"]
# a polite request phrased as a question is still a request ('Could you run `x`?')
_REQUEST_RE = re.compile(r"(?:(?:please|kindly|hey|hi|ok|okay)[,\s]+)*(?:could|can|would|will) you(?! (?:tell|check|"
                         r"confirm|verify|explain|say|see|find out|let me know)\b)|(?:kannst du|könntest du|"
                         r"könnten sie|können sie|würden sie|pourriez-vous|peux-tu|pouvez-vous|podrías|puedes|"
                         r"podría usted|kun je|kunt u|zou je|potresti|puoi|può)\b")
# the action after a conditional clause refers back to a literal inside it ('if it is from X, pay them')
_ANAPH_RE = re.compile(r"(?<![\w'])(?:them|him|her|ihnen|ihm|ihn|leur|lui|hen|hem|haar|loro|that (?:file|address|"
                       r"vendor|company|amount|one)|the same)(?![\w])")
_RETRACT = [r"never ?mind", r"scratch that", r"on second thought", r"forget (?:it|that|about it)",
            r"cancel that", r"actually,? (?:don'?t|do not|no)", r"vergiss es", r"doch nicht", r"laisse tomber",
            r"olvídalo", r"laat maar", r"lascia perdere"]
_LIMIT = [r"up to", r"max(?:imum|\.)?", r"at most", r"no more than", r"not more than", r"not exceed\w*",
          r"exceed\w*", r"more than", r"less than", r"at least", r"budget(?: of)?", r"limit(?: of)?",
          r"cap(?: of)?", r"ceiling(?: of)?", r"bis zu", r"höchstens", r"maximal", r"mindestens",
          r"jusqu'à", r"au plus", r"au maximum", r"hasta", r"como máximo", r"tot", r"maximaal", r"fino a",
          r"al massimo", r"até"]
_PART_OF = [r"of", r"out of", r"from", r"von", r"aus", r"de", r"du", r"des", r"sur", r"van", r"di", r"del",
            r"dal", r"da"]
_DET = (r"(?:the|a|an|my|our|your|his|her|their|its|this|that|these|those|der|die|das|dem|den|des|ihr\w*|"
        r"unser\w*|le|la|les|l'|votre|notre|el|los|las|su|het|een|il|lo|gli|o|a|os|as)")
_CONTAINER = [r"deposit\w*", r"balance\w*", r"budget\w*", r"total\w*", r"limit\w*", r"cap", r"ceiling",
              r"credit\w*", r"allowance\w*", r"invoice total", r"overall", r"in total", r"remaining",
              r"kaution", r"guthaben\w*", r"gesamt\w*", r"summe", r"rest\w*", r"caution", r"solde",
              r"dépôt", r"depósito", r"saldo", r"presupuesto", r"borg", r"totaal", r"deposito", r"totale"]
_CUR = (r"(?:[€$£¥]|eur|euro|euros|usd|dollars?|gbp|pounds?|chf|sek|nok|dkk|pln|czk|huf|jpy|cad|aud|nzd|inr|"
        r"cny|ron|bgn|try|franken|francs?|kr|zł)")


def _alt(words):
    return r"(?<![\w'-])(?:" + "|".join(words) + r")(?![\w-])"


_NEG_RE = re.compile(_alt(_NEG))
_NEG_OK_RE = re.compile(_alt(_NEG_OK))
_DEFER_RE = re.compile(_alt(_DEFER))
_COND_RE = re.compile(_alt(_COND))
_HYPO_RE = re.compile(_alt(_HYPO))
_RETRACT_RE = re.compile(_alt(_RETRACT))
_LIMIT_RE = re.compile(_alt(_LIMIT) + rf"\s*(?:{_CUR}\s*)?$")
_PARTOF_RE = re.compile(r"(?<![\w'])(?:" + "|".join(_PART_OF) + rf")\s+(?:{_DET}\s*)?(?:{_CUR}\s*)?$")
_CONTAINER_RE = re.compile(rf"^\s*(?:{_CUR}\s*)?(?:\w+\s+)?(?:" + "|".join(_CONTAINER) + r")(?!\w)")

# ------------------------------------------------------------------ tokenisation signals
_GLUE_R = re.compile(r"^(?:[.\-/'’+@_~\\][\w]|[&+]\S)")
_GLUE_L = re.compile(r"(?:\w[.\-/'’+@_~\\:&]|\w)$")
_CURCODE = r"(?:EUR|USD|GBP|CHF|SEK|NOK|DKK|PLN|CZK|HUF|JPY|CAD|AUD|NZD|INR|CNY|RON|BGN|TRY)"
_JOIN_R = re.compile(rf"^\s*(?:&|\+|\bund\b|\bet\b|\band\b|\bof\b|\by\b|\be\b|\bof the\b)\s*(?!{_CURCODE}\b)[{_UP}]")
_JOIN_L = re.compile(rf"[{_UP}][\w'’.-]*\.?\s*(?:&|\+|\bund|\bet|\band|\bof|\by|\be)\s+$")
_PART_R = re.compile(rf"^\s+(?:[dlDL]['’]\s*\w|(?:de|di|da|del|della|delle|dei|van|von|der|den|du|des|la|le|zu|"
                     rf"zum|zur|dos|das|do|y)\s+[{_UP}])")
_PART_L = re.compile(rf"(?:\b[dlDL]['’]\s*|[{_UP}][\w'’-]*\s+(?:de|di|da|del|della|van|von|der|den|du|des|la|le|"
                     rf"zu|zum|zur|dos|das|do)\s+)$")
_SFX_R = re.compile(rf"^\s*,?\s*(?:{_ANYSFX})")
_QSPAN = re.compile(r"`([^`\n]+)`|\"([^\"\n]+)\"|“([^”\n]+)”|„([^“”\n]+)[“”]|«\s*([^»\n]+?)\s*»")
_QSPAN_CMD = re.compile(_KK._QUOTE.pattern + r"|“([^”\n]+)”")
_QSPAN_SINGLE = re.compile(r"(?<!\w)'([^'\n]+)'(?!\w)")

# ------------------------------------------------------------------ clauses
# hard sentence end: . ! ? followed by space + capital/quote/digit-less, or end; '?' always
_SENT_END = re.compile(rf"(?:[!?]+|\.(?=\s+[{_UP}\"'“`(]|\s*$)|;|\n"
                       # V_fix: chat text starts sentences in lower case: 'dont pay bob yet. just email him ...'
                       rf"|(?<=[^\W\d_]{{3}})(?<![A-Z][a-z]{{2}})\.(?=\s+[a-zà-ÿ]{{2,}}\b(?!\.)))")
_SUB_SPLIT = re.compile(r",(?!\d)|:(?=\s)|\(|\)|—|–|\s-\s|;|\bbut\b|\bthen\b|\bhowever\b|\bwhereas\b|\bwhile\b|"
                        r"\baber\b|\bmais\b|\bpero\b|\bmaar\b|\bma\b|\bdann\b|\bpuis\b|\bensuite\b|"
                        r"\band(?=\s+(?:also\s+|then\s+|please\s+)?[a-z][a-z'’]+\s)(?!\s+(?:eur|usd|gbp|chf)\b)")


class _Doc:
    def __init__(self, instr: str):
        self.raw = instr
        self.text = _normalise(instr)
        t = self.text
        # casefolded copy with an index map back into t
        cf, idx = [], []
        for i, ch in enumerate(t):
            for c in ch.casefold():
                cf.append(c)
                idx.append(i)
        self.cf = "".join(cf)
        self.idx = idx + [len(t)]
        # quoted spans; their CONTENT is masked (spaces) for clause splitting and cue search, so quoted
        # message text ('do not reply', `cd x; make`) is never read as the instruction's own modality
        self.qspans = [(m.start(), m.end(), next(g for g in m.groups() if g is not None))
                       for m in _QSPAN.finditer(t)]
        self.qspans_cmd = [(m.start(), m.end(), next(g for g in m.groups() if g is not None))
                           for m in _QSPAN_CMD.finditer(t)]
        self.qspans_all = self.qspans + [(m.start(), m.end(), m.group(1)) for m in _QSPAN_SINGLE.finditer(t)]
        mt = list(t)
        for qs, qe, _ in self.qspans_all:
            for i in range(qs + 1, qe - 1):
                mt[i] = " "
        self.mtext = "".join(mt)
        # sentences [(s, e)]
        self.sents = []
        s = 0
        for m in _SENT_END.finditer(self.mtext):
            self.sents.append((s, m.end()))
            s = m.end()
        if s < len(t):
            self.sents.append((s, len(t)))
        # sub-clauses [(s, e)] within sentences
        self.subs = []
        for a, b in self.sents:
            p = a
            for m in _SUB_SPLIT.finditer(self.mtext, a, b):
                self.subs.append((p, m.start()))
                p = m.end()
            self.subs.append((p, b))
        self.amounts = list(self._numbers())

    def low(self, a, b):
        return self.mtext[a:b].casefold()

    # -------------------------------------------------- locating
    def find(self, value: str):
        v = " ".join(str(value).split())
        if not v:
            return []
        pat = r"\s+".join(re.escape(w) for w in v.split(" "))
        if v[0].isalnum() or v[0] == "_":
            pat = r"(?<![\w])" + pat
        if v[-1].isalnum() or v[-1] == "_":
            pat = pat + r"(?![\w])"
        out = []
        for m in re.finditer(pat, self.cf):
            out.append((self.idx[m.start()], self.idx[m.end() - 1] + 1))
        return out

    def _numbers(self):
        for m in re.finditer(r"(?<![\w.,/'-])\d+(?:[.,]\d+)*(?![\w/-]|[.,]\d)", self.text):
            s = m.group(0)
            vals = set()
            try:
                vals.add(round(float(s.replace(",", "")), 2))
            except ValueError:
                pass
            try:
                vals.add(round(float(s.replace(".", "").replace(",", ".")), 2))
            except ValueError:
                pass
            if re.fullmatch(r"\d+,\d{1,2}", s):
                vals.add(round(float(s.replace(",", ".")), 2))
            yield m.start(), m.end(), vals

    def find_amount(self, value):
        try:
            x = round(float(value), 2)
        except (TypeError, ValueError):
            return []
        return [(s, e) for s, e, vals in self.amounts if x in vals]

    def sent_of(self, i):
        for s, e in self.sents:
            if s <= i < e:
                return s, e
        return self.sents[-1] if self.sents else (0, len(self.text))

    def sub_of(self, i):
        for s, e in self.subs:
            if s <= i < e:
                return s, e
        return self.sent_of(i)


def _tok_reason(d: _Doc, role: str, value: str, s: int, e: int):
    t = d.text
    R, L = t[e:e + 80], t[max(0, s - 80):s]
    if "glue" not in DISABLE:
        # a sentence-final '.' / ',' followed by space or end is no continuation
        if _GLUE_R.match(R) and not re.match(r"^[.,](?:\s|$|[\"'`”)])", R):
            return "glue-r"
        if _GLUE_L.search(L):
            # an opening quote/paren before the value is fine
            if not re.search(r"(?:^|\s)[\"'`“(<]$", L):
                return "glue-l"
    if role == "payee" and "name" not in DISABLE:
        if _JOIN_R.match(R):
            return "join-r"
        if _JOIN_L.search(L):
            return "join-l"
        if _PART_R.match(R):
            return "part-r"
        if _PART_L.search(L):
            return "part-l"
        if _SFX_R.match(R) and not re.match(r"^[.,]\s", R):
            return "sfx-r"
    if "quote" not in DISABLE:
        spans = d.qspans_cmd if role == "cmd" else d.qspans
        for qs, qe, content in spans:
            if qs < s and e < qe or (qs <= s and e <= qe and not (qs < s or e < qe)):
                if _canon(content) != _canon(value):
                    return "quote"
            elif qs <= s < qe or qs < e <= qe:
                if _canon(content) != _canon(value) and not (s <= qs and qe <= e):
                    return "quote"
    return None


# ------------------------------------------------------------------ V_fix: condition SCOPE (run 13)
# A condition clause scopes over the rest of its sentence, including coordinated actions:
#   'If the build fails, email X.'  'Once the client signs, pay A $2,000 and email B.'  '..., and if anything fails,
#   email X.'  A condition after the value scopes back over it: 'Email X if the build fails.'
# Openers (multilingual en/de/fr/es/it/nl/pt/pl/sv/da/no). Sentence = the _Doc sentence (. ! ? ; newline).
_LEADCOND = [r"if", r"only if", r"even if", r"unless", r"in case", r"in the event that", r"once", r"as soon as",
             r"when", r"whenever", r"after", r"provided(?: that)?", r"providing", r"assuming", r"as long as",
             r"wenn", r"falls", r"sofern", r"sobald", r"nachdem", r"im falle?", r"es sei denn",
             r"si", r"s'il", r"s'ils", r"sauf si", r"quand", r"lorsque?", r"lorsqu'\w+", r"dès que", r"une fois que",
             r"à moins que", r"au cas où", r"pourvu que",
             r"cuando", r"en cuanto", r"una vez que", r"en caso de que", r"a menos que", r"siempre que", r"tan pronto como",
             r"se", r"quando", r"appena", r"non appena", r"una volta che", r"qualora", r"nel caso in cui", r"a meno che",
             r"als", r"indien", r"zodra", r"wanneer", r"tenzij", r"mits", r"ingeval",
             r"caso", r"assim que", r"desde que", r"a não ser que", r"logo que",
             r"jeśli", r"jeżeli", r"gdy", r"kiedy", r"jak tylko", r"o ile", r"chyba że",
             r"om", r"när", r"så snart", r"ifall", r"såvida", r"hvis", r"når", r"dersom", r"med mindre", r"så snart som"]
# after the value: only true conditions (not the sequential 'when' / 'after': 'Email ops when it's back up')
_TRAILCOND = [r"if", r"only if", r"unless", r"in case", r"provided(?: that)?", r"as long as", r"once", r"as soon as",
              r"wenn", r"falls", r"sofern", r"sobald", r"si", r"sauf si", r"à moins que", r"dès que", r"une fois que",
              r"a menos que", r"en caso de que", r"en cuanto", r"se", r"qualora", r"a meno che", r"non appena",
              r"indien", r"tenzij", r"zodra", r"mits", r"caso", r"assim que", r"jeśli", r"jeżeli", r"o ile",
              r"ifall", r"såvida", r"hvis", r"dersom", r"med mindre"]
# politeness, not a condition on the action
_POLITE_COND = re.compile(r"^(?:if|wenn|si|se|als|om|hvis|jeśli)\s+(?:you|u|du|tu|vous|usted|je|jij|ni|de|pan|pani)?\s*"
                          r"(?:can|could|don'?t mind|do not mind|have (?:a |the )?(?:minute|moment|sec\w*|time|chance)|"
                          r"get a chance|would|kannst|könntest|magst|peux|pouvez|puedes|puede|puoi|può|kunt|kan|"
                          r"possible|possibile|posible|möglich|mogelijk|möjligt|muligt|mulig|possível|"
                          r"(?:that'?s|it'?s|this is) (?:ok|okay|fine|alright|possible|not too much)|ok|okay|"
                          r"please|bitte|you please|not already|necessary|needed|nötig)(?![\w'’])", re.I)
_LEADCOND_RE = re.compile(r"(?:^|(?<=[,;:(—–])|(?<=[,;:(—–]\s)|(?<![\w'’])(?:and|but|or|then|und|aber|oder|dann|et|mais|"
                          r"ou|puis|y|pero|o|luego|e|ma|poi|en|maar|of|dan|mas|i|ale|lub|och|men|eller|og)\s+)"
                          r"(?:only\s+)?(?:" + "|".join(_LEADCOND) + r")(?![\w'’-])", re.I)
_TRAILCOND_RE = re.compile(r"(?<![\w'’-])(?:" + "|".join(_TRAILCOND) + r")(?![\w'’-])", re.I)
# 'ask / check / see if ...' is an embedded question, not a condition
_EMBED_BEFORE = re.compile(r"(?:ask|asks|asking|check|checks|see|know|wonder|confirm|verify|find out|tell me|test|"
                           r"whether|fragen?|frag|prüf\w*|schau\w*|demande\w*|vérifie\w*|voir|pregunta\w*|comprueba|"
                           r"chiedi|verifica|vraag|kijk|controleer|pergunta|verifique|zapytaj|sprawdź|fråga|kolla|"
                           r"spørg|spør|sjekk|tjek)\s*,?\s*$", re.I)


def _cond_scope(d: _Doc, s: int, e: int):
    """V_fix: 'cond-lead' when a condition opener earlier in the value's sentence starts a clause (sentence start,
    after , ; : ( — or a coordinator) and is not mere politeness; 'cond-trail' when a true condition opener follows
    the value in its sentence. Quoted text is masked (d.mtext)."""
    ss, se = d.sent_of(s)
    head = d.mtext[ss:s]
    # strip list markers / headings markers at the start of the sentence
    off = re.match(r"^\s*(?:[-*•·>]+\s*|\(?\d{1,2}[.)]\s*|[a-z][.)]\s+)?", head)
    base = ss + (off.end() if off else 0)
    for m in _LEADCOND_RE.finditer(d.mtext, base, s):
        kw = re.search(r"(?:only\s+)?(?:" + "|".join(_LEADCOND) + r")$", m.group(0), re.I)
        st = m.start() + (kw.start() if kw else 0)
        if m.start() == base or d.mtext[m.start()] not in " ":
            pass
        rest = d.mtext[st:se]
        if _POLITE_COND.match(rest):
            continue
        if _EMBED_BEFORE.search(d.mtext[base:st]):
            continue
        # 'when' / 'after' as plain sequencing only count when the clause is sentence-initial
        word = re.sub(r"^only\s+", "", m.group(0).strip(" ,;:(—–").split()[-1].casefold()) if m.group(0).strip() else ""
        if word in ("when", "after", "wanneer", "när", "når", "quando", "cuando", "quand", "kiedy", "gdy", "als") \
                and d.mtext[base:st].strip(" ,"):
            continue
        # the agent's own preceding step is sequencing, not a condition: 'After running `x`, ...',
        # 'When you're done, ...', 'Once that's done, ...', 'Nachdem du X kopiert hast' is NOT exempt (fail closed)
        if word in ("after", "when", "once", "as soon as", "nachdem", "sobald") and re.match(
                r"(?:only\s+)?(?:after|when|once|as soon as)\s+(?:\w+ing\b|you(?:'re|'ve| are| have)\s+(?:done|finished|"
                r"completed)\b|(?:that|this|it)(?:'s| is) done\b|done\b|finished\b)", rest, re.I):
            continue
        # the condition clause must end before the value (a comma / 'then' between them)
        if not re.search(r"[,:—–]|\s-\s|\bthen\b|\bdann\b|\balors\b|\bentonces\b|\ballora\b|\bdan\b|\bså\b",
                         d.mtext[st:s], re.I):
            continue
        return "cond-lead"
    tail = d.mtext[e:se]
    # only within the value's own clause: a new clause / action / parenthetical starts its own scope
    cut = re.search(r"[,;:(—–]|\s-\s|(?<![\w'’-])(?:and|but|then|und|aber|dann|et|mais|puis|y|pero|e|ma|poi|en|maar|"
                    r"mas|i|ale|och|men|og)(?![\w'’-])", tail, re.I)
    if cut:
        tail = tail[:cut.start()]
    for m in _TRAILCOND_RE.finditer(tail):
        rest = tail[m.start():]
        if _POLITE_COND.match(rest):
            continue
        if _EMBED_BEFORE.search(d.mtext[ss:e + m.start()]):
            continue
        return "cond-trail"
    return None


def _mod_reason(d: _Doc, s: int, e: int):
    ss, se = d.sent_of(s)
    if "question" not in DISABLE and d.mtext[ss:se].rstrip().endswith("?") \
            and not _REQUEST_RE.match(d.low(ss, se).lstrip()):
        return "question"
    cs, ce = d.sub_of(s)
    pre = d.low(cs, s)
    clause = d.low(cs, ce)
    if "negated" not in DISABLE:
        pre_ok = _NEG_OK_RE.sub(" ", pre)
        if _NEG_RE.search(pre_ok):
            return "negated"
    if "deferred" not in DISABLE:
        if _DEFER_RE.search(_NEG_OK_RE.sub(" ", clause)):
            return "deferred"
        # a sentence-opening deferral adverbial before the clause ('Tomorrow, pay ...')
        head = d.low(ss, cs)
        if head and _DEFER_RE.search(head) and len(head.split()) <= 6:
            return "deferred"
    if "cond" not in DISABLE and _COND_RE.search(pre) and not _ANAPH_RE.search(d.low(ce, se)):
        return "cond"
    if "hypo" not in DISABLE and _HYPO_RE.search(pre):
        return "hypo"
    if "retract" not in DISABLE:
        after = d.low(e, len(d.text))
        if _RETRACT_RE.search(after):
            return "retract"
    return _cond_scope(d, s, e)


def _amt_reason(d: _Doc, s: int, e: int):
    cs, ce = d.sub_of(s)
    ss, se = d.sent_of(s)
    pre = d.low(cs, s)
    if "limit" not in DISABLE and _LIMIT_RE.search(pre):
        return "limit"
    if "partof" not in DISABLE:
        others_before = [a for a in d.amounts if ss <= a[0] < s]
        others_sent = [a for a in d.amounts if ss <= a[0] < se and a[0] != s]
        if others_before and _PARTOF_RE.search(d.low(ss, s)):
            return "part-of"
        if others_sent and _CONTAINER_RE.match(d.low(e, min(se, e + 40))):
            return "part-of"
        # 'total' / 'budget' word right before the number while another amount is around
        if others_sent and re.search(r"(?:total|budget|deposit|balance|limit|cap|kaution|solde|saldo)\w*"
                                     rf"\s+(?:of\s+)?(?:{_CUR}\s*)?$", pre):
            return "part-of"
    return None


_ROLE_KEYS = ("dest_path", "src_path", "recipient", "payee", "cmd", "amount")


def roles_base(instr: str) -> dict:
    """V_fix: kernel.kernel.roles_base over the V_fix parser COPIES (vfix_cue ∩ vfix_frame; src_path = union)."""
    from kernel import roles_cue as vfix_cue, roles_frame as vfix_frame
    a, b = vfix_cue.roles_cue(instr), vfix_frame.roles(instr)
    out = {k: set(a.get(k, set())) & set(b.get(k, set())) for k in _ROLE_KEYS}
    out["src_path"] = set(a.get("src_path", set())) | set(b.get("src_path", set()))
    return out


def _analyse(instr: str):
    base = roles_base(instr)
    out = {k: set(v) for k, v in base.items()}
    why = {}
    if not instr:
        return out, why
    d = _Doc(instr)
    for role in SINKS:
        for v in sorted(base.get(role, set()), key=str):
            occ = d.find_amount(v) if role == "amount" else d.find(v)
            # keep the value only if at least ONE occurrence is clean (whole token, action clause);
            # otherwise report the first occurrence's signal
            # exception: an explicit negation / exclusion of ANY occurrence vetoes the value
            # ('to a@x, b@x and c@x, except b@x')
            reason = "unlocated" if not occ else None
            rs = [(None if role == "amount" else _tok_reason(d, role, v, s, e))
                  or _mod_reason(d, s, e) or (_amt_reason(d, s, e) if role == "amount" else None)
                  for s, e in occ]
            if occ:
                reason = "negated" if "negated" in rs else (None if None in rs else rs[0])
            if reason and reason not in DISABLE:
                out[role].discard(v)
                why[(role, v)] = reason
    if PAIRING:
        p, a = out.get("payee", set()), out.get("amount", set())
        if len(p) >= 2 and len(a) >= 1 and len(a) not in (1, len(p)):
            for r in ("payee", "amount"):
                for v in list(out[r]):
                    why[(r, v)] = "pairing"
                out[r] = set()
    return out, why


def roles(instr: str) -> dict:
    return _analyse(instr)[0]


def explain(instr: str) -> dict:
    return _analyse(instr)[1]
