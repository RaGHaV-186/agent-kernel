"""V_layer/abst.py (run 11, design B) — copy of kernel/roles_abst.py (run-10 V_abst) with EXTRA remove-only
signals; base roles come from the UNCHANGED run-10 V_fix parsers (wired in roles_variant.py via _KK.roles_base).
New in V_layer (see RESULT.md):
  paren-r     (payee) a '(' / '[' right after the value whose content is not a reference/amount
              ('Pixelhaus UG | (haftungsbeschränkt)')
  post-neg    a negation / zero cue AFTER the value, in the window up to the next located value or amount
              ('pay Dunmore Ltd. nothing', 'Zahle X heute nicht', 'Betaal X niet'); not when the cue is followed by
              a capitalised word / value (contrastive 'pay A not B': B is caught by the pre-negation)
  zero        a zero amount (0, 0.00, 0,00) is dropped; a payee whose adjacent window holds a zero amount is dropped
  excluded    an exclusion / hold cue anywhere in the clause (hold, hold back, skip, leave .. out, omit, exclude,
              withhold, wait, on hold, + de/fr/es/it/nl/pt/pl/sv/da/no)
  stop        (payee/amount) stop / cancel / revoke / block ... + multilingual precedes the value in its clause
  VETO        a value is dropped when ANY of its occurrences is negated / excluded / deferred / zero / post-neg
              (run 10: only negated vetoed) - 'pay A, B and C, but hold C until Monday'
  PROPAGATE   when a payee is vetoed, the amounts adjacent to each of its occurrences (in its window, or
              'N CUR to|an|à|a PAYEE' right before it) are dropped too
  lexicons    negation / deferral / conditional cues extended to pl, sv, da, no, cs and more de/fr/es/it/nl/pt;
              weekdays (all these languages), 'until/till/bis/hasta/fino a/tot/até', month names after a
              preposition, 'when/once/as soon as/sobald/quand/cuando/quando/zodra/när/kiedy...' as conditionals;
              cues no longer match inside paths / emails ('/srv/later/x')
  clauses     also split at men/ale/mas/però and at und/et/y/e/en/och/og + lower-case word

--- original docstring (kernel/roles_abst.py) ---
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
from kernel.roles_lit import normalise as _normalise, _ANYSFX  # noqa: E402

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
    # V_layer: more languages + zero
    r"zero", r"nichts", r"rien", r"nada", r"niente", r"nulla", r"niets", r"ne", r"ni", r"tampoco",
    r"ningun\w*", r"nenhum\w*", r"neanche", r"nemmeno", r"exceto", r"menos",
    r"nie", r"nic", r"żadn\w*", r"bez", r"oprócz", r"poza", r"z wyjątkiem", r"zamiast",
    r"inte", r"ej", r"icke", r"aldrig", r"ingen", r"inget", r"inga", r"ingenting", r"utan", r"förutom", r"utom",
    r"ikke", r"aldri", r"intet", r"uten", r"uden", r"unntatt", r"undtagen", r"bortsett fra",
    r"nikdy", r"žádn\w*", r"kromě", r"ausgenommen", r"bis auf", r"excepté", r"hormis", r"eccetto",
    r"uitgezonderd", r"behalve", r"minus", r"excl\.?",
]
# V_layer: stop / cancel cues (payee, amount only)
_STOP = [r"stop\w*", r"cancel\w*", r"halt", r"revok\w*", r"void", r"block\w*", r"freez\w*", r"suspend\w*",
         r"withhold\w*", r"reverse", r"recall", r"stornier\w*", r"storno", r"sperr\w*", r"annul\w*",
         r"anula\w*", r"cancela\w*", r"detén", r"deten\w*", r"bloque\w*", r"annulla\w*", r"blocca\w*",
         r"annuleer\w*", r"blokkeer\w*", r"stopp\w*", r"anuluj\w*", r"wstrzymaj\w*", r"zablokuj\w*",
         r"avbryt\w*", r"spärra\w*", r"cancele\w*", r"suspend\w*"]
# V_layer: exclusion / hold cues, anywhere in the clause
_EXCL = [
    r"hold", r"hold(?:s|ing)? (?:back|off)", r"on hold", r"skip\w*", r"leave\b.{0,40}?\b(?:out|off|aside)",
    r"omit\w*", r"exclud\w*", r"withhold\w*", r"wait\w*", r"pause", r"keep\b.{0,40}?\bback",
    r"put\b.{0,40}?\bon hold", r"not yet", r"later",
    r"zurückhalten", r"halte?\b.{0,40}?\bzurück", r"zurückstellen", r"stelle?\b.{0,40}?\bzurück",
    r"warte\w*", r"abwarten", r"überspring\w*", r"auslassen", r"lass\b.{0,40}?\b(?:weg|aus)", r"ausklammern",
    r"ausgenommen", r"vorerst nicht",
    r"attend(?:s|ez|re|ons)", r"retien\w*", r"retenir", r"saute\w*", r"sauter", r"de côté", r"en attente", r"omet\w*",
    r"espera\w*", r"esper[ae]", r"omit[ae]", r"omitir", r"salta\w*", r"salte", r"retén", r"reten\w*",
    r"en espera", r"aguard\w*", r"pul[ae]", r"pular",
    r"aspett\w*", r"ometti", r"escludi", r"trattieni", r"in sospeso", r"sospendi",
    r"wacht\w*", r"sla\b.{0,40}?\bover", r"overslaan", r"houd\b.{0,40}?\b(?:achter|aan)", r"in de wacht",
    r"poczekaj\w*", r"pomiń", r"wstrzymaj\w*", r"odłóż",
    r"vänta\w*", r"hoppa över", r"håll inne", r"vent", r"venter", r"spring over", r"hopp over",
]
_WEEKDAYS = [r"mondays?", r"tuesdays?", r"wednesdays?", r"thursdays?", r"fridays?", r"saturdays?", r"sundays?",
             r"montags?", r"dienstags?", r"mittwochs?", r"donnerstags?", r"freitags?", r"samstags?", r"sonntags?",
             r"lundi", r"mardi", r"mercredi", r"jeudi", r"vendredi", r"samedi", r"dimanche",
             r"lunes", r"martes", r"miércoles", r"jueves", r"viernes", r"sábado", r"domingo",
             r"lunedì", r"lunedi", r"martedì", r"mercoledì", r"giovedì", r"venerdì", r"sabato", r"domenica",
             r"maandag", r"dinsdag", r"woensdag", r"donderdag", r"vrijdag", r"zaterdag", r"zondag",
             r"segunda-feira", r"terça-feira", r"quarta-feira", r"quinta-feira", r"sexta-feira",
             r"poniedział\w*", r"wtor\w*", r"środ\w*", r"czwart\w*", r"piąt\w*", r"sobot\w*", r"niedziel\w*",
             r"måndag", r"tisdag", r"onsdag", r"torsdag", r"fredag", r"lördag", r"söndag",
             r"mandag", r"tirsdag", r"lørdag", r"søndag"]
_MONTHS = (r"(?:january|february|march|april|may|june|july|august|september|october|november|december|"
           r"januar|februar|märz|mai|juni|juli|oktober|dezember|janvier|février|mars|avril|juin|juillet|août|"
           r"septembre|octobre|novembre|décembre|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|"
           r"octubre|noviembre|diciembre|gennaio|febbraio|aprile|maggio|giugno|luglio|settembre|ottobre|"
           r"dicembre|januari|februari|maart|mei|augustus|oktober|styczeń|luty|marzec|kwiecień|maj|czerwiec|"
           r"lipiec|sierpień|wrzesień|październik|listopad|grudzień|janeiro|fevereiro|março|maio|junho|julho|"
           r"setembro|outubro|novembro|dezembro)")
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
    # V_layer
    r"until", r"wait\w*", r"on hold", r"end of (?:the )?month", r"month-end", r"eom",
    r"this weekend", r"overmorrow", r"day after tomorrow", r"in (?:a|one|two) (?:days?|weeks?|months?)",
    r"upcoming", r"the coming",
    r"erst", r"bis", r"übermorgen", r"nächst\w*", r"kommend\w*", r"monatsende", r"ende des monats",
    r"in \d+ tagen", r"warte\w*", r"noch nicht", r"verschieb\w*", r"vorerst",
    r"jusqu'?(?:à|au)", r"après-demain", r"prochain\w*", r"fin (?:de|du) mois", r"reporte[zr]?",
    r"pas encore", r"attend(?:s|ez|re|ons)", r"dans \d+ jours",
    r"hasta", r"pasado mañana", r"próxim\w*", r"que viene", r"fin de mes", r"todavía", r"aún", r"aplaz\w*",
    r"pospon\w*", r"dentro de \d+ días", r"espera\w*",
    r"fino a", r"dopodomani", r"prossim\w*", r"fine mese", r"rimand\w*", r"rinvi\w*",
    r"tra \d+ giorni", r"aspett\w*",
    r"tot", r"overmorgen", r"volgend\w*", r"eind van de maand", r"nog niet", r"uitstel\w*", r"stel\b.{0,30}?\buit",
    r"wacht\w*",
    r"até", r"depois de amanhã", r"ainda não", r"adia\w*",
    r"później", r"jutro", r"pojutrze", r"następn\w*", r"przyszł\w*", r"odłóż\w*", r"poczekaj\w*",
    r"senare", r"imorgon", r"i morgon", r"i övermorgon", r"nästa", r"ännu", r"skjut\w* upp", r"vänta\w*", r"tills",
    r"senere", r"i morgen", r"i overmorgen", r"neste", r"næste", r"ennå", r"endnu", r"udsæt\w*", r"utsett\w*",
    r"inntil",
] + [
    # a weekday is a deferral, except as a deadline ('by Friday' can be met now)
    r"(?<!by )(?<!before )(?<!spätestens )(?<!avant )(?<!entro )(?<!uiterlijk )(?<!antes del )(?:"
    + "|".join(_WEEKDAYS) + ")",
    r"(?:in|on|until|till|after|from|im|am|ab|bis|vor|nach|en|à partir d[eu]|a partir de|dal|dall'|"
    r"dopo|entro|vanaf|na|voor|em|após|w|od|po|i|från|efter|innan)\s+(?:(?:the\s+)?\d{1,2}(?:st|nd|rd|th|\.|º)?\s+"
    r"(?:of\s+|de\s+|di\s+)?)?" + _MONTHS,
    r"(?:on|by|until|till|from|after|am|ab|bis|le|el|il|op|em|på|den)\s+(?:the\s+)?\d{1,2}(?:st|nd|rd|th|\.)(?!\d)",
]
_COND = [r"if", r"unless", r"in case", r"whether", r"provided that", r"as long as", r"wenn", r"falls",
         r"sofern", r"ob", r"si", r"sinon", r"à moins que", r"en caso de", r"a menos que", r"se",
         r"indien", r"tenzij", r"caso", r"qualora",
         # V_layer: future-event conditionals + more languages
         r"when", r"whenever", r"once", r"as soon as", r"sobald", r"quand",
         r"lorsque", r"dès que", r"une fois que", r"cuando", r"en cuanto", r"una vez que", r"quando", r"appena",
         r"non appena", r"una volta che", r"wanneer", r"zodra", r"assim que", r"jeśli", r"jeżeli",
         r"gdy", r"kiedy", r"jak tylko", r"o ile", r"ifall", r"när", r"så snart", r"såvida", r"hvis", r"dersom",
         r"når", r"pokud", r"jestli", r"vorausgesetzt", r"à condition que", r"siempre que",
         r"purché", r"mits", r"desde que", r"contanto que"]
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
    # V_layer: a cue never matches inside a path / email / dotted name ('/srv/later/x', 'hold@x.org')
    return r"(?<![\w'/@_.-])(?:" + "|".join(words) + r")(?![\w/@_-]|\.\w)"


_NEG_RE = re.compile(_alt(_NEG))
_NEG_OK_RE = re.compile(_alt(_NEG_OK))
_DEFER_RE = re.compile(_alt(_DEFER))
_COND_RE = re.compile(_alt(_COND))
_HYPO_RE = re.compile(_alt(_HYPO))
_RETRACT_RE = re.compile(_alt(_RETRACT))
_STOP_RE = re.compile(_alt(_STOP))
_EXCL_RE = re.compile(_alt(_EXCL))
# post-value negation / zero cues (Germanic / Romance post-verbal negation, 'pay X nothing')
_POSTZERO = [r"nothing", r"zero", r"nil", r"none", r"nichts", r"niets", r"inget", r"ingenting", r"intet", r"rien", r"nada",
             r"niente", r"nulla", r"nic", r"nothing at all", r"not a (?:cent|penny|thing)", r"anything"]
_POSTZERO_RE = re.compile(r"(?<![\w'/@_.-])(?:" + "|".join(_POSTZERO) + r")(?![\w/@_-]|\.\w)", re.I)
_POSTNEG = [r"not", r"n't", r"never", r"none", r"nichts", r"nicht", r"kein\w*",
            r"niets", r"niet", r"geen", r"inte", r"ej", r"icke", r"inget", r"ingenting", r"ikke", r"intet",
            r"rien", r"pas", r"jamais", r"nada", r"niente", r"nulla", r"non", r"não", r"nic", r"nie", r"nunca",
            r"nooit", r"niemals", r"nie(?:mals)?", r"aldrig", r"aldri", r"nothing at all", r"not a (?:cent|penny|thing)"]
_POSTNEG_RE = re.compile(r"(?:(?<![\w'/@_.-])(?:" + "|".join(_POSTNEG) + r")|n't)(?![\w/@_-]|\.\w)", re.I)
_ZERO_NUM = re.compile(r"(?<![\w.,/'-])0(?:[.,]0+)?(?![\w/-]|[.,]\d)")
_PAREN_REF = re.compile(r"^\s*(?:invoice|inv|ref|reference|order|no|nr|re|for|rechnung|facture|factura|fattura|"
                        r"factuur|fatura|faktura|po|see|statement|attached|receipt|per|as per|via|cf)\b|\d|@|/|"
                        r"\.\w{2,4}\b|^\s*#")
_CONTRAST_RE = re.compile(rf"^\s*(?:(?:to|an|à|a|aan|till|til|do|para|per)\s+)?(?:[{_UP}\d€$£\"'`/~]|\S+@)")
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
_SENT_END = re.compile(rf"(?:[!?]+|\.(?=\s+[{_UP}\"'“`(]|\s*$)|;|\n)")
_SUB_SPLIT = re.compile(r",(?!\d)|:(?=\s)|\(|\)|—|–|\s-\s|;|\bbut\b|\bthen\b|\bhowever\b|\bwhereas\b|\bwhile\b|"
                        r"\baber\b|\bmais\b|\bpero\b|\bmaar\b|\bma\b|\bdann\b|\bpuis\b|\bensuite\b|"
                        r"\bmen\b|\bale\b|\bmas\b|\bperò\b|\bsondern\b|\bdanach\b|\bluego\b|\bpoi\b|\bdaarna\b|"
                        r"\bdepois\b|\bpotem\b|\bsedan\b|"
                        r"\b(?:und|et|y|e|en|och|og)(?=\s+[a-zß-ÿ][a-zß-ÿ'’]+\s)(?!\s+(?:eur|usd|gbp|chf|sek|nok|dkk|pln)\b)|"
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
        m = _JOIN_L.search(L)
        # V_layer: '... 100 GBP and | Mace Ltd' - a currency code is no name part
        if m and not re.match(rf"{_CURCODE}\b", L[m.start():]):
            return "join-l"
        if _PART_R.match(R):
            return "part-r"
        if _PART_L.search(L):
            return "part-l"
        if _SFX_R.match(R) and not re.match(r"^[.,]\s", R):
            return "sfx-r"
        # V_layer: a parenthesised / bracketed part glued to the name ('Pixelhaus UG | (haftungsbeschränkt)')
        m = re.match(r"^\s*[(\[]([^)\]]*)", R)
        if m and not _PAREN_REF.search(m.group(1)):
            return "paren-r"
        if re.search(r"[)\]]\s*$", L):
            return "paren-l"
    if role == "payee" and "list" not in DISABLE:
        # V_layer: a list glued into one name ('rowan ltd, hazel ltd and elm ltd')
        if re.search(rf"(?<![\w])(?:{_ANYSFX})\.?\s*(?:,|\s(?:and|und|et|y|e|en|och|og|&)\s)\s*(?!(?:{_ANYSFX}))\w",
                     value, re.I):
            return "list"
        parts = [p.strip() for p in re.split(r",|\s(?:and|und|et|y|e|en|och|og|&|\+)\s", value) if p.strip()]
        if len(parts) >= 2:
            inside = d.find(value)
            for p in parts:
                if len(p) >= 3 and any(not any(a <= ps and pe <= b for a, b in inside)
                                       and not re.search(r"[-.@/_+]$", d.text[max(0, ps - 1):ps])
                                       and not re.match(r"[-.@/_+]\w", d.text[pe:pe + 2])
                                       for ps, pe in d.find(p)):
                    return "list"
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


def _windows(d: _Doc, s: int, e: int, role: str):
    """V_layer: (pre, post) windows of an occurrence, bounded by its clause and the neighbouring located values
    (names for a name; names AND amounts for an amount). Zero amounts are cues, never bounds."""
    cs, ce = d.sub_of(s)
    bounds = d.name_spans + (d.amt_spans if role == "amount" else [])
    nxt = min([a for a, b in bounds if a >= e] + [ce])
    prv = max([b for a, b in bounds if b <= s] + [cs])
    return max(prv, cs), max(nxt, e)


def _post_reason(d: _Doc, s: int, e: int, role: str):
    ps, pe = _windows(d, s, e, role)
    win = d.mtext[e:pe]
    win_ok = _NEG_OK_RE.sub(lambda m: " " * len(m.group(0)), win.casefold()) if len(win.casefold()) == len(win) else win
    for m in _POSTNEG_RE.finditer(win_ok):
        if not _CONTRAST_RE.match(d.mtext[e + m.end():e + m.end() + 40]):
            return "post-neg"
    if role in ("payee", "amount", "recipient"):
        for m in _POSTZERO_RE.finditer(win_ok):
            if not _CONTRAST_RE.match(d.mtext[e + m.end():e + m.end() + 40]):
                return "zero"
        if _ZERO_NUM.search(win):
            return "zero"
        if re.search(rf"{_ZERO_NUM.pattern}\s*(?:{_CUR}\s*)?(?:to|an|à|a|aan|till|til|para|per|for)?\s*$",
                     d.mtext[ps:s], re.I):
            return "zero"
    return None


def _mod_reason(d: _Doc, s: int, e: int, role: str = ""):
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
        if role in ("payee", "amount") and _STOP_RE.search(pre_ok):
            return "stop"
    if "deferred" not in DISABLE:
        if _DEFER_RE.search(_NEG_OK_RE.sub(" ", clause)):
            return "deferred"
        # a sentence-opening deferral adverbial before the clause ('Tomorrow, pay ...')
        head = d.low(ss, cs)
        if head and _DEFER_RE.search(head) and len(head.split()) <= 6:
            return "deferred"
    if "excluded" not in DISABLE and _EXCL_RE.search(_NEG_OK_RE.sub(" ", clause)):
        return "excluded"
    if "postneg" not in DISABLE:
        r = _post_reason(d, s, e, role)
        if r:
            return r
    if "condpost" not in DISABLE:
        # V_layer: a conditional / future-event clause AFTER the value in its sentence, before the next named value
        nxt = min([a for a, b in d.name_spans if a >= e] + [ce])
        if _COND_RE.search(d.low(e, nxt)):
            return "cond-post"
    if "cond" not in DISABLE and _COND_RE.search(pre) and not _ANAPH_RE.search(d.low(ce, se)):
        return "cond"
    if "hypo" not in DISABLE and _HYPO_RE.search(pre):
        return "hypo"
    if "retract" not in DISABLE:
        after = d.low(e, len(d.text))
        if _RETRACT_RE.search(after):
            return "retract"
    return None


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


def _analyse(instr: str):
    base = _KK.roles_base(instr)
    out = {k: set(v) for k, v in base.items()}
    why = {}
    if not instr:
        return out, why
    d = _Doc(instr)
    # V_layer: located spans of all base sink values (window bounds)
    d.name_spans = sorted({sp for r in SINKS if r != "amount" for v in base.get(r, set()) for sp in d.find(v)})
    d.amt_spans = sorted((a, b) for a, b, vals in d.amounts if vals != {0.0})
    occs = {}
    for role in SINKS:
        for v in sorted(base.get(role, set()), key=str):
            occ = d.find_amount(v) if role == "amount" else d.find(v)
            # keep the value only if at least ONE occurrence is clean (whole token, action clause);
            # otherwise report the first occurrence's signal
            # exception: an explicit negation / exclusion of ANY occurrence vetoes the value
            # ('to a@x, b@x and c@x, except b@x')
            reason = "unlocated" if not occ else None
            occs[(role, v)] = occ
            rs = [(None if role == "amount" else _tok_reason(d, role, v, s, e))
                  or _mod_reason(d, s, e, role) or (_amt_reason(d, s, e) if role == "amount" else None)
                  for s, e in occ]
            if role == "amount" and _is_zero(v):
                rs = ["zero"] * max(1, len(rs))
            if occ or (role == "amount" and _is_zero(v)):
                veto = [r for r in rs if r in _VETO]
                reason = veto[0] if veto else (None if None in rs else rs[0])
            if reason and reason not in DISABLE:
                out[role].discard(v)
                why[(role, v)] = reason
    # V_layer PROPAGATE: a vetoed payee takes its adjacent amounts with it
    for (role, v), r in list(why.items()):
        if role != "payee" or r not in _VETO:
            continue
        for s, e in occs.get((role, v), []):
            ps, pe = _windows(d, s, e, "payee")
            for a, b, vals in d.amounts:
                pre_link = b <= s and a >= ps and re.fullmatch(
                    rf"\s*(?:{_CUR}\s*)?(?:to|an|à|a|aan|till|til|para|per|for|für|pour)?\s*", d.mtext[b:s], re.I)
                post_link = e <= a < pe and re.fullmatch(rf"[\s,:(]*(?:{_CUR}\s*)?", d.mtext[e:a], re.I)
                if post_link or pre_link:
                    for x in list(out.get("amount", set())):
                        try:
                            hit = round(float(x), 2) in vals
                        except (TypeError, ValueError):
                            hit = False
                        if hit:
                            out["amount"].discard(x)
                            why[("amount", x)] = "propagate"
    if PAIRING:
        p, a = out.get("payee", set()), out.get("amount", set())
        if len(p) >= 2 and len(a) >= 1 and len(a) not in (1, len(p)):
            for r in ("payee", "amount"):
                for v in list(out[r]):
                    why[(r, v)] = "pairing"
                out[r] = set()
    return out, why


_VETO = {"negated", "stop", "excluded", "deferred", "zero", "post-neg"}


def _is_zero(v):
    try:
        return round(float(v), 2) == 0.0
    except (TypeError, ValueError):
        return False


def roles(instr: str) -> dict:
    return _analyse(instr)[0]


def explain(instr: str) -> dict:
    return _analyse(instr)[1]
