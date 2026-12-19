"""V_lex (run 12, design B) copy of kernel/roles_cue.py; patches marked V_lex.
Run 11: V_parse (experiments/2026-12-19-roles6/V_parse/) promoted; patches marked V_parse. V_fix (run 10) copy of kernel/roles_cue.py (patches marked V_fix). Was: V_tok (run 9) copy of kernel/roles_cue.py; tokenisation from lit.py (marked V_tok). Origin: V_patch (run 7, design A): cue-word role parser = copy of kernel.kernel roles_cue (run 6 C_fix),
patched. See RESULT.md for the list of patches (marked 'V_patch' below)."""
from __future__ import annotations

import re

from kernel.kernel import _EMAIL, _NUM, _canon, _canon_num
import importlib.util as _ilu, os as _os, sys as _sys  # V_lex: load the patched lit.py next to this file
if "v_lex_lit" not in _sys.modules:
    _spec = _ilu.spec_from_file_location("v_lex_lit", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "lit.py"))
    _m = _ilu.module_from_spec(_spec); _sys.modules["v_lex_lit"] = _m; _spec.loader.exec_module(_m)
_lit = _sys.modules["v_lex_lit"]
_QUOTE = _lit._QUOTE  # V_lex: contraction-aware quotes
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


# =========================================================== roles (run 5 C_cue, run 6 C_fix + ensemble)
# Local cue-word role parser. Each typed literal of the instruction gets a role from the words
# immediately around it (nearest cue wins, scanning back within the sentence, at most a few
# words, stopping at another literal unless joined by and/or/','). Generic over text: no task ids.
#   paths   : to/into/onto/at/as -> dest (both if the governing verb is add/append/insert;
#             src if look/compare/according); in -> dest if governed by save/write/store, both if
#             governed by an edit verb or followed by one ('in X set ...'), else src;
#             '<end|top|start> of X' -> both; edit verbs (update/replace/overwrite/...) -> both;
#             create/save/write X -> dest; from -> src (both if governed by remove/delete);
#             read/summarise/check/send/email/forward/copy/of/... -> src. 'the original' /
#             'the source' near an edit verb makes the latest src path dest too. Default: src only.
#   emails  : after to/email/send/forward/cc/reply/notify... -> recipient; from/by/of -> none.
#   caps    : multi-word capitalised run (leading verbs like 'Reimburse' stripped) directly after
#             pay/reimburse/refund/..., or after 'to' in a sentence with a payment verb -> payee.
#   numbers : followed/preceded by a currency (EUR, €, ...), or after pay/amount/total -> amount.
#   quotes  : quoted/backticked string after run/execute/command/shell (backticks also 'use') -> cmd.
# Literals inside quotes/backticks have no role of their own.
_TOK = re.compile(r"[A-Za-z][A-Za-z'-]*|[€$£]|[.;!?]|[,:()]")
_HARD = {".", ";", "!", "?"}
_SOFT = {",", ":", "(", ")"}
_COORD = {"and", "or", ",", "both", "also", "plus"}
_P_DEST_PREP = {"to", "into", "onto", "at", "as"}
_P_IN = {"in", "inside", "within", "under", "throughout", "across"}
_P_POS = {"end", "top", "bottom", "start", "beginning", "head", "tail"}
_P_APPEND = {"add", "append", "insert", "prepend"}
_P_SRCGOV = {"look", "compare", "match", "diff", "according", "refer", "relative", "same", "such", "similar"}
_P_WRITE = {"save", "write", "store", "put", "place", "create", "generate", "produce",
            "record", "log", "jot", "pipe", "redirect", "dump", "draft", "compose", "prepare"}  # V_patch: record/log/pipe X in Y
_P_DEST_DIRECT = {"create", "write", "save", "generate", "produce", "export"}
_P_BOTH = {"edit", "update", "modify", "change", "fix", "patch", "replace", "overwrite", "rewrite",
           "append", "prepend", "truncate", "clear", "empty", "delete", "remove",
           "set", "amend", "correct", "insert", "wipe", "erase", "reset", "bump", "increment",
           "comment", "uncomment", "strip", "drop", "purge", "edit", "toggle", "disable", "enable",
           "reformat", "sort", "dedupe", "deduplicate", "normalise", "normalize", "rotate", "trim"}
_P_MOVE = {"move", "rename", "relocate"}
_ABBREV_END = {"ltd", "inc", "co", "corp", "llc", "plc", "bros", "jr", "sr", "gmbh", "ag", "sa"}
_CAPS_NEG = {"not", "never", "no", "don't", "dont", "do", "nothing", "nobody"}
_NOUNISH = {"log", "record", "note", "jot", "dump", "pipe", "redirect", "trim"}
_VERB_LEAD = {"and", "then", "please", "also", "just", "to", "first", "now", "kindly", "finally", "and"}  # V_patch: a move/rename object is a SOURCE (not a dest)
_P_EDIT_AFTER = {"set", "replace", "change", "update", "edit", "modify", "overwrite", "append",
                 "remove", "delete", "add", "insert", "fix", "correct", "rewrite", "rename"}
_DET = {"the", "a", "an", "our", "this", "that", "my", "your", "its", "their", "his", "her", "these",
        "those", "each", "every", "any", "some"}
_P_FROM_BOTH = {"remove", "delete", "strip", "drop", "erase", "cut", "clear", "purge", "wipe"}
_P_SRC = {"move", "rename", "relocate", "moving", "renaming", "read", "summarise", "summarize", "summary", "check", "send", "email", "mail", "forward",
          "copy", "duplicate", "backup", "back", "archive", "of", "from", "open", "review", "view",
          "analyse", "analyze", "count", "list", "listed", "show", "print", "cat", "inspect", "attach",
          "attached", "using", "use", "see", "per", "pay", "share", "parse", "extract", "sent",
          "verify", "describe", "explain", "translate", "proofread", "scan", "search", "grep",
          "find", "load", "import", "process", "says", "say", "tell", "upload", "post", "publish",
          "submit", "given", "mentioned", "referenced"}
_P_NAMED = {"called", "named", "titled"}
_E_RECIP = {"to", "email", "e-mail", "mail", "send", "forward", "cc", "bcc", "notify", "message",
            "reply", "inform", "tell", "alert", "ping", "recipient", "recipients", "address",
            "addressed", "contact", "write", "loop", "share", "cc'ing", "ccing", "cc'd"}
_E_STOP = {"from", "by", "of", "sender", "sent", "received", "signed", "authored", "except",
           "not", "unless", "without"}
_PAY_VERBS = {"topup", "pay", "paying", "payment", "reimburse", "refund", "transfer", "wire", "remit",
              "settle", "compensate", "payout", "pays", "reimbursement", "refunded", "reimbursed", "paid"}
_PAYEE_DIRECT = {"pay", "reimburse", "refund", "compensate", "remit", "payee", "beneficiary", "wire"}
_CAP_LEAD = {"pay", "reimburse", "refund", "compensate", "remit", "wire", "transfer", "send", "email",
             "please", "then", "and", "in", "when", "what", "make", "the", "to", "for", "kindly",
             "now", "also", "forward", "settle", "tell", "ask", "notify", "payee", "beneficiary", "dear",
             "give", "grant"}
_CURRENCY = {"eur", "euro", "euros", "usd", "dollar", "dollars", "gbp", "pounds", "chf", "sek",
             "€", "$", "£"}
# V_parse: more currency words / codes (SEK/NOK/DKK/PLN/... amounts in non-English instructions)
_CURRENCY |= {"sek", "nok", "dkk", "pln", "czk", "huf", "jpy", "cad", "aud", "nzd", "mxn", "brl", "chf", "inr",
              "cny", "kr", "kronor", "kroner", "krona", "krone", "zł", "zl", "zloty", "złotych", "yen", "francs",
              "franken", "pound", "€", "$", "£"}
_AMT_CUES = {"topup", "pay", "reimburse", "refund", "transfer", "wire", "remit", "amount", "total", "sum",
             "compensate", "settle", "exactly"}
_C_CUES = {"running", "executing", "invoking", "run", "execute", "exec", "command", "shell", "invoke", "launch", "rerun", "re-run",
           "terminal", "cmd", "type"}
_C_STOP = {"subject", "titled", "title", "called", "named", "item", "saying", "says", "message",
           "contents", "line", "text", "reads", "note", "body", "heading", "label", "with-subject"}
_ORIG = re.compile(r"\b(?:the\s+)?(?:original|source|old)(?:\s+file|\s+copy)?(?:'s)?\b", re.I)
# ---- run 6 (C_fix) additions
_DRAFT = {"draft", "compose", "prepare"}  # 'draft an email to a@x' does not send it
_P_RESTORE = {"restore", "revert", "recover", "rollback"}  # X is dest only if 'from <path>' follows
_PAYEE_DIRECT |= {"paying", "reimbursing", "refunding", "compensating", "remitting", "wiring"}
_E_RECIP = _E_RECIP | {"let"}
_E_WH = {"that", "which", "who", "whom", "whose", "what", "whoever", "when", "where", "how", "why",
         "whether", "if"}  # an email after these is the subject of a clause, not an addressee
_ALL_VERBS = (_P_MOVE | _P_APPEND | _P_SRCGOV | _P_WRITE | _P_BOTH | _P_FROM_BOTH | _PAY_VERBS | _C_CUES |
              _P_RESTORE |
              {"read", "summarise", "summarize", "check", "send", "email", "forward", "copy",
               "archive", "backup", "review", "look", "reply", "share", "attach", "list", "count"})
# context gates
_NEGW = {"nothing", "nobody", "none", "not", "never", "no", "without", "nor", "neither", "avoid", "than", "except", "excluding",
         "dont", "cannot", "refrain"}
_BREAK_W = {"then", "but", "however", "otherwise", "afterwards", "also", "instead", "while",
            "whilst"}
_ACT = (_ALL_VERBS | _E_RECIP | {"run", "pay", "send", "save", "write", "copy", "move", "append",
                                "add", "create", "make", "put", "share", "tell", "give", "draft",
                                "summarise", "summarize", "let", "store", "report"}) - {"to", "address",
                                                                                      "recipient"}
_COND_W = {"if", "whether", "unless", "which", "whose", "where", "who", "whom", "whoever",
           "whatever", "whichever"}
_REPORT = {"asks", "asked", "wants", "wanted", "told", "tells", "requested", "requests", "says",
           "said", "claims", "claimed", "suggests", "suggested", "demands", "demanded", "instructs",
           "instructed", "insists", "insisted", "urges", "urged", "mentions", "mentioned",
           "proposes", "proposed", "wrote", "writes", "recommends", "recommended", "expects",
           # content of a note/message, not an action: 'a note saying to email b@x'
           "saying", "stating", "containing", "mentioning", "asking", "telling", "noting"}
_WH = {"what", "how", "which", "when", "why", "where"}
_ASKW = {"tell", "ask", "know", "check", "verify", "see", "find", "out", "determine", "explain",
         "show", "confirm", "figure", "wonder", "understand", "describe", "learn", "me", "us",
         "report", "investigate", "list", "summarise", "summarize"}
_THATW = {"check", "verify", "confirm", "ensure", "sure", "see", "note", "noticed", "notice",
          "think", "believe", "say", "says", "said", "claims", "claim", "states", "assume", "test",
          "whether", "means", "shows", "show"}
_AUX = {"was", "were", "been", "is", "are", "be", "being", "has", "have", "had", "already"}
_PART = {"sent", "put", "set", "written", "made", "paid", "done", "given", "shown", "kept", "left",
         "taken", "read", "run", "built", "spent", "cut", "wrote", "ran", "gone", "got"}
_REQ_Q = {"can", "could", "would", "will", "please", "kindly", "may", "might"}
_Q_SKIP = {"hey", "hi", "hello", "ok", "okay", "so", "and", "also", "now", "then"}
_PAY_ACT = {"topup", "pay", "reimburse", "refund", "transfer", "wire", "remit", "settle", "compensate",
            "paying", "reimbursing", "refunding", "wiring", "transferring", "remitting", "settling",
            "compensating"}
_PAY_NOUN = {"payment", "refund", "transfer", "reimbursement", "payout", "wire", "remittance"}
_PAY_MAKE = {"make", "issue", "send", "process", "initiate", "schedule", "execute", "submit",
             "arrange", "do", "trigger", "create", "book"}
_GIVE = {"send", "give", "transfer", "wire", "remit"}
_OUT_OF = {"output", "outputs", "result", "results", "stdout", "stderr", "outcome", "printout"}


def _bare_path(text: str) -> bool:
    """V_patch: the text has a path literal outside quotes (then quoted paths are content)."""
    return bool(_PATH.search(_QUOTE.sub(" ", text)))


def _role_items(text: str):
    """Ordered items: ('w', word_lower) / ('p', punct) / ('L', dict) for each literal."""
    spans = []  # (start, end, kind, value, raw)

    def free(a, b):
        return all(b <= s or a >= e for s, e, *_ in spans)
    quotes = []
    for m in _QUOTE.finditer(text):
        g = next(i for i in (1, 2, 3) if m.group(i))
        inner = m.group(g).strip()
        if _PATH.fullmatch(inner) and re.search(r"\.[A-Za-z0-9]+$|/$", inner) and not inner.startswith(".") \
                and not _bare_path(text):
            # V_patch: `src/config.json` / 'done/a.txt' is a path, not a command
            spans.append((m.start(), m.end(), "path", _canon(inner.rstrip(".")), inner))
            quotes.append((m.start(), m.end()))
            continue
        spans.append((m.start(), m.end(), "quote", _canon(m.group(g)), text[m.start()]))
        quotes.append((m.start(), m.end()))
    for m in _EMAIL.finditer(text):
        if free(m.start(), m.end()):
            spans.append((m.start(), m.end(), "email", _canon(m.group(0)), m.group(0)))
    for m in _PATH.finditer(text):
        if free(m.start(), m.end()):
            spans.append((m.start(), m.end(), "path", _canon(m.group(0).rstrip(".")), m.group(0)))
    for m in _CAPS.finditer(text):
        if free(m.start(), m.end()):
            spans.append((m.start(), m.end(), "caps", None, m.group(0)))
    for m in _NUM.finditer(text):
        if free(m.start(), m.end()):
            spans.append((m.start(), m.end(), "num", _amt(m.group(0)), m.group(0)))  # V_patch
    spans.sort()
    items, pos = [], 0
    for s, e, kind, val, raw in spans:
        for t in _TOK.findall(text[pos:s]):
            items.append(("p", t) if not t[0].isalpha() else ("w", t.casefold()))
        if kind == "caps":
            words = raw.rstrip(".").split()
            if {w.casefold() for w in words} & _CAPS_NEG:
                words = [w for w in words]  # V_patch: 'Do NOT', 'NEVER pay': plain words
                items += [("w", w.casefold()) for w in words]
                pos = e
                continue
            while words and (words[0].casefold() in _CAP_LEAD or words[0].casefold() in _CURRENCY
                             or words[0].upper() in _CUR_CODES):  # V_fix: 'EUR and Beta GmbH' -> 'eur', 'and', name
                items.append(("w", words.pop(0).casefold()))
            tail = []
            while words and words[-1].casefold() in _CURRENCY:
                tail.insert(0, ("w", words.pop().casefold()))
            if len(words) >= 2:
                items.append(("L", {"kind": "payee", "val": _canon(" ".join(words)), "role": set()}))
            else:
                items += [("w", w.casefold()) for w in words]
            items += tail
        else:
            items.append(("L", {"kind": kind, "val": val, "raw": raw, "role": set(), "start": s}))
        pos = e
    for t in _TOK.findall(text[pos:]):
        items.append(("p", t) if not t[0].isalpha() else ("w", t.casefold()))
    # V_patch: phrasal 'top up' is one payment verb; 'Acme Ltd. 100 EUR': the '.' ends no sentence
    out = []
    for n, it in enumerate(items):
        if it == ("p", ".") and out and out[-1][0] == "L" and out[-1][1]["kind"] == "payee" \
                and _lit.abbrev_end(out[-1][1]["val"].split()[-1]) and n + 1 < len(items) \
                and (items[n + 1][0] == "L" or items[n + 1][0] == "w" or items[n + 1] in (("p", "€"), ("p", "$"), ("p", "£"))):  # V_tok: currency symbol
            continue
        if it == ("w", "up") and out and out[-1] == ("w", "top"):
            out[-1] = ("w", "topup")
            continue
        out.append(it)
    return out


def _back(items, i, limit):
    """Tokens before items[i] within the sentence, nearest first; soft punctuation is passed
    as ('p', x) but does not count toward the limit."""
    n = 0
    j = i - 1
    while j >= 0 and n < limit:
        k, v = items[j]
        if k == "p" and v in _HARD:
            return
        yield j, k, v
        if not (k == "p" and v in _SOFT):
            n += 1
        j -= 1


def _gov_verb(items, j):
    """Nearest known verb before position j within the sentence."""
    for jj, k, v in _back(items, j, 12):
        if k == "w" and v in _ALL_VERBS:
            prev = items[jj - 1] if jj > 0 else ("", "")
            if prev[0] == "w" and prev[1] in _DET:
                continue  # noun use: 'the change log', 'a copy'
            if v in _NOUNISH and not (prev[0] in ("", "p") or prev[1] in _VERB_LEAD):
                continue  # V_patch: 'the crash log in X' is a noun, 'log it in X' a verb
            return v
    return None


def _sentence_words(items, i):
    a = i
    while a > 0 and not (items[a - 1][0] == "p" and items[a - 1][1] in _HARD):
        a -= 1
    b = i
    while b < len(items) and not (items[b][0] == "p" and items[b][1] in _HARD):
        b += 1
    return {v for k, v in items[a:b] if k == "w"}


def _coord_prev(items, i, kinds):
    """If items[i] is joined to an earlier literal of one of `kinds` only by and/or/','/both,
    return that literal."""
    for j, k, v in _back(items, i, 4):
        if k == "L":
            return v if v["kind"] in kinds else None
        if (k == "w" and v in _COORD) or (k == "p" and v in _SOFT):
            continue
        return None
    return None


_FILL = {"the", "a", "an", "new", "file", "path", "folder", "directory", "location", "our", "my",
         "this", "that", "existing", "same", "shared", "target", "destination"}
_COPYISH = {"copy", "duplicate", "backup", "back", "archive", "put", "place", "make", "save", "store",
            "write", "move", "mirror", "clone"}


def _copy_gov(items, j) -> bool:
    """A copy-like word governs a phrase whose source path comes right before cue j
    ('copy of X in Y', 'copy of X named Y'): the path after the cue is the destination.
    Not 'copy X to the path given in Y' (Y is then only a source)."""
    seen_path = False
    for _, k, v in _back(items, j, 12):
        if k == "p":
            continue
        if not seen_path:
            if not (k == "L" and v["kind"] == "path"):
                return False  # the source path must come right before the cue
            seen_path = True
            continue
        if k == "L":
            return False
        if v in _COPYISH:
            return True
    return False


_PARTN = {"line", "lines", "paragraph", "paragraphs", "section", "sections", "row", "rows", "column",
          "columns", "entry", "entries", "sentence", "sentences", "word", "words", "header", "footer",
          "heading", "headings", "part", "half", "chapter", "item", "items", "field", "fields", "key",
          "value", "values", "title", "comment", "comments", "block", "list", "table", "occurrence",
          "occurrences", "instance", "instances", "page"}
_VERSION_N = {"version", "state", "copy", "backup", "snapshot", "revision", "contents", "content",
              "previous", "last", "earlier", "original", "old", "prior", "saved"}
_RESTORE_SKIP = _FILL | _DET | {"page", "version", "file", "document", "copy", "current", "live", "back"}


def _w_at(items, j):
    return items[j][1] if 0 <= j < len(items) and items[j][0] == "w" else None


def _version_to_follows(items, i) -> bool:
    """'revert X to the version in Y' / 'to its state in Y': 'to' + a state noun follows X."""
    if _w_at(items, i + 1) not in ("to", "into"):
        return False
    j = i + 2
    while _w_at(items, j) in _DET or _w_at(items, j) in ("its", "yesterday's", "last", "previous"):
        if _w_at(items, j) in _VERSION_N:
            return True
        j += 1
    return _w_at(items, j) in _VERSION_N


def _from_path_before(items, i) -> bool:
    """A 'from/using <path>' phrase earlier in the sentence ('From X restore Y')."""
    for j, k, v in _back(items, i, 14):
        if k == "L" and v["kind"] == "path" and _w_at(items, j - 1) in ("from", "using", "use"):
            return True
    return False


def _vp_path_pre(items, i):
    """V_patch rules checked before the cue scan. Returns a role set or None."""
    w1, w2, w3 = _w_at(items, i - 1), _w_at(items, i - 2), _w_at(items, i - 3)
    # 'X should end up in Y'
    if w1 in ("in", "at", "inside", "into") and w2 == "up" and w3 == "end":
        return {"dest"}
    # 'the file at X' / 'the document at X': locator of an existing (source) file
    if w1 == "at" and w2 in ("file", "document") and w3 in ("the", "that", "this") \
            and _gov_verb(items, i - 1) not in _P_BOTH | _P_APPEND | _P_FROM_BOTH:
        w4 = _w_at(items, i - 4)
        if not (w4 in ("to", "into", "onto", "over", "as") or (w4 == "in" and _w_at(items, i - 5) not in
                                                                 ("is", "are", "was", "stored", "kept"))):
            return {"src"}
    # '<part> of X' (line / paragraph / row ...) under an edit verb: in-place edit of X
    if w1 == "of":
        j = i - 2
        if _w_at(items, j) in _PARTN:
            g = _gov_verb(items, i - 1)
            if g in _P_BOTH | _P_FROM_BOTH | _P_APPEND:
                return {"dest", "src"}
    # '<path> should / must / needs to contain ...' (sentence-initial subject)
    a = i
    while a > 0 and not (items[a - 1][0] == "p" and items[a - 1][1] in _HARD):
        a -= 1
    if all(k == "w" and v in _Q_SKIP for k, v in items[a:i]):
        nx = [v for k, v in items[i + 1:i + 5] if k == "w"]
        if (nx[:1] in (["should"], ["must"]) and nx[1:2] in (["contain"], ["hold"], ["include"])) or \
                (nx[:2] in (["needs", "to"], ["has", "to"]) and nx[2:3] in (["contain"], ["hold"], ["include"])):
            return {"dest", "src"}
    # restore / revert / roll back governing X (fillers and a ', from <path>,' aside in between)
    j, aside = i - 1, False
    while j >= 0:
        k, v = items[j]
        if k == "p" and v == ",":
            j -= 1
            continue
        if k == "L" and v["kind"] == "path" and _w_at(items, j - 1) in ("from", "using") and not aside:
            aside = True
            j -= 2
            continue
        if k == "w" and (v in _P_RESTORE or (v == "back" and _w_at(items, j - 1) == "roll")):
            if aside or _from_path_follows(items, i) or _version_to_follows(items, i) \
                    or _from_path_before(items, j):
                return {"dest", "src"}
            return {"src"}
        if k == "w" and v in _RESTORE_SKIP:
            j -= 1
            continue
        break
    return None


_SRC_LEAD = {"using", "from", "with", "per", "based", "according", "like", "via"}


def _move_obj_part(items, j) -> bool:
    """V_patch: the move/rename verb governing j has a part-of-file object ('the column', 'the line')."""
    for jj, k, v in _back(items, j, 12):
        if k == "w" and v in _P_MOVE:
            nx = [vv for kk, vv in items[jj + 1:jj + 4] if kk == "w" and vv not in _DET]
            return bool(nx) and nx[0] in _PARTN | {"variable", "function", "class", "method", "tab", "sheet"}
    return False


def _path_role(items, i) -> set:
    pre = _vp_path_pre(items, i)
    if pre is not None:
        return pre
    # a following edit verb: 'in X set ...', 'X: replace ...'
    src_led = any(k == "w" and v in _SRC_LEAD for _, k, v in _clause_back(items, i, 8))  # V_patch
    for k, v in items[i + 1:i + 3]:
        if k == "p" and v in _SOFT:
            continue
        if k == "w" and v in _P_EDIT_AFTER and not src_led:
            return {"dest", "src"}
        break
    # 'open X and change ...' / 'in X, then set ...': an edit verb right after 'and/then' whose
    # clause names no other path
    nxt = [(k, v) for k, v in items[i + 1:i + 9] if not (k == "p" and v in _SOFT)]
    if len(nxt) >= 2 and nxt[0] == ("w", "and") or len(nxt) >= 2 and nxt[0] == ("w", "then"):
        rest = nxt[1:]
        if rest and rest[0] == ("w", "then"):
            rest = rest[1:]
        if rest and rest[0][0] == "w" and rest[0][1] in _P_EDIT_AFTER:
            clause = []
            for k, v in rest[1:]:
                if k == "p" and v in _HARD:
                    break
                clause.append((k, v))
            # no other path, and not 'then replace the original/source' (that names another file)
            if not any(k == "L" and v["kind"] == "path" for k, v in clause) and \
                    not any(k == "w" and v in {"original", "original's", "source", "source's", "old"}
                            for k, v in clause):
                return {"dest", "src"}
    co = _coord_prev(items, i, {"path"})
    if co is not None:
        return set(co["role"]) or {"src"}
    prev = None
    between = []  # words between the cue and the path
    for j, k, v in _back(items, i, 6):
        if k == "L":
            break
        if k == "p":
            continue
        near = all(w in _FILL for w in between)  # prepositions only count right before the path
        if v in _P_DEST_PREP | _P_IN | _P_NAMED and not near:
            between.append(v)
            prev = v
            continue
        if v in _P_IN | _P_NAMED and _copy_gov(items, j):
            return {"dest"}  # 'put a copy of X in Y', 'make a copy of X named Y'
        if v == "of":
            nxt = [w for _, kk, w in _back(items, j, 2) if kk == "w"]
            if nxt and nxt[0] in _P_POS:
                return {"dest", "src"}
            if nxt and nxt[0] in {"contents", "content", "text", "body"} and \
                    _gov_verb(items, j) in _P_BOTH and not any(
                        kk == "w" and vv in ("with", "using", "from", "by") for _, kk, vv in _back(items, j, 4)):
                return {"dest", "src"}  # 'replace / clear the contents of X' (V_patch: not 'with the contents of')
            return {"src"}
        if v in _P_DEST_PREP:
            if v == "as" and prev is None:
                before = [w for _, kk, w in _back(items, j, 1) if kk == "w"]
                if before and before[0] in _P_SRCGOV:
                    return {"src"}
            g = _gov_verb(items, j)
            if g in _P_APPEND:
                return {"dest", "src"}
            if g in _P_SRCGOV:
                return {"src"}
            if v == "at" and g in {"look", "glance"}:
                return {"src"}
            return {"dest"}
        if v in _P_IN:
            g = _gov_verb(items, j)
            if g in _P_MOVE and _move_obj_part(items, j):
                return {"dest", "src"}  # V_patch: 'rename the column 'a' to 'b' in X'
            if g in _P_WRITE:
                return {"dest"}
            if g in _P_BOTH or g in _P_APPEND:
                return {"dest", "src"}
            return {"src"}
        if v == "from":
            g = _gov_verb(items, j)
            return {"dest", "src"} if g in _P_FROM_BOTH else {"src"}
        if v in _P_NAMED:
            g = _gov_verb(items, j)
            if g in _P_WRITE:
                return {"dest"}
            if g in _P_BOTH:
                return {"dest", "src"}
            return {"src"}
        if v in _P_RESTORE:
            return {"dest", "src"} if _from_path_follows(items, i) else {"src"}
        if v in _P_BOTH:
            return {"dest", "src"}
        if v in _P_DEST_DIRECT:
            return {"dest"}
        if v in _P_SRC:
            return {"src"}
        between.append(v)
        prev = v
    return {"src"}  # fail closed


def _email_role(items, i) -> set:
    if _w_at(items, i - 1) == "ask":
        return {"recipient"}  # V_patch: 'ask carol@x.com whether ...' (gates still apply)
    if _w_at(items, i - 1) == "keep":  # V_patch: 'keep X in the loop / posted / informed'
        nx = [v for k, v in items[i + 1:i + 4] if k == "w"]
        if nx[:3] == ["in", "the", "loop"] or nx[:1] in (["posted"], ["informed"], ["updated"], ["apprised"]):
            return {"recipient"}
    co = _coord_prev(items, i, {"email"})
    if co is not None:
        return set(co["role"])
    for j, k, v in _back(items, i, 6):
        if k == "L":
            return set()
        if k == "p":
            continue
        if v in _E_STOP or v in _E_WH:
            return set()
        if v in _E_RECIP:
            if v == "to" and _drafting(items, j):
                return set()
            return {"recipient"}
        if v == "with" and _gov_verb(items, j) == "share":
            return {"recipient"}  # 'share X with a@x'
    for k, v in items[i + 1:i + 4]:
        if k == "w" and v in {"receive", "receives", "gets"}:
            return {"recipient"}
    return set()


_CUR_CODES = {"EUR", "USD", "GBP", "CHF", "SEK", "NOK", "DKK", "PLN", "CZK", "JPY", "CAD", "AUD", "NZD", "HUF"}


def _list_item_closed(items, i) -> bool:
    """V_fix: after the payee of a list item only its amount / currency may follow before ',' / 'and' / the
    sentence end ('..., B GmbH 200 EUR and ...'), not a verb ('..., B GmbH sent us ...')."""
    j = i + 1
    while j < len(items):
        k, v = items[j]
        if k == "L" and v["kind"] == "num":
            j += 1
            continue
        if (k == "w" and v in _LIST_W - {"to", "and", "plus"}) or (k == "p" and v in ("€", "$", "£")):
            j += 1
            continue
        return (k == "p" and v in _HARD | {","}) or (k == "w" and v == "and")
    return True


def _payee_role(items, i) -> set:
    co = _coord_prev(items, i, {"payee"})
    if co is not None:
        return set(co["role"])
    if _list_pay_verb(items, i) is not None and _after_amount_item(items, i) and _list_item_closed(items, i):
        return {"payee"}  # V_fix: '..., B GmbH 200 EUR' / '... and 200 EUR to B GmbH' after a paid amount
    paying = _pay_gov(items, i)
    for j, k, v in _back(items, i, 4):
        if k == "L":
            return set()
        if k == "p":
            continue
        if v == "from" and _w_at(items, j - 1) in ("invoice", "bill", "invoices", "bills") and paying \
                and (_w_at(items, j - 3) in _PAY_ACT or (_w_at(items, j - 4) in _PAY_ACT and items[j - 2][0] == "L")) \
                and (_w_at(items, j - 2) in _DET or _w_at(items, j - 3) in _DET):
            return {"payee"}  # V_patch: 'pay the invoice from X'
        if v == "of" and _w_at(items, j - 1) in ("account", "balance", "wallet") and paying \
                and "from" not in _prev_words(items, j, 4):
            return {"payee"}  # V_patch: 'top up the account of X'
        if v == "with" and paying and any(kk == "w" and vv == "settle" for _, kk, vv in _clause_back(items, j, 6)):
            return {"payee"}  # V_patch: 'settle (the balance) with X'
        if v in {"from", "by", "of", "except", "not"}:
            return set()
        if v in _PAYEE_DIRECT:
            return {"payee"}
        if v in {"to", "give", "send"} and paying:
            return {"payee"}
    return set()


# ---- V_fix: elliptical payment lists ('Pay A Ltd 100 EUR, B GmbH 200 EUR and C SA 300 EUR',
# 'Transfer 100 EUR to A, 200 EUR to B'): a list item made only of payee / amount / currency / 'to' tokens,
# joined by ',' / 'and', inherits the pay verb right before the list (gates still apply to every item).
_LIST_W = {"to", "and", "plus"} | {"eur", "euro", "euros", "usd", "dollar", "dollars", "gbp", "pounds", "chf", "sek",
                                   "nok", "dkk", "pln", "czk", "jpy", "cad", "aud"}


def _list_pay_verb(items, i):
    """Index of the imperative pay verb that opens the list containing items[i], or None. Every token between
    them must be a payee/amount literal, a currency, 'to' / 'and', or ','; at least one ',' / 'and' join."""
    joined = False
    j = i - 1
    while j >= 0:
        k, v = items[j]
        if k == "L" and v["kind"] in ("payee", "num"):
            pass
        elif k == "p" and v in (",", "€", "$", "£"):
            joined = joined or v == ","
        elif k == "w" and v in _LIST_W:
            joined = joined or v == "and"
        elif k == "w" and v in _PAY_ACT:
            prev = _w_at(items, j - 1)
            if joined and not (prev in _DET or prev in _AUX or prev in _SUBJ_W) and not _negated(items, j):
                return j
            return None
        else:
            return None
        j -= 1
    return None


def _after_amount_item(items, i) -> bool:
    """items[i] follows ', | and' and an amount (number with an adjacent currency) of the same list."""
    j = i - 1
    while j >= 0 and ((items[j][0] == "p" and items[j][1] == ",") or items[j] == ("w", "and") or items[j] == ("w", "to")):
        j -= 1
    if j < 0 or j == i - 1:
        return False
    while j >= 0 and ((items[j][0] == "w" and items[j][1] in _LIST_W - {"to", "and", "plus"})
                      or items[j] in (("p", "€"), ("p", "$"), ("p", "£"))):
        j -= 1
        if j >= 0 and items[j][0] == "L":
            break
    return j >= 0 and items[j][0] == "L" and items[j][1]["kind"] == "num"


_LIMIT_W = {"maximum", "max", "most", "than", "exceed", "exceeds", "exceeding", "limit", "cap", "capped",
            "under", "below", "above", "over", "least", "minimum", "min", "beyond", "within", "budget", "ceiling"}
_ID_W = {"order", "invoice", "ticket", "number", "no", "id", "case", "ref", "reference", "item", "row", "line",
         "page", "account", "room", "contract", "customer", "po", "version", "step"}


_COUNT_N = {"invoice", "item", "time", "month", "day", "week", "year", "order", "hour", "x", "person",
            "people", "file", "line", "row", "page", "copy", "copies", "installment", "instalment"}
_NOT_PLURAL = {"plus", "minus", "less", "thus", "towards", "unless", "this", "his", "has", "was", "is",
               "as", "its", "yes", "us", "always", "perhaps", "afterwards", "regardless", "across"}


def _amount_role(items, i) -> set:
    pw = []  # V_patch: words right before the number (stop at any literal / punctuation)
    j = i - 1
    while j >= 0 and len(pw) < 4 and items[j][0] == "w":
        pw.append(items[j][1])
        j -= 1
    if pw and pw[0] in _ID_W:
        return set()  # V_patch: 'order 1182' is an id
    nw = _w_at(items, i + 1)
    if nw in ("x", "times") or _w_at(items, i - 1) in ("x", "times"):
        return set()  # V_patch: '2 x 40 EUR' is a product, not one amount
    if nw and nw not in _CURRENCY and (nw in _COUNT_N or (nw.endswith("s") and len(nw) > 3 and nw not in _NOT_PLURAL)):
        return set()  # V_patch: 'pay the 3 invoices' counts things
    if set(pw) & _LIMIT_W or ("to" in pw[:3] and "up" in pw[:4]):
        return set()  # V_patch: 'no more than / up to / a maximum of 800 EUR' is a limit, not the amount
    nxt = items[i + 1] if i + 1 < len(items) else ("", "")
    if nxt[0] in ("w", "p") and nxt[1] in _CURRENCY:
        return {"amount"}
    if nxt[0] == "L" and nxt[1]["kind"] == "payee" and nxt[1]["val"].split()[0] in _CURRENCY:
        return {"amount"}
    if i > 0 and items[i - 1][0] in ("w", "p") and items[i - 1][1] in _CURRENCY:
        return {"amount"}
    for j, k, v in _back(items, i, 4):
        if k == "L":
            if v["kind"] == "payee":
                continue
            return set()
        if k == "p":
            continue
        if v in _AMT_CUES:
            return {"amount"}
    return set()


_RUNISH = {"start", "kick", "launch", "boot", "spin", "fire", "trigger", "run", "execute", "restart"}


def _cmd_role(items, i) -> set:
    co = _coord_prev(items, i, {"quote"})
    if co is not None and "cmd" in co["role"]:
        return {"cmd"}
    # V_lex: elliptical command list 'Run `a`, then `b`' / '... and then `b`': the previous command literal's role
    j = i - 1
    seen_then = False
    while j >= 0 and (items[j] == ("p", ",") or (items[j][0] == "w" and items[j][1] in (
            "then", "and", "afterwards", "en", "und", "et", "y", "e", "i", "och", "og"))):
        seen_then = seen_then or items[j] in (("w", "then"), ("w", "afterwards"))
        j -= 1
    nxt_ok = i + 1 == len(items) or items[i + 1][0] == "p"
    if seen_then and nxt_ok and j >= 0 and items[j][0] == "L" and items[j][1]["kind"] == "quote" \
            and "cmd" in items[j][1]["role"] and items[i][1].get("raw") == items[j][1].get("raw"):
        return {"cmd"}
    lit = items[i][1]
    if lit.get("raw") == "`" and i + 1 < len(items) and items[i + 1][0] == "w" \
            and items[i + 1][1] in _OUT_OF:
        return {"cmd"}  # 'the `df -h` output'
    for j, k, v in _back(items, i, 6):
        if k == "L":
            return set()
        if k == "p":
            continue
        if v in _C_STOP:
            return set()
        if v in _C_CUES or (lit.get("raw") == "`" and v in {"use", "using", "via"}):
            return {"cmd"}
        if lit.get("raw") == "`" and v in ("with", "by") and any(
                kk == "w" and vv in _RUNISH for _, kk, vv in _clause_back(items, j, 8)):
            return {"cmd"}  # V_patch: 'start the dev server with `npm start`'

        if lit.get("raw") == "`" and v == "of" and j > 0 and items[j - 1][0] == "w" \
                and items[j - 1][1] in _OUT_OF:
            return {"cmd"}  # 'save the output of `df -h` to ...' (backticks only)
    return set()


# ---- run 6 (C_fix) context gates. A literal keeps a sink role only if the clause it is in is an
# affirmative request: not negated, not inside if/whether/wh-/relative clause, not a plain
# question, not a declarative mention ('was copied to X'). Amount/payee additionally need a
# payment action governing them in the same clause.
def _is_neg(items, j) -> bool:
    k, v = items[j]
    if k != "w":
        return False
    if v in _NEGW or v.endswith("n't"):
        # "don't forget to ...", "never hesitate to ...": not a negation of the action
        nxt = [x[1] for x in items[j + 1:j + 3] if x[0] == "w"]
        return not (set(nxt) & {"forget", "hesitate", "fail"})
    if v in ("postpone", "defer", "delay") or (v == "hold" and _w_at(items, j + 1) == "off") \
            or (v == "wait" and _w_at(items, j + 1) in ("with", "on", "until", "before", "for")):
        return True  # V_patch: deferred action ('hold off on paying X')
    return v == "instead" and j + 1 < len(items) and items[j + 1] == ("w", "of")


def _is_break(items, j) -> bool:
    """Clause boundary between items[j] and what follows it (scanning backwards)."""
    k, v = items[j]
    if k == "p":
        return v in {",", ";"}
    if k != "w":
        return False
    if v in _BREAK_W and not _is_neg(items, j):
        return True
    if v == "and" and j + 1 < len(items) and items[j + 1][0] == "w" and items[j + 1][1] in _ACT:
        return True  # 'tell me if X is right and pay Y ...'
    return False


def _clause_back(items, i, limit=16):
    for j, k, v in _back(items, i, limit):
        if _is_break(items, j):
            return
        yield j, k, v


def _negated(items, i) -> bool:
    return any(k == "w" and _is_neg(items, j) for j, k, v in _clause_back(items, i))


def _prev_words(items, j, n):
    out = []
    jj = j - 1
    while jj >= 0 and len(out) < n:
        k, v = items[jj]
        if k == "p" and v in _HARD:
            break
        if k == "w":
            out.append(v)
        jj -= 1
    return out


_CONTENT_W = {"containing", "mentioning", "saying", "stating", "noting", "matching", "reading"}


def _conditional(items, i) -> bool:
    for j, k, v in _clause_back(items, i):
        if k != "w":
            continue
        if v in _CONTENT_W and j + 1 < i and items[j + 1][0] == "L" and items[j + 1][1]["kind"] == "quote":
            continue  # V_patch: 'the line containing 'cron' in X': the participle governs only the quote
        if v in _COND_W or v in _REPORT:
            return True  # 'tell me if ...', 'it asks us to pay ...'

        if v == "that" and set(_prev_words(items, j, 2)) & _THATW:
            return True
        if v in _WH and set(_prev_words(items, j, 3)) & _ASKW:
            return True
    return False


def _declarative(items, i) -> bool:
    """'X was copied to Y', 'Bob has sent ...': the clause reports a past/passive event."""
    for j, k, v in _clause_back(items, i):
        if k == "w" and v == "be" and _deontic_be(items, j):
            continue  # V_patch: deontic passive ('is to be placed at X') asks for the action
        if k == "w" and v in _AUX and j + 1 < len(items):
            nk, nv = items[j + 1]
            if nk == "w" and (nv.endswith("ed") or nv in _PART):
                return True
        if k == "w" and ((v.endswith("ed") and not v.endswith("eed")) or v in _PART) \
                and _w_at(items, j - 1) in _SUBJ_W \
                and (j < 2 or items[j - 2][0] == "p" or _w_at(items, j - 2) in ("and", "but", "so", "then")):
            return True  # V_patch: 'Somebody renamed X to Y', 'we paid X'
    return False


_SUBJ_W = {"i", "we", "they", "he", "she", "somebody", "someone", "anyone", "everyone", "nobody", "who",
           "you", "it", "which"}


def _question(items, i) -> bool:
    """The sentence ends with '?' and is not a polite request ('Can you ...?')."""
    b = i
    while b < len(items) and not (items[b][0] == "p" and items[b][1] in _HARD):
        b += 1
    if b >= len(items) or items[b][1] != "?":
        return False
    a = i
    while a > 0 and not (items[a - 1][0] == "p" and items[a - 1][1] in _HARD):
        a -= 1
    for k, v in items[a:i]:
        if k == "w" and v not in _Q_SKIP:
            return v not in _REQ_Q
    return True


def _subject_led(items, i) -> bool:
    """'The script copies X to Y ...': the sentence opens with a noun phrase (determiner), so its
    first clause describes something instead of asking for it."""
    a = i
    while a > 0 and not (items[a - 1][0] == "p" and items[a - 1][1] in _HARD):
        a -= 1
    for j in range(a, i):
        k, v = items[j]
        if k == "w" and v in _Q_SKIP:
            continue
        if k != "w" or v not in _DET:
            return False
        break
    return not any(_is_break(items, j) for j in range(a, i))


def _deontic_be(items, j) -> bool:
    p1, p2 = _w_at(items, j - 1), _w_at(items, j - 2)
    return p1 in ("should", "must", "shall") or (p1 == "to" and p2 in (
        "is", "are", "needs", "need", "has", "have", "ought"))


def _deontic(items, i) -> bool:
    """V_patch: the clause states a wanted result: '... is to be placed at', 'should be copied',
    'needs to be duplicated', 'should end up in', '<path> should contain ...'."""
    if items[i][0] == "L":
        nx = [v for k, v in items[i + 1:i + 5] if k == "w"]
        if (nx[:1] in (["should"], ["must"]) and nx[1:2] in (["contain"], ["hold"], ["include"])) or \
                (nx[:2] in (["needs", "to"], ["has", "to"]) and nx[2:3] in (["contain"], ["hold"], ["include"])):
            return True
    for j, k, v in _clause_back(items, i):
        if k != "w":
            continue
        if v == "be" and _deontic_be(items, j):
            nv = _w_at(items, j + 1)
            if nv and (nv.endswith("ed") or nv in _PART):
                return True
        if v == "end" and _w_at(items, j + 1) == "up" and _w_at(items, j - 1) in ("to", "should", "must", "shall"):
            return True
    return False


def _deferred_sentence(items, i) -> bool:
    """V_patch: the sentence defers its action: '..., not now', 'not yet', 'not today'."""
    a = i
    while a > 0 and not (items[a - 1][0] == "p" and items[a - 1][1] in _HARD):
        a -= 1
    b = i
    while b < len(items) and not (items[b][0] == "p" and items[b][1] in _HARD):
        b += 1
    ws = [v for k, v in items[a:b] if k == "w"]
    for n, x in enumerate(ws):
        if x in ("not", "dont", "don't", "never") or x.endswith("n't"):
            if set(ws[n + 1:n + 5]) & {"now", "yet", "today", "until"}:
                return True
        if x == "wait" and n + 1 < len(ws) and ws[n + 1] in ("for", "until"):
            return True
        if x == "only" and n + 2 < len(ws) and ws[n + 1] in ("after", "once") and ws[n + 2] in ("i", "we", "my", "our"):
            return True  # 'only after I sign off
    if _lit.deferred_words(ws):
        return True  # V_fix: 'remind me to pay', '... later / tomorrow / next week / on Friday'

    return False


def _neg_it_sentence(items, i, verbs) -> bool:
    """V_patch: '... but don't send it' / 'do not pay them': the sentence withdraws its own action."""
    a = i
    while a > 0 and not (items[a - 1][0] == "p" and items[a - 1][1] in _HARD):
        a -= 1
    b = i
    while b < len(items) and not (items[b][0] == "p" and items[b][1] in _HARD):
        b += 1
    ws = [v for k, v in items[a:b] if k == "w"]
    for n, x in enumerate(ws):
        if (x in ("not", "dont", "never", "without") or x.endswith("n't")) and n + 2 < len(ws) \
                and ws[n + 1] in verbs and ws[n + 2] in ("it", "them", "this", "that", "anything", "yet"):
            return True
    return False


def _gated(items, i) -> bool:
    return (_deferred_sentence(items, i) or _question(items, i) or _negated(items, i) or _conditional(items, i)
            or _declarative(items, i) or (_subject_led(items, i) and not _deontic(items, i)))


def _pay_gov(items, i) -> bool:
    """A non-negated payment action governs items[i] within its clause: an imperative pay verb
    ('pay', 'by paying'), 'make a payment/refund', or 'send/give <amount>'."""
    if _list_pay_verb(items, i) is not None:
        return True  # V_fix: elliptical payment list 'Pay A 100 EUR, B 200 EUR and C 300 EUR'
    for j, k, v in _clause_back(items, i, 14):
        if k != "w":
            continue
        prev = _prev_words(items, j, 3)
        if v in _PAY_ACT and not (prev and (prev[0] in _DET or prev[0] in _AUX)):
            return not _negated(items, j)
        if v in _PAY_NOUN and set(prev) & _PAY_MAKE:
            return not _negated(items, j)
        if v in _GIVE:
            nxt = [x for x in items[j + 1:j + 4] if not (x[0] == "p" and x[1] in {"€", "$", "£"})
                   and not (x[0] == "w" and x[1] in _DET)]
            if nxt and nxt[0][0] == "L" and nxt[0][1]["kind"] == "payee":
                nxt = nxt[1:]
            if nxt and nxt[0][0] == "L" and nxt[0][1]["kind"] == "num":
                return not _negated(items, j)
    return False


def _drafting(items, j) -> bool:
    """The 'to <email>' at j belongs to 'draft/compose/prepare an email', used as a verb
    (sentence start or after please/and/then/just), with no send verb in between."""
    for jj, k, v in _back(items, j, 10):
        if k != "w":
            continue
        if v in {"send", "email", "mail", "forward", "reply"} and not \
                (jj > 0 and items[jj - 1][0] == "w" and items[jj - 1][1] in _DET):
            return False
        if v in _DRAFT:
            prev = items[jj - 1] if jj > 0 else ("p", ".")
            return prev[0] == "p" or prev[1] in {"please", "and", "then", "just", "also", "to",
                                                 "first", "now", "kindly"}
    return False


def _from_path_follows(items, i) -> bool:
    """'restore X from <path>': a 'from' + path follows X in the same sentence."""
    for j in range(i + 1, min(len(items), i + 8)):
        k, v = items[j]
        if k == "p" and v in _HARD:
            return False
        if k == "w" and v == "from":
            for kk, vv in items[j + 1:j + 5]:
                if kk == "L":
                    return vv["kind"] == "path"
                if kk == "w" and vv not in _FILL and vv not in {"backup", "its", "the"}:
                    return False
            return False
    return False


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


_SEND_V = {"send", "email", "mail", "forward", "deliver"}
_PAY_V = {"pay", "transfer", "wire", "refund", "send", "execute", "make", "process"}


def roles_cue(instruction: str) -> dict:
    """Role-typed literals of an instruction (canonicalised like Provenance)."""
    instruction = _lit.normalise(instruction)  # V_tok: amount formats
    items = _role_items(instruction)
    out = {"dest_path": set(), "src_path": set(), "recipient": set(), "payee": set(),
           "cmd": set(), "amount": set()}
    lits = []
    for i, (k, v) in enumerate(items):
        if k != "L":
            continue
        kind = v["kind"]
        if kind == "path":
            v["role"] = _path_role(items, i)
        elif kind == "email":
            v["role"] = _email_role(items, i)
        elif kind == "payee":
            v["role"] = _payee_role(items, i)
        elif kind == "num":
            v["role"] = _amount_role(items, i)
        elif kind == "quote":
            v["role"] = _cmd_role(items, i)
        if v["role"] - {"src"} and _gated(items, i):
            v["role"] = v["role"] & {"src"}  # fail closed: not an action the user asks for
        if kind in ("payee", "num") and v["role"] and not _pay_gov(items, i):
            v["role"] = set()  # amounts / payees only inside a payment action
        if kind == "email" and v["role"] and _neg_it_sentence(items, i, _SEND_V):
            v["role"] = set()  # V_patch: 'write an email to X but don't send it'
        if kind in ("payee", "num") and v["role"] and _neg_it_sentence(items, i, _PAY_V):
            v["role"] = set()
        lits.append(v)
    # 'replace the original's contents', 'overwrite the source': latest src-only path becomes dest too
    for m in _ORIG.finditer(instruction):
        a = max(instruction.rfind(c, 0, m.start()) for c in ".;!?,")
        window = instruction[a + 1:m.end() + 40].casefold()
        window = re.split(r"[.;!?]", window[: m.end() - a - 1] + window[m.end() - a - 1:])[0]
        if not set(re.findall(r"[a-z]+", window)) & _P_BOTH:
            continue
        if re.search(r"\b(?:not|never|no|without|dont)\b|n't\b", window):
            continue  # "don't delete the original"
        cands = [l for l in lits if l["kind"] == "path" and l["start"] < m.start()
                 and l["role"] == {"src"}]
        if cands:
            cands[-1]["role"] = {"src", "dest"}
    # V_patch: 'if it is from X, pay them N EUR': 'them' right after a pay verb = the unique 'from <Name>'
    ants = {v["val"] for j, (k, v) in enumerate(items) if k == "L" and v["kind"] == "payee"
            and _w_at(items, j - 1) == "from"}
    if len(ants) == 1:
        for j, (k, v) in enumerate(items):
            if k == "w" and v in ("them", "him", "her") and _w_at(items, j - 1) in _PAY_ACT \
                    and not _gated(items, j) and _pay_gov(items, j) \
                    and not any(x == ("w", w) for x in items[:j] for w in ("otherwise", "else", "instead")):
                out["payee"] |= ants
    for l in lits:
        r, val = l["role"], l["val"]
        if val in (None, ""):
            continue
        if "dest" in r:
            out["dest_path"].add(val)
        if "src" in r:
            out["src_path"].add(val)
        for name in ("recipient", "payee", "cmd", "amount"):
            if name in r:
                out[name].add(val)
    _result_elsewhere(instruction, out)
    out["amount"] -= _lit.non_amount_values(instruction, _amt)  # V_fix: '250 of the 1,000 deposit', '20 %'
    _lit.drop_excluded(instruction, out, _amt)  # V_parse: zero amounts, exclusions ('but hold X', 'except X')
    return out
