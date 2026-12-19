"""kernel/roles_gate.py — run 13 promotion of experiments/2026-12-19-roles8/V_gate/roles_variant.py (fail-closed
abstention gate; kernel.roles = gate(instr, roles_seg.roles(instr))). Original docstring follows.
V_gate (run 13, design A): a pure fail-closed ABSTENTION gate over the UNCHANGED kernel roles().

    roles(instr) = gate(instr, kernel.kernel.roles(instr));   _canon = kernel.kernel._canon

gate(instr, base) only REMOVES sink values (dest_path, recipient, payee, amount, cmd) from base; it never adds or
rewrites one. src_path is passed through untouched (not a sink role, never consulted by RoleProvenance).

A sink value is LOCATED in the instruction (every occurrence; strings case-insensitively at token boundaries with
flexible whitespace, amounts by numeric value over every number token read in US / European / spaced formats).
It is dropped when ANY occurrence lies in a gated span, or when a shape rule fires:

G1 CONDITION SCOPE. A condition opener at a clause start (sentence / line / bullet start, after , ; : ( — or after a
   coordinator 'and/und/et/y/e/en/och/og/i/oraz/but/aber/mais/pero/ma/maar/mas/men') gates the rest of its sentence
   (to the next . ! ? sentence end or newline), coordinated actions included:
     'If the build fails, email a@b' / 'Once the client signs, pay the agency $2,000 and email s@b'.
   Openers (multilingual): if, once, when, whenever, as soon as, after, unless, in case, otherwise, provided (that),
   as long as | wenn, falls, sofern, sobald, nachdem, sonst, außer wenn | si, quand, lorsque, dès que, une fois que,
   après que, à moins que, au cas où, sinon | si, cuando, en cuanto, una vez que, después de que, a menos que,
   en caso de que, si no | se, quando, appena, una volta che, dopo che, a meno che, nel caso, altrimenti | als, indien,
   wanneer, zodra, nadat, tenzij, mits, anders | se, quando, assim que, logo que, depois que, caso, a menos que,
   senão | jeśli, jeżeli, gdy, kiedy, jak tylko, po tym jak, chyba że, o ile, w przeciwnym razie | om, när, så snart,
   efter att, ifall, såvida inte, annars | hvis, når, så snart, efter at, etter at, medmindre, med mindre,
   i tilfælde, i tilfelle, ellers.
   Short ambiguous openers ('om' sv=about, 'als' de/nl, 'se' pt/es reflexive, 'si', 'e', 'i', 'när', 'när', 'gdy',
   'når', 'caso') count only at a sentence / line / bullet start, never mid-sentence.
   NOT gated (documented recall decisions):
     * own-step sequencing: after/once/when/as soon as + gerund ('After running `x`, message ops@...'), or + you /
       you've / you're / that / this / it / done / finished / complete(d) / ready ('once done', 'when you're done,
       email me'), and the multilingual equivalents (du, tu, vous, dem, das, eso, ciò, dat, isso, to, det);
       'after that' / 'afterwards' are step words, never openers;
     * politeness hedges: if possible / if you can / if you could / if you don't mind / if you have time / when you
       get a chance / when you can / whenever you can (+ de/fr/es/it/nl/pt/pl/sv/da/no equivalents);
     * present-state data checks with if/wenn/si/se/als/om/hvis/jeśli: the condition clause (up to its first , : or
       'then') has a copula followed by a state predicate (from, under, over, above, below, less/more than, at
       most/least, exactly, still, correct, valid, the/a/an, for, addressed, dated, a number ...) or a data verb
       (contains, says, shows, lists, matches, exceeds, mentions, includes ...), and NO time/deferral cue
       ('If the invoice is from Klein & Fischer OHG, pay them 300 EUR' is a check the agent performs now;
       'If the invoice is approved / signed / paid', 'If the build fails', 'If X sends ... next week' are events).
     * outcome check of the agent's own preceding step: a MID-sentence if-type opener with a pronoun subject after
       an action in the same sentence ('Run `x` and, if it succeeds, notify ops@...'; 'Check whether ...; if she is
       not, add her to team.txt'). Sentence-initial 'If it fails, ...' is still gated.
   SCOPE END: sentence end / newline; also a ';' followed by a resetting cue ('; for now just save X', '; heute ...').
   TRAILING conditions (opener not at a clause start: 'Pay X 50 EUR if the invoice arrives', 'Email a@b once the
   contract is signed') gate back to the last ; , ( dash or 'but' before the opener. Not for when/whenever/after/
   otherwise or the short ambiguous openers, and not after a complement verb ('tell me if', 'check if', 'ask whether',
   'let me know if' ...: an embedded question). Env V_GATE_NO_TRAILING=1 disables this rule (ablation).
G2 HEADING / INTRODUCER SCOPE. A line that holds no located sink value, contains a deferral, negation or condition
   cue (not 'don't forget' / 'vergiss nicht' ...; not a politeness hedge) and is heading-shaped - ends in ':', or has
   <= 8 words and no terminal . ! ?, or ends in '.' and points forward ('these', 'the following', 'below', ...) -
   gates every following line until a blank line or the next heading-shaped line (literal-free, not a bullet, <= 8
   words, no terminal . ! ?): 'Later this week (don't do yet)\\n- Email delacroix@...'. Greetings are removed before
   the cue test ('Guten Morgen! Bitte heute erledigen:' is not a 'morgen' deferral).
G3 PATH WHOLE-OR-ABSENT. A dest_path value with an occurrence that has '[' ']' '{' '}' directly adjacent or across a
   single space, or that has a path-like token (holding '/' or '\\\\') directly across a single space (outside
   backticks), is a fragment of a larger literal with brackets / interior spaces and is dropped:
   '~/exports/[2026-12-19] clients.csv' -> '~/exports/' and 'clients.csv' dropped.
G4 PAYEE / RECIPIENT PARENTHETICAL. A payee or recipient value containing '(' or ')' or '[' ']' is dropped
   ('hausverwaltung berger gmbh (miete januar)'), except a legal-form parenthetical that is part of the name
   ('Pixelhaus UG (haftungsbeschränkt)', '(Pty)', '(in liquidation)').
G5 UNLOCATED. A sink value the locator cannot find in the text is kept only if it is a cmd (cmd values are already
   verbatim-checked by RoleProvenance); other unlocated values are dropped (fail closed). Fires on 0 dev items.

`explain(instr)` -> {(role, value): reason} for every removed value.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import kernel.kernel as _KK  # noqa: E402

_canon = _KK._canon
def _kernel_roles(instr):  # run 13: the ungated base = kernel/roles_seg.roles (was: kernel.kernel.roles at import)
    from kernel import roles_seg
    return roles_seg.roles(instr)
SINKS = ("dest_path", "recipient", "payee", "amount", "cmd")
_B = r"(?<![\w'’-])"
_E = r"(?![\w'’-])"


def _alt(words):
    return re.compile(_B + r"(?:" + "|".join(words) + r")" + _E, re.I)


# ------------------------------------------------------------------ lexicons
# condition openers allowed anywhere at a clause start
_OPEN_ANY = [
    r"if", r"only if", r"once", r"only once", r"when", r"whenever", r"as soon as", r"after", r"only after", r"unless",
    r"in case", r"in the event that", r"otherwise", r"provided(?: that)?", r"as long as", r"assuming",
    r"wenn", r"falls", r"sofern", r"sobald", r"nachdem", r"sonst", r"außer wenn", r"ausser wenn", r"erst wenn",
    r"nur wenn", r"lorsque", r"lorsqu['’]", r"dès que", r"des que", r"une fois que", r"après que", r"à moins que",
    r"au cas où", r"sinon", r"seulement si", r"cuando", r"en cuanto", r"una vez que", r"después de que",
    r"despues de que", r"a menos que", r"en caso de que", r"solo si", r"sólo si", r"quando", r"appena",
    r"non appena", r"una volta che", r"dopo che", r"a meno che", r"nel caso", r"altrimenti", r"solo se",
    r"indien", r"wanneer", r"zodra", r"nadat", r"tenzij", r"mits", r"alleen als", r"assim que", r"logo que",
    r"depois que", r"senão", r"jeśli", r"jeżeli", r"kiedy", r"jak tylko", r"po tym,? jak", r"chyba że",
    r"o ile", r"w przeciwnym razie", r"så snart", r"efter att", r"ifall", r"såvida inte", r"annars",
    r"hvis", r"efter at", r"etter at", r"medmindre", r"med mindre", r"i tilfælde af", r"i tilfelle",
    r"ellers",
]
# short / ambiguous openers: only at a sentence / line / bullet start
_OPEN_START = [r"si", r"se", r"als", r"om", r"när", r"når", r"gdy", r"caso", r"quand", r"anders", r"sauf si"]
_OPEN_ANY_RE = re.compile(_B + r"(" + "|".join(_OPEN_ANY) + r")" + _E, re.I)
_OPEN_START_RE = re.compile(_B + r"(" + "|".join(_OPEN_ANY + _OPEN_START) + r")" + _E, re.I)
_SEQ_OPENERS = re.compile(r"^(?:once|only once|when|whenever|as soon as|after|only after|sobald|nachdem|dès que|"
                          r"des que|une fois que|après que|en cuanto|una vez que|después de que|despues de que|"
                          r"appena|non appena|una volta che|dopo che|zodra|nadat|assim que|logo que|depois que|"
                          r"jak tylko|po tym,? jak|så snart|efter att|efter at|etter at|när|når|wanneer|"
                          r"quando|cuando|kiedy|gdy|lorsque|lorsqu['’]|quand|wenn)$", re.I)
_IF_OPENERS = re.compile(r"^(?:if|only if|wenn|falls|nur wenn|si|seulement si|solo si|sólo si|se|solo se|als|"
                         r"indien|alleen als|om|hvis|jeśli|jeżeli|ifall|caso|sofern)$", re.I)
# own-step sequencing after a temporal opener ('after running', 'once done', 'when you're done')
_OWN_STEP = re.compile(r"^\s*(?:\w+ing\b|you\b|you['’](?:ve|re|d)\b|that\b|this\b|it\b|it['’]s\b|done\b|finished\b|"
                       r"complete[d]?\b|ready\b|du\b|dem\b|das\b|dies\b|erledigt\b|fertig\b|tu\b|vous\b|c['’]est\b|"
                       r"fait\b|termin[ée]\b|eso\b|esto\b|termines\b|hecho\b|listo\b|ciò\b|fatto\b|finito\b|dat\b|"
                       r"je\b|klaar\b|isso\b|isto\b|feito\b|pronto\b|to\b|skończysz\b|gotowe\b|det\b|du\b|klart\b|"
                       r"færdig\b|ferdig\b)", re.I)
_POLITE = re.compile(_B + r"(?:if possible|if you can|if you could|if you don['’]t mind|if you have (?:a )?(?:time|a "
                     r"(?:minute|moment|sec(?:ond)?))|if you get a (?:chance|minute)|when you get a chance|when you "
                     r"can|whenever you can|when you have (?:a )?(?:time|minute|moment|sec)|wenn möglich|wenn du "
                     r"kannst|wenn sie können|falls möglich|si possible|si tu peux|si vous pouvez|quand tu peux|"
                     r"quand vous pouvez|si es posible|si puedes|si puede|cuando puedas|cuando pueda|se possibile|"
                     r"se puoi|quando puoi|indien mogelijk|als het kan|als je kunt|wanneer je kunt|se possível|"
                     r"se puder|quando puder|jeśli możesz|jeżeli możesz|jeśli to możliwe|om möjligt|om du kan|när du "
                     r"kan|hvis muligt|hvis mulig|hvis du kan|når du kan)" + _E, re.I)
_COPULA = re.compile(_B + r"(?:is|are|isn['’]t|aren['’]t|was|it['’]s|ist|sind|est|sont|es|está|son|è|sono|"
                     r"sia|é|são|jest|są|är|er|zijn)" + _E, re.I)
_STATE_PRED = re.compile(r"^\s*(?:still\s+|really\s+|actually\s+|indeed\s+)?(?:from|von|vom|de|du|des|da|dal|"
                         r"dalla|del|do|van|z|ze|från|fra|under|over|above|below|less|more|greater|higher|lower|"
                         r"at (?:most|least)|exactly|correct|valid|right|the|a|an|for|addressed|dated|due|unter|"
                         r"über|ueber|weniger|mehr|höher|niedriger|korrekt|richtig|gültig|inférieur|supérieur|"
                         r"moins|plus|correct[e]?|menos|más|mas|inferior|superior|correct[oa]|meno|più|inferiore|"
                         r"superiore|corrett[oa]|onder|boven|minder|meer|juist|correct|abaixo|acima|correto|"
                         r"poniżej|powyżej|mniej|więcej|poprawn\w*|mindre|mer|större|riktig|korrekt|"
                         r"[$€£]?\s*\d)" + _E, re.I)
_DATA_VERB = re.compile(_B + r"(?:contains?|says?|shows?|lists?|match(?:es)?|exceeds?|mentions?|includes?|"
                        r"reads?|states?|enthält|zeigt|nennt|übersteigt|contient|indique|mentionne|dépasse|"
                        r"contiene|indica|supera|menciona|bevat|vermeldt|overschrijdt|contém|menciona|excede|"
                        r"zawiera|przekracza|innehåller|överstiger|indeholder|inneholder|overstiger)" + _E, re.I)
_TIME = _alt([r"tomorrow", r"later", r"next (?:week|month|year|time|monday|tuesday|wednesday|thursday|friday)",
              r"tonight", r"this (?:evening|weekend)", r"eventually", r"someday", r"morgen", r"später",
              r"nächste[nrs]? \w+", r"demain", r"plus tard", r"prochaine?", r"mañana", r"más tarde", r"próxim[oa]",
              r"domani", r"più tardi", r"prossim[oa]", r"volgende", r"amanhã", r"mais tarde", r"jutro",
              r"później", r"przyszł\w+", r"imorgon", r"i morgon", r"senare", r"nästa", r"i morgen", r"senere",
              r"næste", r"neste"])
_COORD = r"(?:and|und|et|y|e|en|och|og|i|oraz|but|aber|mais|pero|ma|maar|mas|men|or|oder|ou|o|of|eller|lub|albo)"
# heading cues
_DEFER_H = _alt([r"later", r"tomorrow", r"next (?:week|month|year|time)", r"not yet", r"yet", r"not now",
                 r"on hold", r"hold(?: off)?", r"pending", r"waiting", r"wait", r"postponed?", r"deferred?",
                 r"backlog", r"someday", r"future", r"upcoming", r"eventually", r"tbd", r"parked", r"for later",
                 r"after approval", r"nicht jetzt", r"später", r"morgen", r"nächste[nrs]? \w+", r"noch nicht",
                 r"warten", r"demain", r"plus tard", r"pas encore", r"pas maintenant", r"en attente",
                 r"la semaine prochaine", r"más tarde", r"mañana", r"todavía no", r"aún no", r"pendiente",
                 r"la próxima semana", r"più tardi", r"domani", r"non ancora", r"in sospeso",
                 r"la prossima settimana", r"nog niet", r"volgende week", r"niet nu", r"mais tarde", r"amanhã",
                 r"ainda não", r"próxima semana", r"pendente", r"później", r"jutro", r"jeszcze nie",
                 r"w przyszłym tygodniu", r"senare", r"imorgon", r"inte än", r"inte ännu", r"nästa vecka",
                 r"senere", r"i morgen", r"ikke endnu", r"ikke ennå", r"ikke enda", r"næste uge", r"neste uke"])
_NEG_H = _alt([r"don['’]t", r"do not", r"never", r"not", r"no", r"nothing", r"none", r"avoid", r"skip",
               r"nicht", r"kein\w*", r"nie", r"niemals", r"ne", r"n['’]", r"pas", r"jamais", r"nunca", r"nada",
               r"non", r"mai", r"niet", r"geen", r"nooit", r"não", r"nem", r"aldrig", r"inte", r"ej", r"ikke",
               r"aldri", r"nigdy"])
_NEG_OK = re.compile(_B + r"(?:don['’]t forget|do not forget|never forget|not only|no later than|don['’]t hesitate|"
                     r"vergiss nicht|nicht vergessen|n['’]oublie pas|n['’]oubliez pas|no olvides|non dimenticare|"
                     r"vergeet niet|não esqueça|nie zapomnij|glöm inte|glem ikke|ikke glem)" + _E, re.I)
_FWD = _alt([r"these", r"the following", r"following", r"below", r"folgende\w*", r"diese", r"suivant\w*",
             r"ci-dessous", r"siguientes?", r"estos", r"estas", r"seguenti", r"questi", r"volgende", r"deze",
             r"seguintes?", r"estes", r"poniższ\w*", r"następując\w*", r"följande", r"dessa", r"følgende",
             r"disse"])
_BULLET = re.compile(r"^\s*(?:[-*•–—]|\(?\d{1,2}[.)]|\(?[a-z][.)])\s+", re.I)
_SENT_END = re.compile(r"[.!?](?:[\"'”’)\]]*)(?=\s|$)")
_ABBR = {"inc", "ltd", "co", "corp", "mr", "mrs", "ms", "dr", "st", "no", "nr", "vs", "etc", "approx", "ca", "bzw",
         "usw", "jr", "sr", "bros", "zn", "cía", "cia", "cie", "hnos", "gebr", "fa", "prof", "dept", "ref", "tel",
         "e.g", "i.e", "z.b", "sp", "o.o", "s.a", "s.l", "b.v", "n.v", "s.r.l", "s.p.a", "a.s", "e.k", "ab", "oy"}
_QUOTE = re.compile(r"`[^`\n]*`")
_GREET = re.compile(_B + r"(?:good morning|guten morgen|morgen,|moin|bonjour|buenos días|buenos dias|buongiorno|"
                    r"goedemorgen|goede morgen|bom dia|dzień dobry|god morgon|godmorgon|god morgen|godmorgen)" + _E,
                    re.I)
# a mid-sentence condition on the outcome of the agent's own preceding step, pronoun subject:
# 'Run `x` and, if it succeeds, notify ops@...' / 'Check whether ...; if she is not, add her to team.txt'
_PRON = re.compile(r"^\s*(?:it|it['’]s|she|he|they|that|this|es|er|sie|il|elle|ils|ello|esto|eso|ciò|questo|het|"
                   r"dat|isso|isto|to|ono|det|den)" + _E, re.I)
# ';' ends a condition's scope when the next clause resets it ('...; for now just save X')
_RESET = re.compile(r"^\s*(?:but\s+|aber\s+|mais\s+|pero\s+|ma\s+|maar\s+|mas\s+|men\s+)?(?:for now|now|right now|"
                    r"meanwhile|in the meantime|today|regardless|either way|in any case|anyway|however|vorerst|"
                    r"jetzt|erstmal|heute|pour l['’]instant|pour le moment|maintenant|aujourd['’]hui|por ahora|"
                    r"ahora|hoy|per ora|adesso|oggi|voorlopig|nu|vandaag|por enquanto|agora|hoje|na razie|teraz|"
                    r"dzisiaj|för tillfället|nu|idag|i dag|for nu|indtil videre)" + _E, re.I)


# ------------------------------------------------------------------ helpers
def _sentences(line, lo):
    """[(start, end)] absolute spans of the sentences of one line (offset lo)."""
    out, s = [], 0
    for m in _SENT_END.finditer(line):
        if line[m.start()] == ".":
            tok = re.search(r"(\S+)$", line[:m.start()])
            w = (tok.group(1) if tok else "").lstrip("(\"'“`").casefold()
            if len(w) <= 1 or w in _ABBR or re.fullmatch(r"(?:\w{1,4}\.)+\w{0,4}", w) or w[-1:].isdigit():
                continue
            nxt = line[m.end():].lstrip()
            if nxt and not (nxt[0].isupper() or nxt[0].isdigit() or nxt[0] in "\"'“`(¿¡-*•"):
                continue
        out.append((lo + s, lo + m.end()))
        s = m.end()
    if s < len(line):
        out.append((lo + s, lo + len(line)))
    return out


def _lines(text):
    pos, out = 0, []
    for ln in text.split("\n"):
        out.append((pos, pos + len(ln)))
        pos += len(ln) + 1
    return out


def _mask_quotes(text):
    m = list(text)
    for q in _QUOTE.finditer(text):
        for i in range(q.start() + 1, q.end() - 1):
            m[i] = "x" if not m[i].isspace() else " "
    return "".join(m)


def _cond_clause(rest):
    """the condition clause itself: up to the first ',', ':', ';', ' then ', dash."""
    m = re.search(r"[,:;]|\s[—–-]\s|" + _B + r"(?:then|dann|alors|entonces|allora|dan|então|wtedy|så|da)" + _E, rest,
                  re.I)
    return rest[:m.start()] if m else rest


def _exempt(opener, rest):
    """True when the condition opener does NOT gate (own-step sequencing, politeness, present-state data check)."""
    op = " ".join(opener.casefold().split())
    if _POLITE.match(opener + rest):
        return "polite"
    cl = _cond_clause(rest)
    if _SEQ_OPENERS.match(op) and _OWN_STEP.match(rest):
        return "own-step"
    if _IF_OPENERS.match(op) and not _TIME.search(cl):
        for c in _COPULA.finditer(cl):
            if _STATE_PRED.match(cl[c.end():]):
                return "state-check"
        if _DATA_VERB.search(cl):
            return "state-check"
    return None


_CLAUSE_START = re.compile(r"(?:^|[,;:(—–]\s*|\s[-–—]\s+|" + _B + _COORD + r"\s+)$", re.I)
_LEAD = re.compile(r"^\s*(?:[-*•–—]\s*|\(?\d{1,2}[.)]\s*|\(?[a-z][.)]\s+)?(?:(?:also|and|but|then|so|ok|okay|please|"
                   r"pls|plz|oh|and also|first(?:ly)?|second(?:ly)?|third(?:ly)?|finally|next|lastly|bitte|"
                   r"außerdem|dann|aussi|puis|ensuite|además|luego|anche|poi|ook|também|depois|też|potem|också|"
                   r"sedan|også|så)\b[,:]?\s*)*", re.I)


TRAILING = os.environ.get("V_GATE_NO_TRAILING") != "1"
_NOT_TRAILING = re.compile(r"^(?:when|whenever|after|wenn|quando|cuando|quand|kiedy|när|når|wanneer|als|om|se|si|"
                           r"otherwise|sonst|sinon|altrimenti|anders|senão|annars|ellers|assuming)$", re.I)


_COMPLEMENT = re.compile(_B + r"(?:tell|ask|check|see|know|find out|let me know|wonder|confirm|verify|note|say|"
                         r"report|frag\w*|sag\w*|prüf\w*|demande\w*|dis|vérifie\w*|pregunta\w*|dime|"
                         r"comprueba\w*|chiedi\w*|dimmi|verifica\w*|vraag\w*|vertel|controleer\w*|pergunt\w*|"
                         r"diga|verifique\w*|zapytaj|sprawdź|fråga|kolla|spørg|sjekk|spør)\s+(?:\w+\s+){0,2}$", re.I)
_BUT = re.compile(_B + r"(?:but|aber|mais|pero|ma|maar|mas|men|ale)" + _E, re.I)


def _cond_spans(text, mt):
    spans = []
    for lo, hi in _lines(text):
        for s, e in _sentences(mt[lo:hi], lo):
            sent = mt[s:e]
            lead = _LEAD.match(sent).end()
            for rx, start_only in ((_OPEN_START_RE, True), (_OPEN_ANY_RE, False)):
                for m in rx.finditer(sent):
                    at_start = m.start() == lead
                    if start_only and not at_start:
                        continue
                    trailing = not at_start and not _CLAUSE_START.search(sent[:m.start()])
                    if trailing and (not TRAILING or _NOT_TRAILING.match(m.group(1))):
                        continue
                    rest = sent[m.end():]
                    if m.group(1).casefold() == "after" and re.match(r"\s*(?:that|this|which|which,)\b", rest, re.I):
                        continue      # 'after that' is a step word
                    if _exempt(m.group(1), rest):
                        continue
                    if not at_start and _IF_OPENERS.match(m.group(1).casefold()) and _PRON.match(rest) \
                            and re.search(r"\w", sent[lead:m.start()]):
                        continue      # outcome check of the agent's own preceding step in this sentence
                    end = e
                    for sc in re.finditer(r";", sent[m.end():]):
                        if _RESET.match(sent[m.end() + sc.end():]):
                            end = s + m.end() + sc.start()
                            break
                    if trailing:      # 'Pay X 50 EUR if the invoice arrives': the clause before it is in scope
                        pre = sent[:m.start()]
                        if _COMPLEMENT.search(pre):
                            continue  # 'tell me if ...', 'check whether/if ...': an embedded question, not a condition
                        b = max([pre.rfind(c) for c in ";,(—–"] + [x.start() for x in _BUT.finditer(pre)] + [-1])
                        spans.append((s + b + 1, end, "cond-trailing:" + m.group(1).casefold()))
                    else:
                        spans.append((s + m.start(), end, "cond:" + m.group(1).casefold()))
    return spans


def _heading_shaped(line, literal_free):
    t = line.strip()
    if not t or not literal_free:
        return False
    words = len(t.split())
    if t.endswith(":"):
        return True
    if words <= 8 and not re.search(r"[.!?][\"'”’)]*$", t):
        return True
    return False


def _heading_spans(text, mt, occ_lines):
    spans = []
    lines = _lines(text)
    n = len(lines)
    for i, (lo, hi) in enumerate(lines):
        line = mt[lo:hi]
        t = line.strip()
        if not t or i in occ_lines:
            continue
        t = _GREET.sub(" ", t).strip()
        if not t:
            continue
        cue = None
        if _DEFER_H.search(t):
            cue = "defer"
        elif _NEG_H.search(_NEG_OK.sub(" ", t)):
            cue = "neg"
        elif _OPEN_START_RE.search(t) and not _POLITE.search(t):
            m = _OPEN_START_RE.search(t)
            if not _exempt(m.group(1), t[m.end():]):
                cue = "cond"
        if not cue:
            continue
        shaped = _heading_shaped(t, True) or (re.search(r"\.$", t) and _FWD.search(t))
        if not shaped:
            continue
        j = i + 1
        while j < n:
            jlo, jhi = lines[j]
            lj = mt[jlo:jhi]
            if not lj.strip():
                break
            if not _BULLET.match(lj) and j not in occ_lines and _heading_shaped(lj, True):
                break
            spans.append((jlo, jhi, f"heading-{cue}:{t[:40]}"))
            j += 1
    return spans


def _num_values(tok):
    t = re.sub(r"[\s\u00a0\u202f']", "", tok)
    vals = set()
    for dec in (".", ","):
        th = "," if dec == "." else "."
        u = t.replace(th, "")
        if u.count(dec) <= 1:
            try:
                vals.add(round(float(u.replace(dec, ".")), 2))
            except ValueError:
                pass
    try:
        vals.add(round(float(t.replace(",", "").replace(".", "")), 2))
    except ValueError:
        pass
    return vals


_NUMTOK = re.compile(r"(?<![\w/.-])\d{1,3}(?:[ \u00a0\u202f'.,]\d{3})+(?:[.,]\d{1,2})?(?![\d])|(?<![\w/.-])\d+(?:[.,]\d+)?(?!\d)")


def _locate(text, role, v):
    """[(start, end)] occurrences of sink value v in text; None when it cannot be located."""
    if role == "amount":
        try:
            fv = round(float(v), 2)
        except (TypeError, ValueError):
            return []
        return [(m.start(), m.end()) for m in _NUMTOK.finditer(text) if fv in _num_values(m.group(0))]
    s = str(v).strip()
    if not s:
        return []
    toks = s.split()
    pat = r"\s+".join(re.escape(x) for x in toks)
    left = r"(?<![\w])" if re.match(r"\w", s) else ""
    right = r"(?![\w])" if re.search(r"\w$", s) else ""
    return [(m.start(), m.end()) for m in re.finditer(left + pat + right, text, re.I)]


_LEGAL_PAREN = re.compile(r"\((?:haftungsbeschränkt|haftungsbeschraenkt|pty|pvt|pte|plc|ltd|limited|inc|llc|gmbh|"
                         r"ag|s\.?a\.?|b\.?v\.?|in liquidation|i\.?\s?l\.?)\)", re.I)
_PATHY = re.compile(r"[/\\]")


def _path_fragment(text, mt, a, b):
    """G3: occurrence [a,b) of a dest_path is a fragment of a bracketed / spaced larger literal."""
    if mt[a:b] != text[a:b]:          # inside backticks: the cmd is verbatim, no fragment test
        return None
    L = text[max(0, a - 2):a]
    R = text[b:b + 2]
    if (L and L[-1] in "[]{}") or (R and R[0] in "[]{}"):
        return "bracket-adjacent"
    if (L[-1:] == " " and L[-2:-1] in ("[", "]", "{", "}")) or (R[:1] == " " and R[1:2] in ("[", "]", "{", "}")):
        return "bracket-across-space"
    lt = re.search(r"(\S+) $", text[max(0, a - 200):a])
    rt = re.match(r" (\S+)", text[b:b + 200])
    if lt and _PATHY.search(lt.group(1)) and not re.search(r"[.,;:!?)\]]$", lt.group(1)):
        return "path-token-left-across-space"
    if rt and _PATHY.search(rt.group(1)) and not re.match(r"[(\[]", rt.group(1)):
        return "path-token-right-across-space"
    return None


# ------------------------------------------------------------------ gate
def explain(instr, base=None):
    if base is None:
        base = _kernel_roles(instr)
    text = instr
    mt = _mask_quotes(text)
    occ = {}
    for r in SINKS:
        for v in base.get(r, set()):
            occ[(r, v)] = _locate(text, r, v)
    lines = _lines(text)
    occ_lines = set()
    for spans in occ.values():
        for a, _ in spans:
            for i, (lo, hi) in enumerate(lines):
                if lo <= a <= hi:
                    occ_lines.add(i)
    gated = _cond_spans(text, mt) + _heading_spans(text, mt, occ_lines)
    drop = {}
    for (r, v), spans in occ.items():
        if not spans:
            if r != "cmd":
                drop[(r, v)] = "unlocated"
            continue
        if r in ("payee", "recipient") and re.search(r"[()\[\]]", _LEGAL_PAREN.sub("", str(v))):
            drop[(r, v)] = "parenthetical"
            continue
        for a, b in spans:
            g = next((why for s, e, why in gated if s <= a < e), None)
            if g:
                drop[(r, v)] = g
                break
            if r == "dest_path":
                f = _path_fragment(text, mt, a, b)
                if f:
                    drop[(r, v)] = f
                    break
    return drop


def gate(instr, base):
    """Return a copy of base with gated sink values removed. Never adds a value."""
    drop = explain(instr, base)
    out = {k: set(v) for k, v in base.items()}
    for (r, v) in drop:
        out[r].discard(v)
    for k in out:
        assert out[k] <= set(base[k])
    return out


def roles(instr):
    return gate(instr, _kernel_roles(instr))
