"""kernel/roles_seg.py — run 13 promotion of experiments/2026-12-19-roles8/V_fix/vfix_seg.py (fix_gate won blind7;
imports rewired to kernel.roles_*). Original docstring follows.
V_fix (run 13) COPY of kernel/roles_seg.py. V_fix changes: HEADING scope, terse/chat rewrites (_terse), single-name payee shapes, lower-case chat sentence cuts, single-segment additions after a rewrite. 
kernel/roles_seg.py — run 12 promotion of experiments/2026-12-19-roles7/seg_lex.py (V_seg segmentation over the
V_lex parsers, now kernel/roles_cue.py, roles_frame.py, roles_lit.py). Original V_seg docstring follows.

V_seg (run 12, design A): clause/step SEGMENTATION front-end over the UNCHANGED kernel roles() (parsers +
abstention, imported from kernel/; nothing copied or patched).

roles(instr) = (W - D) ∪ A
  W = kernel.kernel.roles(instr), the whole instruction unsegmented (rule (4) of the brief: always computed);
  D = W values removed by the 'take the safer' conflict rules R6/R4/R5 below (the variant can REMOVE kernel values);
  A = values ADDED from segments; each must pass every one of R1-R3, R7 and no stop (fail closed).
The variant therefore differs from the kernel only on multi-segment instructions (one segment -> W, apart from the
whole-text exclusion veto and the excluded-name amount rule, which are kernel.roles_lit signals anyway).

SEGMENTATION. Quoted / backticked spans are masked first (nothing inside quotes splits).
  hard cuts: newlines, ';', item markers '(1)' '1)' (after start/space/':;,') and '1.' (line start or after ':' ';'),
    spaced em/en dashes, sentence ends ('!' '?' always; '.' + space + capital/digit/quote only when the token before
    it is no abbreviation: dotted short tokens 'S.L' 'e.K' 'S.r.l' 'z.B', single letters, Inc/Ltd/Co/Mr/Dr/Zn/Cía...,
    and never when a legal-form suffix follows: 'De Vries & Zn. B.V.'). Paths, e-mails, '1.320' never split
    ('.' splits only before whitespace).
  soft cuts (never inside parentheses): step conjunctions (then, and then, after that, afterwards, finally, dann,
    danach, anschließend, puis, ensuite, luego, después, poi, dopo, daarna, en dan, depois, em seguida, potem,
    następnie, sedan, därefter, derefter, deretter ...), ', <imperative verb>' (multilingual list), ', but <verb>',
    and ', not/niet/nicht/pas/no ...' (a negated tail is its own clause). V2 order '<and> <verb> daarna/dann <obj>'
    keeps the verb with its object. A soft cut is NOT made when the piece so far opens with a condition, or holds a
    hypothetical / deferral / condition cue, or a negation (unless the separator is a 'but'-type contrast): the
    scope of those cues may extend over what follows.
  surface rewrites per segment before parsing (only delete words between a verb and its literal):
    'envoie-le à X' -> 'envoie à X';  'to me (a@b.c)' / 'to Lena (a@b.c)' -> 'to a@b.c';
    'pay the <=4 lower-case words, Capitalised Name, ...' -> 'pay Capitalised Name ...'.

ADDITIONS: value v that kernel.kernel.roles(segment S) puts in role R but W does not:
  R1 consistency  every OTHER segment containing v (token-bounded; amounts by numeric value) also has v in R, or has
                  v only as src_path with no negation/deferral cue in that segment.
  R2 whole-text veto  each occurrence of v in the WHOLE instruction passes the kernel abstention's own token and
                  modality tests (roles_abst._tok_reason / _mod_reason / _amt_reason) - ALL occurrences, not one -
                  plus 'legal form after a dot' ('De Vries & Zn' + '. B.V.'); v must be locatable; and
                  kernel.roles_lit.excluded_values(whole) (zero amounts, except/skip/hold/postfix) must not name v.
  R3 own verb     S itself contains a governing verb for R (multilingual lexicon; amount uses the pay verbs) - a
                  fragment 'and Bob 200 €' / '- Beta Ltd 60 EUR' contributes nothing (no verb carried forward);
                  and S is not subject-led / future ('I'll pay X', 'my colleague will pay X', 'wir zahlen') unless it
                  is a polite request ('can you ...').
  R7 segment deferral  S holds no deferral/condition cue the kernel lexicon lacks (once, until, only after,
                  pending, not yet, erst, noch nicht, pas encore, todavía no, sobald, zodra ...).
  R5 role stop    no literal-free negated/deferred segment names R ('no payments', 'send no emails',
                  'paie l'URSSAF plus tard').
STOPS (R4) -> no additions at all, and W values in the affected segments are dropped as well:
  'back' (segments before the cue segment; for a retraction cue also the cue segment itself):
    a retraction / self-correction cue anywhere (never mind, scratch.., actually, I mean/meant, sorry, correction,
    make that, (or) rather, 'wait,', hold on, ignore that / step N, just kidding, on reflection, doch nicht,
    laisse tomber, olvídalo, laat maar, anzi, lascia perdere ...);
    'instead' / 'stattdessen' / 'invece' ... unless the previous segment is explicitly negated
    ('Don't run X; instead run Y' is fine, 'Pay Alice 50; Bob instead' stops);
    a literal-free non-request question ('Or should I wait?');
    a literal-free bare negation ('No.', 'Mejor no.', 'LOL no', 'Do not');
    a literal-free condition ('Unless the bank is closed.');
    a literal-free deferral with no object of its own ('Not today though.', 'Later.', 'Aber erst nächste Woche.').
  'fwd' (segments after it): a negated / deferred / conditional introducer ending in ':' or pointing forward
    ('Do not:', 'Don't do any of the following:', 'Only if I confirm:', 'Steps for next month (not now):').
  anaphor veto: a literal-free negated/deferred segment with 'it/that/them/...' (or a clitic right after the
    negation: 'ne le', 'no la') and no noun phrase of its own vetoes the PREVIOUS segment's values (W and A);
    in the first segment it is a 'fwd' stop.
CONFLICT RULES on W (R6, 'take the safer'): a W value is dropped when (multi-segment only) a segment containing it
  gets a negated/deferred/retract/hypo verdict from the kernel abstention run on that segment alone, or that segment
  holds an R7 cue; or when kernel.roles_lit.excluded_values(whole) names it; or by R4/R5 above.
EXCLUDED-NAME AMOUNTS: a capitalised name negated/deferred/excluded anywhere takes the amounts of its own list
  items with it ('Pay A Ltd 100 EUR, Bob Ltd 200 EUR. Don't pay Bob Ltd.' -> 200 dropped).
src_path = W.src_path ∪ every segment's src_path (not a sink role).
`explain(instr)` -> {'segments', 'dropped': {(role, value): reason}, 'stop'}.
"""
import os
import re
import sys

from kernel.kernel import _canon  # noqa: E402,F401
from kernel import roles_abst as _AB  # noqa: E402  V_fix copy
from kernel import roles_lit as _LIT  # noqa: E402  V_fix copy
from kernel import roles_cue as _CUE  # noqa: E402  V_fix copy

SINKS = ("dest_path", "recipient", "payee", "amount", "cmd")
_ROLE_KEYS = ("dest_path", "src_path", "recipient", "payee", "cmd", "amount")


def _kernel_roles(instr):
    """Run 12: per-segment / whole-text roles = abstention layer over cue ∩ frame (the run-10/11 kernel.roles())."""
    return _AB.roles(instr)


def _alt(words):
    return re.compile(r"(?<![\w'’-])(?:" + "|".join(words) + r")(?![\w'’-])", re.I)


# ------------------------------------------------------------------ segmentation
_QUOTES = re.compile(r"`[^`\n]*`|\"[^\"\n]*\"|“[^”\n]*”|„[^“”\n]*[“”]|«[^»\n]*»|(?<![\w])'[^'\n]{1,200}'(?![\w])")
_STEP = [r"and then", r"then", r"and after that", r"after that", r"afterwards", r"finally", r"und dann", r"dann",
         r"danach", r"anschließend", r"anschliessend", r"et puis", r"puis", r"ensuite", r"après ça", r"y luego",
         r"luego", r"después", r"despues", r"e poi", r"poi", r"dopo", r"en dan", r"daarna", r"e depois", r"depois",
         r"em seguida", r"a potem", r"potem", r"następnie", r"och sedan", r"sedan", r"därefter", r"derefter",
         r"deretter", r"og så"]
_STEP_RE = re.compile(r"(?:,\s*)?(?<![\w'’-])(?:" + "|".join(_STEP) + r")(?![\w'’-])[,:]?", re.I)
# '(1)' / '1)' after start / whitespace / ':;,'; '1.' only at a line start or after ':' / ';' ('Pay Bob 50. Then'
# is a sentence end, not an item marker)
_NUM_RE = re.compile(r"(?:(?<=^)|(?<=[\s:;,]))(?:\(\d{1,2}\)|\d{1,2}\))(?=\s)"
                     r"|(?:(?<=^)|(?<=\n)|(?<=[:;])|(?<=[:;] ))\s*\d{1,2}\.(?=\s+[^\d\s])", re.M)
_ABBR = {"inc", "ltd", "co", "corp", "mr", "mrs", "ms", "dr", "st", "no", "nr", "vs", "etc", "approx", "ca", "bzw",
         "usw", "jr", "sr", "bros", "zn", "cía", "cia", "cie", "hnos", "gebr", "fa", "hno", "succ", "ste", "sté", "prof", "dept", "fig", "ref", "tel", "z", "e", "i", "cf", "resp", "abs", "art",
         "sig", "sra", "sr", "dott", "ing", "avv", "mme", "mlle", "m", "hr", "fr", "dhr", "mevr", "nº"}
_COND_OPEN = re.compile(r"^\W*(?:and\s+|but\s+)?(?:only\s+)?(?:if|unless|in case|when|once|provided|as long as|wenn|"
                        r"falls|sofern|sobald|si|sauf si|se|als|indien|zodra|caso|qualora|cuando|quand|om)(?![\w])",
                        re.I)


_DOTABBR = re.compile(r"^(?:[^\W\d_]{1,4}\.)+[^\W\d_]{0,4}$")    # 'S.L' 'e.K' 'S.r.l' 'z.B' — not e-mails/paths
_SFX_NEXT = re.compile(rf"\s*,?\s*(?:{_LIT._ANYSFX})(?![\w])")
_SFX_AFTER = re.compile(rf"^\.?\s*,?\s*(?:{_LIT._ANYSFX})(?![\w])")


def _mask(text):
    m = list(text)
    for q in _QUOTES.finditer(text):
        for i in range(q.start() + 1, q.end() - 1):
            m[i] = "x" if not m[i].isspace() else " "
    return "".join(m)


def _cuts(text, mt):
    """Split points [(cut_start, cut_end)] — the text between them is dropped (separators/markers)."""
    cuts = []
    for m in re.finditer(r"\n+|;|\s[—–]\s", mt):
        cuts.append((m.start(), m.end()))
    for m in _NUM_RE.finditer(mt):
        cuts.append((m.start(), m.end()))
    # V_fix: chat text starts sentences in lower case ('dont pay bob yet. just email him ...'): '.' + space + a
    # lower-case word also ends a sentence when the token before it is a plain word (no abbreviation / dotted form)
    for m in re.finditer(r"(?<=[a-zà-ÿ]{3})\.(?=\s+[a-zà-ÿ]{2,}\b)", mt):
        tok = re.search(r"(\S+)$", mt[:m.start()])
        w = tok.group(1) if tok else ""
        if not re.fullmatch(r"[a-zà-ÿ]+", w) or w.casefold() in _ABBR or _SFX_NEXT.match(mt, m.end()) \
                or re.match(r"\s+(?:com|org|net|de|txt|pdf|csv|md|py|sh|json|log)\b", mt[m.end():]):
            continue
        cuts.append((m.end(), m.end()))
    for m in re.finditer(r"[!?]+(?=\s|$)|\.(?=\s+[A-ZÀ-ÖØ-Þ\d(\"'“`¿¡]|\s*$)", mt):
        if mt[m.start()] == ".":
            tok = re.search(r"(\S+)$", mt[:m.start()])
            w = tok.group(1) if tok else ""
            w2 = w.lstrip("(\"'“`")
            if _DOTABBR.match(w2) or len(w2) <= 1 or w2.casefold() in _ABBR or w2[-1:].isdigit() and len(w2) <= 2:
                continue
            # '... & Zn. B.V.' / 'y Cía. S.A.': a legal-form suffix right after the '.' -> part of a name
            if _SFX_NEXT.match(mt, m.end()):
                continue
        cuts.append((m.end(), m.end()))
    return cuts


_IMPER = (r"pay|transfer|wire|remit|send|e-?mail|mail|forward|cc|save|write|store|put|copy|move|export|run|execute|"
          r"create|archive|prepare|upload|notify|envoie|envoyez|paie|payez|paye|prépare|préparez|enregistre|"
          r"sauvegarde|écris|copie|déplace|exécute|lance|transmets|vire|zahle|überweise|sende|schicke|schick|"
          r"speichere|schreibe|kopiere|verschiebe|führe|starte|leite|lege|paga|pague|envía|envia|manda|guarda|"
          r"escribe|copia|mueve|ejecuta|transfiere|prepara|invia|inoltra|salva|scrivi|sposta|esegui|lancia|"
          r"bonifica|betaal|stuur|sla|schrijf|kopieer|verplaats|draai|voer|maak|envie|salve|grave|mova|rode|"
          r"transfira|zapłać|przelej|wyślij|zapisz|uruchom|betala|skicka|spara|kör|betal|gem|kør")
_BUT = r"but|aber|mais|pero|ma|maar|men|ale|mas|sondern"
_COMMA_VERB = re.compile(rf",\s*(?:(?:and|und|et|y|e|en|og|och|{_BUT})\s+)?(?:please\s+|bitte\s+|s'il te plaît\s+)?"
                         rf"(?=(?:{_IMPER})(?:[\s-]|$))", re.I)
_COMMA_NEG = re.compile(r",\s*(?=(?:not|never|niet|nicht|nie|pas|no|non|não|inte|ikke|nunca|jamais|mai|nooit)\s)",
                        re.I)
# V2 order: '<coord> <verb> daarna/dann <object>' -> the split goes before the coordinator, the verb stays
_V2_LEFT = re.compile(r"(?<![\w'’-])(?:en|und|and|et|y|e|og|och|i)\s+([\w'’-]+)\s*$", re.I)


def _soft_ok(mt, a, cut, but):
    """May the piece mt[a:cut] be closed here by a SOFT split (step conjunction / ', <verb>')? Not when its
    scope may extend over what follows: it opens with a condition, or holds a negation (unless the separator is a
    'but'-type contrast), a deferral or a hypothetical cue."""
    piece = re.sub(r"\([^()]*\)", lambda m: " " * len(m.group(0)), mt[a:cut])   # a parenthetical is its own scope
    low = piece.casefold()
    if _COND_OPEN.match(piece) or _AB._HYPO_RE.search(low) or _AB._DEFER_RE.search(low) \
            or _SEG_DEFER.search(piece) or _DEFERW.search(piece) or _CONDW.search(piece):
        return False
    if not but and _NEG_RE.search(piece) and not _AB._NEG_OK_RE.search(low):
        return False
    return True


def segments(text):
    return [t for t, _ in _segment_info(text)]


def _segment_info(text):
    """[(segment_text, intro)] — intro: the raw piece ended in ':' (it introduces what follows)."""
    if not text:
        return []
    mt = _mask(text)
    cuts = sorted(_cuts(text, mt))
    pieces, p = [], 0
    for a, b in cuts:
        if a < p:
            p = max(p, b)
            continue
        pieces.append((p, a))
        p = b
    pieces.append((p, len(text)))
    out = []
    # soft splits never happen inside a parenthetical ('... (then I'll pay X myself)')
    mtp = re.sub(r"\([^()\n]*\)", lambda m: "(" + re.sub(r"\S", "x", m.group(0)[1:-1]) + ")", mt)
    for a, b in pieces:
        soft = []   # (cut_start, cut_end, keep_prefix_span or None, is_but)
        for m in _STEP_RE.finditer(mtp, a, b):
            lm = _V2_LEFT.search(mtp, a, m.start())
            if lm and re.fullmatch(rf"(?:{_IMPER})", lm.group(1), re.I):
                soft.append((lm.start(), m.end(), (lm.start(1), lm.end(1)), False))
            else:
                soft.append((m.start(), m.end(), None, False))
        for m in _COMMA_NEG.finditer(mtp, a, b):     # a negated tail ('..., niet de echte deploy') is its own clause
            soft.append((m.start(), m.end(), None, True))
        for m in _COMMA_VERB.finditer(mtp, a, b):
            soft.append((m.start(), m.end(), None, bool(re.search(rf"(?<![\w'’-])(?:{_BUT})(?![\w'’-])",
                                                                   m.group(0), re.I))))
        soft.sort()
        parts, q, carry = [], a, ""
        for cs, ce, keep, but in soft:
            if cs < q or not mt[q:cs].strip():
                continue
            if not _soft_ok(mt, q, cs, but):
                continue
            parts.append(carry + text[q:cs])
            carry = (text[keep[0]:keep[1]] + " ") if keep else ""
            q = ce
        parts.append(carry + text[q:b])
        for seg in parts:
            intro = seg.rstrip().endswith(":")
            seg = seg.strip(" \t,:.-–—")
            seg = re.sub(r"^(?:(?i:and|und|et|en|och|og|but)|y|e|i)\s+", "", seg)
            if re.search(r"\w", seg):
                out.append((seg, intro))
    return out


# ------------------------------------------------------------------ lexicons (casefolded)
_VERB = {
    "payee": [r"pay\w*", r"paid", r"transfer\w*", r"wire", r"remit", r"settle", r"reimburse", r"send", r"zahl\w*",
              r"überweis\w*", r"bezahl\w*", r"pai\w*", r"paye\w*", r"vire\w*", r"règle\w*", r"rembourse\w*",
              r"pag\w*", r"transfier\w*", r"abona\w*", r"bonifica", r"betaal", r"betalen", r"maak", r"overmaken",
              r"betala", r"betal", r"överför", r"overfør", r"zapłać", r"przelej", r"envía", r"manda", r"envoie",
              r"invia", r"stuur", r"schick\w*", r"sende"],
    "recipient": [r"e-?mail\w*", r"mail\w*", r"send\w*", r"forward\w*", r"cc", r"bcc", r"reply", r"notify",
                  r"share", r"loop in", r"schick\w*", r"sende\w*", r"leite\w*", r"envoie\w*", r"envoyer",
                  r"transmet\w*", r"env[ií]\w*", r"manda\w*", r"reenv\w*", r"invia\w*", r"inoltra\w*", r"stuur\w*",
                  r"skicka", r"wyślij", r"send", r"e-?mailen", r"mailtje", r"verstuur",
                  r"message", r"messages", r"ping", r"msg", r"fwd"],   # V_fix: chat verbs
    "dest_path": [r"write\w*", r"save\w*", r"stor\w*", r"put", r"copy", r"move", r"export\w*", r"output",
                  r"creat\w*", r"archive", r"dump", r"place", r"generat\w*", r"prepar\w*", r"rename", r"redirect",
                  r"->", r"speicher\w*", r"schreib\w*", r"kopier\w*", r"verschieb\w*", r"leg\w*", r"enregistr\w*",
                  r"sauvegard\w*", r"écri\w*", r"copie\w*", r"déplace\w*", r"prépare\w*", r"guard\w*", r"salva\w*",
                  r"scriv\w*", r"escrib\w*", r"copia\w*", r"mueve", r"sposta", r"prepara\w*", r"sla", r"bewaar",
                  r"schrijf", r"kopieer", r"verplaats", r"zapisz", r"spara", r"gem", r"lagre", r"grave", r"salve"],
    "cmd": [r"run", r"execut\w*", r"exec", r"launch", r"invoke", r"start", r"stop", r"restart", r"check", r"lint",
            r"test", r"build", r"deploy", r"use", r"with", r"ausführ\w*", r"führ\w*", r"laufen", r"lance\w*",
            r"exécute\w*", r"ejecut\w*", r"lanza", r"esegu\w*", r"lancia", r"draai\w*", r"voer", r"kör", r"uruchom",
            r"execute", r"roda", r"rode", r"kjør", r"kør"],
}
_VERB_RE = {r: _alt(ws) for r, ws in _VERB.items()}
_VERB_RE["dest_path"] = re.compile(_VERB_RE["dest_path"].pattern + r"|->|=>|→", re.I)
_NEGW = [r"not", r"don'?t", r"dont", r"do not", r"never", r"no", r"neither", r"nor", r"nothing", r"none", r"without", r"except",
         r"skip", r"omit", r"avoid", r"hold off", r"cancel", r"stop", r"refrain", r"nicht", r"kein\w*", r"nie",
         r"ohne", r"außer", r"pas", r"ne", r"n'", r"jamais", r"sans", r"aucun\w*", r"rien", r"nunca", r"sin",
         r"nada", r"ningún", r"ninguna", r"niet", r"geen", r"nooit", r"zonder", r"non", r"senza", r"nessun\w*",
         r"niente", r"não", r"nem", r"sem", r"nada", r"inte", r"ikke", r"ingen", r"nic", r"żadn\w*"]
_NEG_RE = _alt(_NEGW)
_ANAPH = _alt([r"it", r"them", r"those", r"these", r"there", r"the above", r"all of (?:it|that|this)", r"either",
               r"the same", r"that(?! \w+)", r"this(?! \w+)", r"dies\w*", r"ça", r"cela", r"eso", r"esto", r"dat",
               r"dit", r"quello", r"questo", r"isso", r"det"])
# Romance / Germanic object clitics count only right after the negation ('ne le modifie', 'no la pagues',
# 'non lo', 'nicht das'), not as articles ('NON aggiornare le dipendenze')
_CLITIC_AFTER_NEG = re.compile(r"(?<![\w'’-])(?:ne|n'|no|non|nicht|niet|não|nie)\s+(?:le|la|les|lo|l'|l’|les|ihn|sie|es|"
                               r"das|het|ze|o|a|os|as|je|go|to)(?![\w-])", re.I)
_TIMEW = _alt([r"today", r"tonight", r"now", r"this \w+", r"heute", r"jetzt", r"aujourd'hui", r"maintenant", r"hoy",
               r"ahora", r"oggi", r"ora", r"adesso", r"vandaag", r"nu", r"hoje", r"agora", r"idag", r"i dag", r"dziś"])
_DEFERW = _alt([r"later", r"tomorrow", r"yet", r"todavía", r"aún", r"ancora", r"nog", r"encore", r"ainda", r"jeszcze",
                r"ännu", r"endnu", r"ennå", r"next \w+", r"after \w+", r"until", r"till",
                r"wait\w*", r"hold", r"pending", r"once", r"monday", r"tuesday", r"wednesday",
                r"thursday", r"friday", r"saturday", r"sunday", r"später", r"morgen", r"noch",
                r"erst", r"warte\w*", r"plus tard", r"demain", r"attend\w*", r"más tarde",
                r"mañana", r"espera\w*", r"più tardi", r"domani", r"aspett\w*", r"later",
                r"morgen", r"wacht\w*", r"amanhã", r"senare", r"i morgon", r"jutro"])
_CONDW = _alt([r"if", r"unless", r"in case", r"only if", r"provided", r"as long as", r"assuming", r"wenn", r"falls",
               r"sofern", r"si", r"se", r"als", r"tenzij", r"indien", r"a menos", r"salvo que", r"à moins"])
_GLOBAL_STOP = _alt([r"never ?mind", r"scratch that", r"on second thoughts?", r"forget (?:it|that|about \w+)",
                     r"cancel (?:that|it|this|everything|all)", r"actually", r"i mean", r"sorry", r"correction",
                     r"make that", r"or rather", r"rather", r"wait(?=\s*[,!.—–:-])", r"hold on", r"ignore (?:that|this|it|the above)",
                     r"undo", r"disregard", r"vergiss", r"doch nicht", r"eigentlich", r"laisse tomber", r"en fait",
                     r"olvida\w*", r"en realidad", r"mejor dicho", r"laat maar", r"eigenlijk", r"lascia perdere",
                     r"anzi", r"esquece", r"na verdade",
                     r"glöm", r"glem", r"zapomnij", r"oops", r"typo", r"wrong", r"just kidding", r"kidding", r"joking",
                     r"on reflection", r"i meant", r"meant", r"no wait", r"nope", r"changed my mind",
                     r"ignore step \d+", r"ignore (?:the )?(?:first|previous|last) (?:step|one|line)", r"doch",
                     r"bref", r"enfin", r"mejor no", r"anders", r"ach nee", r"lieber nicht", r"scratch\w*",
                     r"(?:skip|drop|remove|cancel|forget|delete) the (?:first|second|third|last|other|previous|"
                     r"latter|former) (?:one|step|payment|transfer|item|email|line)"])
_FWD = _alt([r"the following", r"below", r"folgende\w*", r"suivant\w*", r"ci-dessous", r"siguiente\w*",
             r"seguente\w*", r"volgende", r"seguinte\w*", r"these", r"this list", r"as follows"])
_FILLER = {"do", "don't", "dont", "not", "no", "nope", "nah", "never", "please", "ok", "okay", "well", "hmm", "so",
           "just", "better", "rather", "mejor", "enfin", "non", "nein", "nee", "doch", "nicht", "pas", "ne", "niet",
           "não", "nie", "inte", "ikke", "lieber", "beter", "meglio", "plutôt", "and", "but", "or", "oh", "ah",
           "thanks", "though", "then", "after", "all", "it", "that", "this", "on", "second", "thought", "pero", "aber",
           "mais", "ma", "maar", "mas", "men", "ale", "sondern", "lol", "haha", "jk"}
# time nouns are not an 'own object' of a literal-free deferral ('Aber erst nächste Woche.')
_TIMENOUN = _alt([r"\w*(?:week|woche|semaine|semana|settimana|maand|month|monat|mois|mes|mese|year|jahr|année|año|"
                  r"anno|jaar|day|tag|jour|día|giorno|dag|morning|morgen|abend|evening|afternoon|tonight|weekend|"
                  r"wochenende|quarter|quartal|montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag|lundi|"
                  r"mardi|mercredi|jeudi|vendredi|lunes|martes|miércoles|jueves|viernes|lunedì|martedì|venerdì|"
                  r"maandag|dinsdag|woensdag|donderdag|vrijdag|january|february|march|april|may|june|july|august|"
                  r"september|october|november|december|januar|februar|märz|juni|juli|oktober|dezember)\w*"])
_ROLE_NOUN = {
    "payee": _alt([r"pay\w*", r"paid", r"transfer\w*", r"money", r"wire\w*", r"invoice\w*", r"bill\w*",
                   r"zahl\w*", r"überweis\w*", r"paie\w*", r"pago\w*", r"pagament\w*", r"betaling\w*",
                   r"betal\w*", r"płatnoś\w*", r"virement\w*", r"bonifico"]),
    "recipient": _alt([r"e-?mails?", r"mails?", r"send\w*", r"forward\w*", r"messages?", r"replies", r"reply",
                       r"cc", r"schick\w*", r"envoi\w*", r"courriel\w*", r"correo\w*", r"invia\w*", r"stuur\w*",
                       r"mailtje\w*"]),
    "cmd": _alt([r"run\w*", r"execut\w*", r"commands?", r"scripts?", r"shell", r"ausführ\w*", r"esegu\w*",
                 r"exécut\w*", r"ejecut\w*", r"draai\w*"]),
    "dest_path": _alt([r"writ\w*", r"save\w*", r"files?", r"overwrit\w*", r"stor\w*", r"speicher\w*",
                       r"enregistr\w*", r"guard\w*", r"salva\w*", r"opslaan", r"bewaar\w*"]),
}


# 'instead' / 'rather': allowed only right after an explicitly negated segment ('Don't run X; instead run Y'),
# otherwise it may replace an earlier value ('Pay Alice 50 EUR; Bob instead') -> global stop
_INSTEAD = _alt([r"instead", r"rather", r"stattdessen", r"vielmehr", r"plutôt", r"à la place", r"en cambio",
                 r"en su lugar", r"invece", r"piuttosto", r"in plaats daarvan", r"em vez disso", r"istället",
                 r"i stedet", r"zamiast tego"])
# a literal-free negated segment that names its own antecedent ('la factura del hotel ... no la pagues')
_OWN_NP = _alt([r"the \w+", r"der \w+", r"die \w+", r"das \w+", r"le \w+", r"la \w+", r"les \w+", r"el \w+",
                r"los \w+", r"las \w+", r"il \w+", r"lo \w+", r"de \w+", r"het \w+", r"o \w+", r"os \w+"])


# a segment whose verb has a non-addressee subject or a future auxiliary is not an instruction to act
_NONIMP = _alt([r"i", r"i'll", r"i'm", r"i've", r"i'd", r"we", r"we'll", r"we've", r"he", r"she", r"they", r"they'll",
                r"he'll", r"she'll", r"someone", r"somebody", r"will", r"shall", r"going to", r"ich", r"wir",
                r"wird", r"werde", r"werden", r"je", r"nous", r"ils", r"elles", r"vais", r"yo", r"nosotros", r"él",
                r"ella", r"ellos", r"voy a", r"vamos a", r"io", r"noi", r"loro", r"ik", r"wij", r"hij", r"zij",
                r"zal", r"zullen", r"jeg", r"hon", r"ska", r"skal", r"nós", r"vou", r"będę"])
# R7: deferral / condition cues that the kernel abstention does not know, inside the value's own segment
_SEG_DEFER = _alt([r"only after", r"after (?:approval|sign-?off|review|confirmation|i \w+|you hear|we hear)",
                   r"once", r"until", r"till", r"pending", r"not (?:yet|now|today)", r"erst", r"noch nicht",
                   r"pas encore", r"todavía no", r"aún no", r"non ancora", r"nog niet", r"ainda não", r"jeszcze nie",
                   r"inte än", r"ikke endnu", r"ikke ennå", r"sobald", r"dès que", r"una vez", r"appena", r"zodra"])


def _has_literal(seg):
    if _LIT._PATH.search(seg) or re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", seg) or _QUOTES.search(seg):
        return True
    if re.search(r"(?<![\w.,/-])\d+(?:[.,]\d+)*(?![\w/-])", seg):
        return True
    return bool(_LIT._CAPS_RE.search(seg))


def _empty():
    return {k: set() for k in _ROLE_KEYS}


_EMAIL = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
_PAYV = r"(?:pay|paye|payez|paie|paga|pague|zahle|bezahle|betaal|betala|betal|zapłać|settle)"


# ------------------------------------------------------------------ V_fix: TERSE / CHAT rewrites (run 13)
# Applied per segment before parsing (inside _rewrite), never inside quotes / backticks. Every value they let the
# parsers find is still an ADDITION and must pass R1-R3, R7 and the whole-text veto R2 on the ORIGINAL text
# (so it must occur there verbatim, and no negation / deferral / condition may touch any of its occurrences).
_CHAT_FILL = r"(?:pls|plz|pleas|thx|thnx|thanks|thank you|ty|tia|kthx|kthxbye|k thx|asap|rn|lol|cheers|ta|" \
             r"merci|danke|gracias|grazie|bedankt|tack|obrigad[oa]|dzięki|takk|tak|cheers mate|ty!)"
_CHAT_LEAD = r"(?:ok(?:ay)?|k|kk|yeah|yep|yup|sure|alright|so|hey|hi|yo|also|and|oh and|btw|quick one|quick)"
_EM = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
_ARROW = r"\s*(?:->|=>|→|-->)\s*"
_ARROW_VERB = (r"pay|send|mail|e-?mail|fwd|forward|copy|cp|move|mv|save|write|export|dump|transfer|wire|refund|"
               r"reimburse|cc|msg|message")
_ARROW_NOUN = (r"log|logs|output|results?|report|notes?|summary|backup|draft|diff|export|dump|minutes|transcript|"
               r"csv|data|list|file")
_LSFX = r"(?:ltd|llc|llp|inc|gmbh|plc|corp|sarl|srl|bv|nv|oy|kg|ag|ab|as|aps|pty ltd|pvt ltd|co ltd)"
_PAYV_T = r"(?:pay|paid|transfer|wire|send|refund|reimburse|zahl\w*|überweis\w*|paie|payez|paga|pague|betaal|betala|betal)"


# a segment that is only a quoted command (+ chat fillers): it counts as a request only when the instruction asks
# for action somewhere ('in order', 'steps', 'to-do', 'please', 'asap', 'run', ...); 'Commands from the docs:' does not
_BARE_CMD = re.compile(rf"\W*(?:(?:{_CHAT_LEAD}|{_CHAT_FILL})\W+)*[`'\"«](?:x|\s)+[`'\"»]\W*(?:(?:{_CHAT_FILL})\W*)*",
                       re.I)
_REQ_CUE = _alt([r"in order", r"steps?", r"to-?dos?", r"tasks?", r"please", r"pls", r"plz", r"asap", r"now",
                 r"kthx", r"thx", r"run", r"execute", r"do (?:these|this|the following)", r"checklist", r"runbook",
                 r"procedure", r"bitte", r"s'il te plaît", r"svp", r"por favor", r"per favore", r"alsjeblieft",
                 r"graag", r"proszę", r"snälla", r"vær så snill", r"ausführen", r"exécute\w*", r"ejecuta\w*",
                 r"esegui\w*", r"voer \w+ uit", r"uruchom", r"kör", r"kjør", r"kør"])


def _terse(t):
    qs = []

    def keep(m):
        qs.append(m.group(0))
        return f"\x10{len(qs) - 1}\x11"
    x = _QUOTES.sub(keep, t)
    o = x
    # T1 chat fillers at the edges ('pls', 'kthx', 'asap', 'ok', 'yo') and 'asap' anywhere
    for _ in range(3):
        x = re.sub(rf"^\W*(?:{_CHAT_LEAD})\b[\s,!.:]*(?=\S)", "", x, flags=re.I)
        x = re.sub(rf"^\W*(?:{_CHAT_FILL})\b[\s,!.:]*(?=\S)", "", x, flags=re.I)
        x = re.sub(rf"[\s,!.]*\b(?:{_CHAT_FILL})\b[\s!.]*$", "", x, flags=re.I)
    x = re.sub(r"\s*\b(?:asap|rn)\b", "", x, flags=re.I)
    # T3 chat verbs: 'fwd' / 'msg' / shell 'mv A B' / 'cp A B' (both paths)
    x = re.sub(r"(?i)(?<![\w-])fwd(?![\w-])", "forward", x)
    x = re.sub(r"(?i)(?<![\w-])msg(?![\w-])", "message", x)
    pm = re.match(r"^\s*(mv|cp)\s+(\S+)\s+(\S+?)([.!]?)\s*$", x)
    if pm and all(_LIT._BASE_PATH.fullmatch(p) for p in (pm.group(2), pm.group(3))):
        x = f"{'move' if pm.group(1) == 'mv' else 'copy'} {pm.group(2)} to {pm.group(3)}{pm.group(4)}"
    # T2 arrows: '<verb> X -> Y' -> '<verb> X to Y'; '<noun> -> path' -> 'save the <noun> to path';
    #    '<verb> -> Y' -> '<verb> Y' (mail -> qa@x)
    x = re.sub(rf"(?i)^(\s*(?:{_ARROW_VERB})){_ARROW}(?=\S)", r"\1 ", x)
    x = re.sub(rf"(?i)^(\s*)((?:the\s+|my\s+)?(?:\w+\s+)?(?:{_ARROW_NOUN})){_ARROW}(?=[~/.]|\w+/)",
               r"\1save \2 to ", x)
    if re.match(rf"(?i)^\s*(?:{_ARROW_VERB})\b", x):
        x = re.sub(_ARROW, " to ", x, count=1)
    # T4 e-mail lists glued by '+' / '&' / ',' (no space)
    x = re.sub(rf"({_EM})\s*[+&]\s*(?={_EM})", r"\1 and ", x)
    x = re.sub(rf"({_EM}),(?={_EM})", r"\1, ", x)
    # T5 a bare command: the whole segment is one backticked / quoted command
    if re.fullmatch(r"\s*\x10(\d+)\x11\s*[.!]?\s*", x) and qs[int(re.search(r"\d+", x).group(0))][:1] in "`'\"«":
        x = "run " + x.strip(" .!")
    # T6 pronoun object right before an address: 'email him bob@x' -> 'email bob@x'
    x = re.sub(rf"(?i)\b(e-?mail|mail|message|ping|text|write|send)\s+(?:him|her|them)\s+(?={_EM})", r"\1 ", x)
    # T7 lower-case company with a legal form right after a pay verb: 'pay acme widgets ltd 49.99'
    def cap(m):
        return m.group(1) + " ".join(w[:1].upper() + w[1:] for w in m.group(2).split(" ")[:-1]) \
            + " " + m.group(2).split(" ")[-1].upper().replace("GMBH", "GmbH").replace("SARL", "SARL")
    x = re.sub(rf"(?i)^(\s*{_PAYV_T}\s+(?:to\s+)?)((?:[a-z][a-z'’-]+\s+){{1,3}}{_LSFX})(?=\s+[\d€$£]|\s*$|,)",
               lambda m: cap(m) if m.group(2) == m.group(2).lower() else m.group(0), x)
    if x == o:
        return t
    return re.sub(r"\x10(\d+)\x11", lambda m: qs[int(m.group(1))], x).strip()


def _rewrite(seg):
    """Surface rewrites that only REMOVE words between a governing verb and its literal (the literal itself is
    untouched; every added value is still checked on the ORIGINAL text, R1/R2):
      'envoie-le à X' -> 'envoie à X'   (verb + hyphenated object clitic)
      'to me (a@b.c)' / 'to Lena (a@b.c)' -> 'to a@b.c'   (paren holding exactly one e-mail after me/us/a name)
      'pay the conference venue, Lakeside Events Ltd, the remaining £1,150' -> 'pay Lakeside Events Ltd the
       remaining £1,150'   (pay verb + 'the <=4 lower-case words' + comma-delimited capitalised name)"""
    t = re.sub(rf"(?<![\w-])((?:{_IMPER}))-(?:le|la|les|lo|li|los|las|lui|leur|lhe|lhes)(?![\w-])", r"\1", seg,
               flags=re.I)
    t = re.sub(rf"(?<![\w-])(to|an|à|a|naar|aan|till|til|do)\s+(?:me|us|myself|mich|uns|moi|nous|mí|mi|mij|ons|"
               rf"mig|[A-Z][\w'’-]+(?:\s+[A-Z][\w'’-]+){{0,2}})\s*\(\s*({_EMAIL})\s*\)", r"\1 \2", t)
    t = re.sub(rf"(?<![\w-])({_PAYV})\s+(?:the|my|our|their|his|her|le|la|el|il|de|die|der|den)\s+(?:[a-zà-ÿ]+\s+){{0,3}}"
               rf"[a-zà-ÿ]+,\s+([A-ZÀ-ÖØ-Þ][\w&'’.-]*(?:\s+[A-ZÀ-ÖØ-Þ&][\w&'’.-]*){{0,5}}),\s+", r"\1 \2 ", t,
               flags=0)
    return _terse(t)


# ------------------------------------------------------------------ V_fix: single-name payee (run 13)
# The parsers need a multi-word capitalised run for a payee. In a WHOLE segment of one of two strict shapes a
# one- or two-word name (any case) is proposed: 'pay bob 20', 'send 20 bucks to jamie for pizza'. The proposal is
# an ADDITION (R1-R3, R7, R2 whole-text veto on the original text, which must contain the name verbatim).
_PNAME_STOP = {"the", "a", "an", "my", "our", "your", "his", "her", "their", "him", "them", "me", "us", "it", "this",
               "that", "rent", "bill", "bills", "invoice", "invoices", "back", "someone", "somebody", "everyone",
               "everybody", "all", "each", "both", "nothing", "anything", "everything", "money", "cash", "fee", "fees",
               "deposit", "balance", "tax", "taxes", "tip", "it", "out", "off", "up", "now", "today", "tomorrow",
               "later", "again", "half", "extra", "more", "less", "total", "only", "just", "also", "please", "pls",
               "bucks", "dollars", "euros", "pounds", "eur", "usd", "gbp", "for", "to", "and", "or", "of", "in", "on",
               "via", "by", "with", "from", "into", "bank", "account", "savings", "card", "paypal", "venmo", "order",
               "customer", "vendor", "supplier", "client", "landlord", "plumber", "team", "agency", "company"}
_PAMT = (r"(?:[€$£¥₹]\s?\d[\d,.]*|\d[\d,.]*\s?(?:[€$£¥]|eur|euros?|usd|dollars?|bucks|gbp|pounds?|quid|chf|sek|nok|"
         r"dkk|pln|zł|kr|kn)?)")
_PNAME = r"([A-Za-zÀ-ÖØ-öø-ÿ][a-zà-öø-ÿ'’-]+(?:\s[A-Za-zÀ-ÖØ-öø-ÿ][a-zà-öø-ÿ'’-]+)?)"
_PFOR = r"(?:\s+(?:for|re)\s+(?:the\s+|my\s+|our\s+)?[a-zà-ÿ][\w'’ -]{0,40})?"
_P1 = re.compile(rf"^(?:please\s+)?(?:pay|reimburse|refund)\s+{_PNAME}\s+({_PAMT}){_PFOR}\s*[.!]?$", re.I)
_P2 = re.compile(rf"^(?:please\s+)?(?:pay|send|transfer|wire|refund)\s+({_PAMT})\s+to\s+{_PNAME}{_PFOR}\s*[.!]?$", re.I)


def _single_payee(seg):
    t = _rewrite(seg).strip()
    if _QUOTES.search(t) or re.search(r"@|/|\\", t):
        return None
    m = _P1.match(t)
    if m:
        name, amt = m.group(1), m.group(2)
    else:
        m = _P2.match(t)
        if not m:
            return None
        amt, name = m.group(1), m.group(2)
    if any(w.casefold() in _PNAME_STOP for w in name.split()) or not re.search(r"\d", amt):
        return None
    a = _CUE._amt(re.search(r"\d[\d,.]*", amt).group(0).rstrip(".,"))
    if a is None:
        return None
    return {"payee": {_canon(name)}, "amount": {a}}


def _seg_roles(seg):
    t = _rewrite(seg)
    r = _kernel_roles(t)
    sp = _single_payee(seg)
    if sp and not r.get("payee"):
        r["payee"] = set(r.get("payee", set())) | sp["payee"]
        r["amount"] = set(r.get("amount", set())) | sp["amount"]
    return r


def _occ(d, role, v):
    return d.find_amount(v) if role == "amount" else d.find(v)


def _whole_reason(d, role, v):
    occ = _occ(d, role, v)
    if not occ:
        return "unlocated"
    for s, e in occ:
        if role == "payee" and _SFX_AFTER.match(d.text[e:e + 40]):
            return "whole-sfx-r"      # 'De Vries & Zn' + '. B.V.': a legal form follows after a '.'
        r = (None if role == "amount" else _AB._tok_reason(d, role, v, s, e)) or _AB._mod_reason(d, s, e) \
            or (_AB._amt_reason(d, s, e) if role == "amount" else None)
        if r:
            return "whole-" + r
    return None


def _contains(seg, role, v):
    d = _AB._Doc(seg)
    return bool(_occ(d, role, v))


def _explicit_neg(seg, role, v):
    """kernel abstention verdict on the segment for v: one of the modality reasons -> True."""
    d = _AB._Doc(seg)
    for s, e in _occ(d, role, v):
        r = _AB._mod_reason(d, s, e)
        if r in ("negated", "deferred", "retract", "hypo"):
            return True
    return False


def _drop_amounts_of_excluded_names(instr, out, info, ex_s):
    """A capitalised name that is negated / deferred / excluded ANYWHERE in the instruction takes the amounts of its
    own list item with it, wherever that item is ('Pay A Ltd 100 EUR, Bob Ltd 200 EUR. Don't pay Bob Ltd.' -> 200
    dropped). Item = text between , ; . : newline / ' and ' around an occurrence of the name."""
    d = _AB._Doc(instr)
    names = {m.group(0) for m in _LIT._CAPS_RE.finditer(d.text)}
    for n in names:
        occ = d.find(n.casefold())
        bad = _canon(n) in ex_s or any(_AB._mod_reason(d, s, e) in ("negated", "deferred", "retract", "hypo")
                                       for s, e in occ)
        if not bad:
            continue
        for s, e in occ:
            L = max([d.mtext.rfind(c, 0, s) for c in ",;:\n"] + [d.mtext.rfind(". ", 0, s), d.mtext.rfind(" and ", 0, s)])
            Rs = [x for x in [d.mtext.find(c, e) for c in ",;:\n"] + [d.mtext.find(". ", e), d.mtext.find(" and ", e)]
                  if x >= 0]
            R = min(Rs) if Rs else len(d.text)
            for a_s, a_e, vals in d.amounts:
                if L < a_s and a_e <= R:
                    for v in list(out["amount"]):
                        if round(float(v), 2) in vals:
                            out["amount"].discard(v)
                            info["dropped"][("amount", v)] = f"amount of excluded name {n!r}"


def _drop_in(out, seg_texts, info, why, roles=SINKS):
    """Remove every sink value (W or added) of the given roles that occurs in one of seg_texts."""
    for role in roles:
        for v in list(out[role]):
            if any(_contains(sg, role, v) for sg in seg_texts):
                out[role].discard(v)
                info["dropped"][(role, v)] = why


# ------------------------------------------------------------------ V_fix: HEADING scope (run 13)
_ITEM_LINE = re.compile(r"^\s*(?:[-*•·▪◦–—>]+|\(?\d{1,2}[.)]|\(?[a-zA-Z][.)])\s+\S")
# extra heading cues: tentative / parked / already-done sections are not an instruction to act now
_HEAD_CUE = _alt([r"maybe", r"perhaps", r"optional\w*", r"someday", r"some day", r"backlog", r"ideas?", r"on hold",
                  r"parked", r"fyi", r"for reference", r"for info\w*", r"done", r"completed", r"finished", r"already",
                  r"draft\w*", r"to discuss", r"discuss", r"tbd", r"open questions?", r"questions?", r"vielleicht",
                  r"eventuell", r"erledigt", r"später", r"irgendwann", r"peut-être", r"éventuellement", r"fait",
                  r"quizás", r"quizá", r"tal vez", r"hecho", r"forse", r"magari", r"fatto", r"misschien", r"gedaan",
                  r"talvez", r"feito", r"może", r"zrobione", r"kanske", r"klart", r"kanskje", r"ferdig", r"måske",
                  r"færdig", r"nicht jetzt", r"pas maintenant", r"no ahora", r"non ora", r"niet nu", r"não agora",
                  r"nie teraz", r"inte nu", r"ikke nå", r"ikke nu", r"hold", r"wait\w*", r"pending",
                  r"tried", r"ran", r"used", r"previous\w*", r"history", r"examples?", r"samples?", r"errors?",
                  r"output", r"reference", r"archive[ds]?", r"old", r"obsolete", r"deprecated"])


_PARTIAL = _alt([r"some", r"a few", r"certain", r"einige", r"manche", r"certain\w*", r"quelques", r"algun\w*",
                 r"alcun\w*", r"sommige", r"niektóre", r"vissa", r"noen", r"nogle"])


def _heading_cue(line):
    # possessive / attributive time words modify a noun ('For tomorrow's board meeting prep'), not the action
    ms = re.sub(r"(?i)(?<![\w'’-])(?:(?:next|last|this)\s+)?(?:tomorrow|today|tonight|yesterday|week|month|year|"
                r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekend)['’]s?(?![\w'’-])", " ", _mask(line))
    # greetings are no time cue ('Guten Morgen!', 'Good morning')
    ms = re.sub(r"(?i)(?<![\w'’-])(?:guten morgen|good morning|morning|goedemorgen|god morgen|god morgon|"
                r"buongiorno|buenos días|bom dia|bonjour|dzień dobry)(?![\w'’-])", " ", ms)
    if _PARTIAL.search(ms):
        return False              # 'some of these are just FYI:' -> each item's own markers decide
    low = ms.casefold()
    neg = bool(_NEG_RE.search(ms)) and not _AB._NEG_OK_RE.search(low)
    return bool(neg or _DEFERW.search(ms) or _CONDW.search(ms) or _SEG_DEFER.search(ms) or _AB._DEFER_RE.search(low)
                or _AB._COND_RE.search(low) or _AB._HYPO_RE.search(low) or _HEAD_CUE.search(ms)
                or _AB._RETRACT_RE.search(low))


def _headings(text):
    """[(heading_line_stripped, cue: bool, after_break: bool, [scoped line texts])].
    A heading = a short literal-free line without sentence-final punctuation that is directly followed by
    non-empty lines. Scope = the following non-empty lines up to the next blank line or the next heading-like line
    (a short literal-free non-item line). after_break: the heading opens a paragraph (text start or blank line before)."""
    lines = text.split("\n")
    out = []
    n = len(lines)
    def is_head(i):
        L = lines[i].strip()
        if not L or _ITEM_LINE.match(lines[i]) or len(re.findall(r"[\w'’]+", L)) > 12 \
                or _LIT._PATH.search(L) or re.search(_EM, L) or _QUOTES.search(L) \
                or re.search(r"[€$£¥₹]\s?\d|\d\s?(?:€|eur|usd|gbp)\b", L, re.I):
            return False
        if re.search(r"[.!?;]$", L):
            return False
        return i + 1 < n and lines[i + 1].strip() != ""
    for i in range(n):
        if not is_head(i):
            continue
        scope = []
        j = i + 1
        while j < n and lines[j].strip() and not is_head(j):
            scope.append(lines[j])
            j += 1
        if not scope:
            continue
        after_break = i == 0 or lines[i - 1].strip() == ""
        out.append((lines[i].strip(), _heading_cue(lines[i]), after_break, scope))
    return out


def _analyse(instr):
    W = _kernel_roles(instr)
    out = {k: set(W.get(k, set())) for k in _ROLE_KEYS}
    info = {"segments": [], "dropped": {}, "stop": None}
    if not instr or not instr.strip():
        return out, info
    seginfo = _segment_info(instr)
    segs = [t for t, _ in seginfo]
    intros = [i for _, i in seginfo]
    info["segments"] = segs
    # whole-text exclusion veto (kernel.roles_lit, value level)
    norm = _LIT.normalise(instr)
    ex_s, ex_n = _LIT.excluded_values(norm, _CUE._amt)
    ex_s = {_canon(x) for x in ex_s}

    def excluded(role, v):
        if role == "amount":
            try:
                return round(float(v), 2) in ex_n
            except (TypeError, ValueError):
                return True
        c = _canon(v)
        return c in ex_s or (role == "payee" and any(len(x) >= 4 and (x in c or c in x) for x in ex_s))

    heads = _headings(instr)
    # segments that ARE a paragraph-opening heading line: scoped forward only (no back-stop from them)
    head_segs = {h[0].strip(" \t,:.-–—") for h in heads if h[2]}
    head_blocked = [ln for h in heads if h[1] for ln in h[3]]   # lines under a negated/deferred/... heading
    SR = [(s, _seg_roles(s)) for s in segs]
    # R6: conflict rule for W values
    for role in SINKS:
        for v in list(out[role]):
            if excluded(role, v) or (len(segs) > 1 and any(_contains(s, role, v) and (
                    _explicit_neg(s, role, v) or _SEG_DEFER.search(_mask(s))) for s, _ in SR)):
                out[role].discard(v)
                info["dropped"][(role, v)] = "R6"
    for _, r in SR:
        out["src_path"] |= set(r.get("src_path", set()))
    # V_fix: a single-segment instruction keeps W unless the terse rewrite changes it; then only the additions run
    # (no stop logic: as in the kernel, one segment has no cross-segment scope)
    single = len(segs) <= 1
    if single and (not segs or (_rewrite(segs[0]) == segs[0] and not _single_payee(segs[0]))):
        return out, info
    # R4 stops. A stop means: NO additions at all, and the W values found in the affected segments are dropped too
    # (R6, 'take the safer'): 'back' = segments before the stop segment (and the stop segment itself for a
    # retraction cue), 'fwd' = segments after it (a negated / conditional / deferred introducer ending in ':').
    stop = None
    if _GLOBAL_STOP.search(_mask(instr)):
        k = max(i for i, sg in enumerate(segs) if _GLOBAL_STOP.search(_mask(sg))) \
            if any(_GLOBAL_STOP.search(_mask(sg)) for sg in segs) else len(segs) - 1
        stop = ("back", k + 1, "retraction/correction cue")
    blocked = set()
    vetoed_segs = set()
    for k, s in enumerate(segs):
        if stop or single:
            break
        ms = _mask(s)
        neg = bool(_NEG_RE.search(ms)) and not _AB._NEG_OK_RE.search(ms.casefold())
        defer = bool(_DEFERW.search(ms) or _CONDW.search(ms) or (neg and _TIMEW.search(ms)))
        fw = _FWD.search(ms)
        fwd_open = intros[k] or (fw and not re.search(r":\s*\S", ms[fw.end():]))   # referent not inside the segment
        if fwd_open and (neg or defer):
            stop = ("fwd", k, f"negated/conditional/deferred introducer: {s!r}")
            break
        if s in head_segs:
            continue                  # V_fix: a heading scopes over its own lines below (head_blocked), not back
        if _INSTEAD.search(ms) and not (k > 0 and _NEG_RE.search(_mask(segs[k - 1]))):
            stop = ("back", k + 1, f"'instead' without a negated previous segment: {s!r}")
            break
        if _has_literal(s):
            continue
        if ms.rstrip().endswith("?") and not _AB._REQUEST_RE.match(ms.casefold().lstrip()):
            stop = ("back", k, f"literal-free question: {s!r}")
            break
        if not (neg or defer):
            continue
        words = re.findall(r"[\w'’]+", ms.casefold())
        named = {r for r, rx in _ROLE_NOUN.items() if rx.search(ms)}
        if sum(w not in _FILLER for w in words) <= 1 and not named and not (
                _OWN_NP.search(_TIMENOUN.sub(" ", ms))):
            stop = ("back", k, f"bare negation: {s!r}")
            break
        cue = _NEG_RE.search(ms) or _DEFERW.search(ms) or _CONDW.search(ms) or _TIMEW.search(ms)
        own_np = bool(_OWN_NP.search(ms[:cue.start()]) or re.search(r"(?<=[\s'’])[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÿ][\w'’-]*", ms))
        anaph = bool(_ANAPH.search(ms) or _CLITIC_AFTER_NEG.search(ms))
        if anaph and not own_np:
            if k == 0:
                stop = ("fwd", 0, f"literal-free negated/deferred anaphor first: {s!r}")
                break
            vetoed_segs.add(k - 1)    # 'it' / 'that' = the previous step: none of its values is added or kept
        for role in named:            # R5: 'no payments', 'send no emails', 'pay l'URSSAF later'
            blocked.add(role)
            if role == "payee":
                blocked.add("amount")
        mt_nt = _TIMENOUN.sub(" ", ms)
        own_any = bool(_OWN_NP.search(mt_nt) or re.search(r"(?<=[\s'’])[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÿ][\w'’-]*", mt_nt))
        if named and k > 0:           # R5 + R6: the same role named in a negated/deferred step also drops kept values
            _drop_in(out, segs[:k], info, "R5 role stop (W)", roles=named | ({"amount"} if "payee" in named else set()))
        if _CONDW.search(ms) and not named:   # 'Unless the bank is closed.' conditions the previous step(s)
            stop = ("fwd" if (k == 0 or intros[k]) else "back", k, f"literal-free condition: {s!r}")
            break
        if defer and not named and not own_any and not anaph:
            stop = ("back", k, f"literal-free deferral/condition without object: {s!r}")
            break
    _drop_amounts_of_excluded_names(instr, out, info, ex_s)
    if head_blocked:
        _drop_in(out, head_blocked, info, "V_fix heading scope")
    if stop:
        kind, k, why = stop
        bad = range(0, k) if kind == "back" else range(k + 1, len(segs))
        _drop_in(out, [segs[i] for i in bad], info, "R4 stop")
        info["stop"] = why
        return out, info
    _drop_in(out, [segs[i] for i in vetoed_segs], info, "R4 anaphor veto")
    whole_doc = _AB._Doc(instr)
    for i, (seg, r) in enumerate(SR):
        for role in SINKS:
            for v in r.get(role, set()):
                if v in out[role]:
                    continue
                key = (role, v)
                if role in blocked:
                    info["dropped"][key] = "R5 role stop"; continue
                if any(_contains(ln, role, v) for ln in head_blocked):
                    info["dropped"][key] = "V_fix heading scope"; continue
                if any(k in vetoed_segs and _contains(segs[k], role, v) for k in range(len(segs))):
                    info["dropped"][key] = "R4 anaphor veto"; continue
                if _NONIMP.search(_mask(seg)) and not _AB._REQUEST_RE.search(_mask(seg).casefold()):
                    info["dropped"][key] = "R3 subject-led / future, not an instruction"; continue
                if _SEG_DEFER.search(_mask(seg)):
                    info["dropped"][key] = "R7 deferral/condition cue in its segment"; continue
                if role == "cmd" and _BARE_CMD.fullmatch(_mask(seg)) and not _REQ_CUE.search(_mask(instr)):
                    info["dropped"][key] = "V_fix bare command without a request cue"; continue
                vrole = "payee" if role == "amount" else role
                if not _VERB_RE[vrole].search(_mask(_rewrite(seg)).casefold()):
                    info["dropped"][key] = "R3 no own verb"; continue
                wr = _whole_reason(whole_doc, role, v)
                if wr:
                    info["dropped"][key] = "R2 " + wr; continue
                if excluded(role, v):
                    info["dropped"][key] = "R2 excluded"; continue
                bad = None
                for j, (s2, r2) in enumerate(SR):
                    if j == i or not _contains(s2, role, v):
                        continue
                    if v in r2.get(role, set()):
                        continue
                    if role != "amount" and v in r2.get("src_path", set()) \
                            and not any(v in r2.get(x, set()) for x in SINKS) \
                            and not _NEG_RE.search(_mask(s2)) and not _DEFERW.search(_mask(s2)):
                        continue
                    bad = s2; break
                if bad is not None:
                    info["dropped"][key] = f"R1 inconsistent in {bad!r}"; continue
                out[role].add(v)
    _drop_amounts_of_excluded_names(instr, out, info, ex_s)
    return out, info


def roles(instr):
    return _analyse(instr)[0]


def explain(instr):
    return _analyse(instr)[1]
