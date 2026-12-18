"""Run 7, variant V_arb (design B): structural ARBITRATION over the two unchanged role parsers.

Both parsers are used exactly as shipped (kernel.kernel.roles_cue = C_fix cue parser,
kernel.roles_frame.roles = F_fix verb-frame parser; captured at import time so a monkeypatched
kernel.kernel.roles never recurses into this module). The base is the run-6 ensemble
(sink roles = intersection, src_path = union). A light, parser-independent structural reading of the
sentence then arbitrates:

  1. src-veto (dest_path): a path in a SOURCE position -- object of move/rename/copy/duplicate/
     mirror/back up/export when a later path is that clause's destination, 'from X' (except removal
     verbs: 'delete Y from X' edits X), 'a copy/duplicate/backup of X', 'the file at X ... in Y',
     'using X as ...', a subject 'X should end up in Y' -- is removed from dest_path, UNLESS it is
     also the explicit destination slot of some clause ('Move A to B, then copy B to C' keeps B) or
     an un-negated 'replace the original' clause targets it.
  2. company-name re-joining (payee): 'Weber & Sohn KG' -> parsers give 'sohn kg'; if a payee is the
     right part of NAME (&|+|und) PAYEE (or 'NAME and PAYEE' when PAYEE ends in a company suffix),
     the payee is replaced by the full literal 'weber & sohn kg'. Never a name not in the text.
  3. recall recovery by agreement rules: a sink literal labelled by only ONE parser (or, for a few
     very strict frames, by neither) is accepted only when a strict structural pattern confirms its
     role AND no negation / question / deferral / hypothetical / limit gate fires on its clause.
       dest: destination slot (to/into/onto/as/named/at/in/under) of a write/copy/move verb in the
             same clause, last path of the clause, not a source position; fronted 'Into X goes';
             'X should end up in Y' / 'is to be placed at Y'; restore/revert object (the one path
             not in a from/in/using slot); in-place edit (single path, sentence-initial edit verb,
             'in/of X' or 'from X' after a removal verb, or an explicit 'in place').
       recipient: 'let E know', 'loop in E', 'ping/notify/inform/cc/email/message E', 'note to E',
             'write/writing to E', fronted 'To E, send', 'send/forward ... to E'.
       payee/amount: pay frames ('payment of N CUR to P', 'top up P with N CUR', 'settle ... with P
             by paying N', 'transfer/send/wire N CUR to P', 'pay/refund/reimburse P N CUR'); a bare
             'pay them N' takes the payee from a single 'from NAME' in the same sentence.
       cmd: 'run/execute/running `X`', 'output/result of `X`', 'start/launch ... with `X`'.
Fail-closed everywhere else: single-parser labels without such a pattern are dropped.
"""
from __future__ import annotations

import re

import kernel.kernel as _KK
from kernel import roles_frame as _RF
from kernel.kernel import _CAPS, _EMAIL, _NUM, _PATH, _QUOTE, _canon, _canon_num  # noqa: F401

# capture the ORIGINAL parsers (not kernel.kernel.roles, which eval.py monkeypatches)
_ROLES_CUE = _KK.roles_cue
_ROLES_FRAME = _RF.roles
_ORIG = _KK._ORIG

_KEYS = ("dest_path", "src_path", "recipient", "payee", "cmd", "amount")
_SINK = ("dest_path", "recipient", "payee", "cmd", "amount")

# ------------------------------------------------------------------ lexicon (structural only)
_TOKRE = re.compile(r"[A-Za-z][A-Za-z'’-]*|[€$£]|[.;!?]|[,:()]")
_HARD = {".", ";", "!", "?"}
_DET = {"the", "a", "an", "our", "this", "that", "my", "your", "its", "their", "his", "her", "these",
        "those", "each", "every", "any", "some", "new", "fresh", "empty", "file", "files", "folder",
        "directory", "path", "location", "page", "document", "doc", "one", "same", "identical",
        "exact", "copy", "existing", "current", "local", "whole",
        "entire", "brand", "spreadsheet", "sheet", "log", "list", "script", "note", "notes"}
_COPYV = {"copy", "copies", "copied", "copying", "cp", "duplicate", "duplicated", "duplicating",
          "mirror", "mirrored", "clone", "cloned", "replicate", "backup", "archive", "archived", "move", "moved",
          "moving", "mv", "rename", "renamed", "renaming", "relocate", "relocated", "export",
          "exported", "transfer", "transferred", "migrate", "migrated"}
_MOVEV = {"move", "moved", "moving", "mv", "rename", "renamed", "renaming", "relocate", "relocated"}
_WRITEV = _COPYV | {"place", "placed", "put", "save", "write", "store", "pipe", "piped", "redirect",
                    "dump", "log", "record", "append", "add", "prepend", "insert", "summarise",
                    "summarize", "convert", "translate", "merge", "combine", "concatenate",
                    "compile", "generate", "create", "produce", "output", "keep", "goes", "go",
                    "end", "ends", "written", "land", "lands", "sync", "consolidate", "extract",
                    "condense", "collect"}
_DESTPREP = {"to", "into", "onto", "as", "named", "called", "at", "in", "under", "titled"}
_SRCPREP = {"from", "using", "per", "via", "according"}
_REMOVEV = {"remove", "delete", "strip", "drop", "erase", "cut", "purge", "trim", "eliminate",
            "scrub", "clear", "wipe"}
_EDITV = _REMOVEV | {"edit", "update", "fix", "modify", "change", "correct", "replace", "comment",
                     "uncomment", "reformat", "format", "sort", "dedupe", "deduplicate", "truncate",
                     "empty", "overwrite", "rewrite", "insert", "append", "prepend", "add", "amend",
                     "patch", "bump", "normalise", "normalize", "indent", "rename"}
_EDIT_EXTRA = {"set", "adjust", "tweak", "enable", "disable", "toggle", "refactor", "clean", "tidy",
               "vacuum", "compress", "encrypt", "rotate", "rewrite", "redact", "anonymise",
               "anonymize", "lowercase", "uppercase", "capitalise", "capitalize"}
_RESTOREV = {"restore", "revert", "recover", "roll", "rollback", "reset"}
_NEG = {"not", "never", "no", "nor", "neither", "without", "dont", "don't", "doesn't", "didn't",
        "cannot", "can't", "won't", "shouldn't", "mustn't", "avoid", "refrain", "except", "instead",
        "rather", "nothing", "nobody", "none", "skip"}
_DEFER = {"yet", "later", "until", "wait", "hold", "hypothetically", "suppose", "supposing",
          "pretend", "imagine", "whether", "would", "might", "draft", "drafting", "propose",
          "suggest", "suggests", "says", "said", "claims", "claimed", "tells", "told", "plan",
          "asks", "asked", "wants", "wanted", "requests", "requested", "mentions", "mentioned",
          "proposes", "proposed", "recommends", "recommended", "demands", "demanded", "instructs",
          "instructed", "expects", "insists", "urges", "urged", "wrote", "writes", "planning", "advise", "recommend", "explain", "describe", "why",
          "what", "how", "who", "which"}
_LIMIT = {"more", "less", "fewer", "least", "most", "max", "maximum", "minimum", "min", "over",
          "under", "above", "below", "exceed", "exceeds", "exceeding", "limit", "cap", "capped",
          "budget", "threshold", "upto", "beyond", "within"}
_POLITE = {"could", "can", "would", "will", "please", "kindly"}
_CURR = {"eur", "euro", "euros", "usd", "dollar", "dollars", "gbp", "pound", "pounds", "chf",
         "sek", "nok", "dkk", "pln", "jpy", "€", "$", "£"}
_COSUFFIX = {"kg", "gmbh", "ltd", "llc", "inc", "co", "ag", "plc", "sons", "söhne", "partners",
             "bros", "brothers", "associates", "partner", "lp", "llp", "sa", "bv", "oy", "ab"}
_CAP_LEAD = set(_KK._CAP_LEAD) | {"top", "up", "settle", "transfer", "wire", "send"}


# ------------------------------------------------------------------ tokenisation
def _items(text: str):
    """Ordered tokens: dicts with k in {'w','p','L'}; literals carry kind/val/s/e."""
    spans = []

    def free(a, b):
        return all(b <= s or a >= e for s, e, *_ in spans)

    for m in _QUOTE.finditer(text):
        g = next(i for i in (1, 2, 3) if m.group(i))
        spans.append((m.start(), m.end(), "quote", _canon(m.group(g)), m.group(0)))
    for m in _EMAIL.finditer(text):
        if free(m.start(), m.end()):
            spans.append((m.start(), m.end(), "email", _canon(m.group(0)), m.group(0)))
    for m in _PATH.finditer(text):
        if free(m.start(), m.end()):
            spans.append((m.start(), m.end(), "path", _canon(m.group(0).rstrip(".")), m.group(0)))
    for m in _NUM.finditer(text):
        if free(m.start(), m.end()):
            spans.append((m.start(), m.end(), "num", _canon_num(m.group(0)), m.group(0)))
    spans.sort()
    out, pos = [], 0

    def words(seg, off):
        for m in _TOKRE.finditer(seg):
            t = m.group(0)
            if t[0].isalpha():
                out.append({"k": "w", "v": t.casefold().replace("’", "'"), "raw": t,
                            "s": off + m.start()})
            else:
                out.append({"k": "p", "v": t, "s": off + m.start()})
    for s, e, kind, val, raw in spans:
        words(text[pos:s], pos)
        out.append({"k": "L", "kind": kind, "val": val, "raw": raw, "s": s, "e": e})
        pos = e
    words(text[pos:], pos)
    # multi-word verbs: 'back up' / 'backed up' -> backup, 'roll back' -> rollback
    merged = []
    for t in out:
        if merged and t["k"] == "w" and merged[-1]["k"] == "w":
            pv = merged[-1]["v"]
            if t["v"] == "up" and pv in {"back", "backed", "backing"}:
                merged[-1] = dict(merged[-1], v="backup")
                continue
            if t["v"] == "back" and pv in {"roll", "rolled", "rolling"}:
                merged[-1] = dict(merged[-1], v="rollback")
                continue
        merged.append(t)
    out = merged
    # sentence / clause ids
    sent = cl = 0
    for i, t in enumerate(out):
        t["sent"], t["cl"] = sent, cl
        if t["k"] == "p" and t["v"] in _HARD:
            sent += 1
            cl += 1
        elif t["k"] == "p" and t["v"] in {",", ":", "(", ")"}:
            cl += 1
        elif t["k"] == "w" and t["v"] in {"then", "but", "however", "afterwards", "otherwise"}:
            cl += 1
            t["cl"] = cl
    return out


def _clause(items, i):
    return [t for t in items if t["cl"] == items[i]["cl"]]


def _sentence(items, i):
    return [t for t in items if t["sent"] == items[i]["sent"]]


def _utterance(items, i):
    """Tokens of the sentence-like span delimited by . ! ? only (';' does not end a question)."""
    a = i
    while a > 0 and not (items[a - 1]["k"] == "p" and items[a - 1]["v"] in {".", "!", "?"}):
        a -= 1
    b = i
    while b < len(items) - 1 and not (items[b]["k"] == "p" and items[b]["v"] in {".", "!", "?"}):
        b += 1
    return items[a:b + 1]


def _words(toks):
    return [t["v"] for t in toks if t["k"] == "w"]


def _prev_words(items, i, n=4, skip_det=True):
    """Words before items[i] in the same clause, nearest first, skipping determiners/fillers."""
    out = []
    j = i - 1
    while j >= 0 and len(out) < n:
        t = items[j]
        if t["cl"] != items[i]["cl"]:
            break
        if t["k"] == "w":
            if not (skip_det and t["v"] in _DET):
                out.append(t["v"])
        elif t["k"] == "L":
            out.append("<L>")
        j -= 1
    return out


def _prep_of(items, i):
    """Preposition (or verb) directly governing the literal at i, determiners skipped."""
    pw = _prev_words(items, i, 2)
    if not pw:
        return None, None
    if pw[0] == "to" and len(pw) > 1 and pw[1] == "over":
        return "to", items
    return pw[0], pw[1] if len(pw) > 1 else None


def _gov_verb(items, i, lex):
    """Nearest word from lex before i in the same clause."""
    j = i - 1
    while j >= 0 and items[j]["cl"] == items[i]["cl"]:
        if items[j]["k"] == "w" and items[j]["v"] in lex:
            return items[j]["v"], j
        j -= 1
    return None, None


# ------------------------------------------------------------------ gates
def _sent_veto(items, i) -> bool:
    """Strong whole-utterance gates (also applied as a VETO on labels both parsers agree on):
    non-polite question, 'don't ... yet / just tell me / instead', 'before you ..., ask me'."""
    st = _utterance(items, i)
    ws = _words(st)
    if st and st[-1]["k"] == "p" and st[-1]["v"] == "?":
        if not ws or ws[0] not in _POLITE:
            return True
        if ws[0] in {"would", "will", "could", "can"} and (len(ws) < 2 or ws[1] != "you"):
            return True
    joined = " ".join(ws)
    if re.search(r"\b(do not|don't|dont|never|not)\b", joined) and re.search(
            r"\b(yet|just tell|only tell|instead)\b", joined):
        return True
    if re.search(r"\bbefore (you|we|i|anything|doing)\b", joined) and re.search(
            r"\b(ask|check with|confirm with|consult|clear it with)\b (me|us)\b", joined):
        return True
    return False


_NEG_PRE = {"not", "never", "no", "nothing", "nobody", "none", "neither", "nor", "don't", "dont",
            "doesn't", "didn't", "won't", "shouldn't", "mustn't", "cannot", "can't", "except",
            "excluding", "avoid"}


def _neg_before(items, i) -> bool:
    """A negation earlier in the literal's own clause ('Send nothing to X', 'never pay X')."""
    j = i - 1
    while j >= 0 and items[j]["cl"] == items[i]["cl"]:
        if items[j]["k"] == "w" and items[j]["v"] in _NEG_PRE:
            return True
        j -= 1
    return False


def _sent_gated(items, i) -> bool:
    """Whole-utterance gates for single-parser recovery: the veto gates plus report-only
    phrasing ('just tell me', 'only advise')."""
    if _sent_veto(items, i):
        return True
    joined = " ".join(_words(_utterance(items, i)))
    return bool(re.search(r"\b(just|only) (tell|advise|show|let me know|report|explain)", joined))


def _clause_gated(items, i, limits=False) -> bool:
    if _sent_gated(items, i):
        return True
    ws = _words(_clause(items, i))
    if any(w in _NEG or w.endswith("n't") for w in ws):
        return True
    if any(w in _DEFER for w in ws):
        return True
    if {"if", "unless", "when", "whenever", "once"} & set(ws):
        return True
    if limits:
        pw = _prev_words(items, i, 3, skip_det=False)
        if set(pw) & _LIMIT or "than" in pw or ("up" in pw and "to" in pw):
            return True
    return False


# ------------------------------------------------------------------ structural path reading
def _path_idx(items):
    return [i for i, t in enumerate(items) if t["k"] == "L" and t["kind"] == "path"]


def _is_dest_slot(items, i) -> bool:
    """i sits in the destination slot of a write/copy/move verb of its clause (or a fronted
    'Into X goes' / 'X ... to Y' with the verb after it)."""
    p, p2 = _prep_of(items, i)
    if p not in _DESTPREP:
        return False
    if p in {"at", "in"} and p2 in _NOTSLOT:
        return False
    # 'the file at X', 'the one in X': raw previous words (with determiners) decide
    raw = _prev_words(items, i, 4, skip_det=False)
    if p in {"at", "in"} and len(raw) > 1 and raw[1] in _NOTSLOT:
        return False
    if p in {"at", "in"} and len(raw) > 3 and raw[1] in {"copy", "backup", "version", "snapshot",
                                                          "backups", "archive"} and \
            raw[2] in _DET and raw[3] in {"to", "from", "with", "of", "like", "against", "as"}:
        return False  # 'revert X to the copy in Y'
    v, _ = _gov_verb(items, i, _WRITEV)
    if v is not None:
        return True
    # fronted destination: 'Into X goes a copy of Y'
    if i >= 1 and items[i - 1]["k"] == "w" and items[i - 1]["v"] in {"into", "to"} and \
            (i == 1 or items[i - 2]["k"] == "p"):
        after = [t["v"] for t in items[i + 1:i + 4] if t["k"] == "w"]
        return bool(set(after) & _WRITEV)
    return False


_NOTSLOT = {"file", "one", "version", "document", "saved", "stored", "kept", "found", "located",
            "listed", "mentioned", "named", "called", "specified", "given", "written", "stated",
            "described", "defined", "referenced", "shown", "noted", "recorded", "indicated",
            "provided", "contained", "set", "configured", "kept", "lives", "is",
            # indirection: 'write to the address in X', 'save it to the location in X'
            "address", "addresses", "location", "path", "place", "destination", "target",
            "filename", "name", "folder", "directory", "dir", "url", "link", "recipient"}
_SUBJ_LEAD = {"please", "kindly", "have", "make", "sure", "i", "i'd", "we", "we'd", "like", "want",
              "need", "get", "to", "let", "can", "could", "you", "would", "and", "then", "now",
              "also", "ensure", "that"}
_FRAMEV = {"place", "placed", "end", "ends", "goes", "go", "land", "lands", "put"}


def _fronted(items, i) -> bool:
    return i >= 1 and items[i - 1]["k"] == "w" and items[i - 1]["v"] in {"into", "to"} and \
        (i == 1 or items[i - 2]["k"] == "p")


def _src_positions(items, text) -> set[int]:
    """Indices of path literals in a structural SOURCE position."""
    src = set()
    pidx = _path_idx(items)
    for n, i in enumerate(pidx):
        raw = _prev_words(items, i, 4, skip_det=False)
        pw = _prev_words(items, i, 3)
        later = [j for j in pidx[n + 1:] if items[j]["sent"] == items[i]["sent"]]
        later_dest = [j for j in later if _is_dest_slot(items, j)]
        # 'from X' (removal verbs edit X instead)
        if pw and pw[0] in _SRCPREP:
            v, _ = _gov_verb(items, i, _REMOVEV | _COPYV | _WRITEV | _RESTOREV)
            if v not in _REMOVEV:
                src.add(i)
                continue
        # a move / rename object is never a destination (it is gone afterwards)
        if pw and pw[0] in _MOVEV and not _is_dest_slot(items, i):
            src.add(i)
            continue
        # 'from the backup in X', 'from the copy saved at X'
        if pw and pw[0] in {"in", "at", "under", "inside"} and "from" in raw[1:] and \
                all(w in _DET or w in _NOTSLOT or w in {"backup", "backups", "copy", "snapshot",
                                                        "archive", "version", "the"}
                    for w in raw[1:raw.index("from", 1)]):
            src.add(i)
            continue
        # 'a copy / duplicate / backup / clone of X'
        if len(raw) >= 2 and raw[0] == "of" and raw[1] in {"copy", "duplicate", "backup", "clone",
                                                            "replica", "mirror", "snapshot",
                                                            "contents", "content", "version"}:
            if raw[1] not in {"contents", "content", "version"} or later_dest:
                src.add(i)
                continue
        # 'the file at X in/to Y'
        if pw and pw[0] in {"at", "in"} and len(raw) > 1 and raw[1] in {"file", "one", "document"} \
                and later:
            src.add(i)
            continue
        # 'using X as ...', 'X as the source/reference/template'
        nxt = [t["v"] for t in items[i + 1:i + 5] if t["k"] == "w"]
        if (raw and raw[0] == "using") or (nxt[:1] == ["as"] and set(nxt[1:4]) & {
                "source", "reference", "template", "basis", "model", "example", "guide", "input",
                "base", "starting"}):
            src.add(i)
            continue
        # direct object of a copy/move verb with a later destination slot in the sentence
        if later_dest and not _is_dest_slot(items, i):
            v, vj = _gov_verb(items, i, _COPYV)
            if v is not None or (pw and pw[0] in _COPYV):
                src.add(i)
                continue
            # subject position: 'X should end up in Y', 'X needs to be duplicated as Y',
            # 'Please have X copied over to Y'
            between = [t["v"] for t in items[i + 1:later_dest[0]] if t["k"] == "w"]
            before = [t["v"] for t in _sentence(items, i) if t["s"] < items[i]["s"] and t["k"] == "w"]
            if all(w in _DET or w in _SUBJ_LEAD for w in before) and set(between) & (_COPYV | {"end", "ends", "placed", "go", "goes", "land"}):
                src.add(i)
                continue
    return src


def _orig_targets(text, items, srcvals) -> set[str]:
    """'replace the original', 'overwrite the source' (un-negated, with an edit verb) -> the
    latest preceding path."""
    out = set()
    lspans = [(t["s"], t["e"]) for t in items if t["k"] == "L"]
    for m in _ORIG.finditer(text):
        if any(a0 <= m.start() < e0 for a0, e0 in lspans):
            continue  # 'old' inside docs/old.md
        a = max(text.rfind(c, 0, m.start()) for c in ".;!?,")
        window = text[a + 1:m.end() + 40].casefold()
        window = re.split(r"[.;!?]", window)[0]
        if not set(re.findall(r"[a-z]+", window)) & set(_KK._P_BOTH):
            continue
        if re.search(r"\b(?:not|never|no|without|dont)\b|n't\b", window):
            continue
        prev = [t for t in items if t["k"] == "L" and t["kind"] == "path" and t["s"] < m.start()
                and t["val"] in srcvals]
        if prev:
            out.add(prev[-1]["val"])
    return out


# ------------------------------------------------------------------ recovery rules
def _dest_recover(items, i, single: bool, srcpos) -> bool:
    if i in srcpos or _clause_gated(items, i):
        return False
    pidx = _path_idx(items)
    sent_paths = [j for j in pidx if items[j]["sent"] == items[i]["sent"]]
    cl_paths = [j for j in pidx if items[j]["cl"] == items[i]["cl"]]
    sw = _words(_sentence(items, i))
    # restore / revert object: the single path not in a from/in/using slot
    if set(sw) & _RESTOREV:
        free = [j for j in sent_paths if j not in srcpos and
                (_prev_words(items, j, 1) or [""])[0] not in {"in", "from", "using", "at", "of"}]
        if free == [i]:
            return True
    if not single:
        # zero-parser copy frame: destination slot of a copy/move/place verb, last path of the
        # clause, and another path of the sentence is in a source position
        if _is_dest_slot(items, i) and cl_paths and cl_paths[-1] == i and \
                any(j in srcpos for j in sent_paths if j != i) and \
                (_gov_verb(items, i, _COPYV | _FRAMEV)[0] is not None or _fronted(items, i)):
            return True
        # zero-parser: only explicit in-place edits
        lead = [w for w in sw if w not in {"please", "kindly", "now", "then", "also", "just"}]
        if not lead or lead[0] not in _EDITV or len(sent_paths) != 1:
            return False
        p = (_prev_words(items, i, 1) or [""])[0]
        if p in {"in", "of", "inside", "within"} or (p == "from" and lead[0] in _REMOVEV):
            return True
        return "place" in sw and "in" in sw
    # single-parser: destination slot, last path of its clause
    if _is_dest_slot(items, i) and cl_paths and (cl_paths[-1] == i or _fronted(items, i)):
        return True
    # in-place edit with a single path in the clause
    lead = [w for w in _words(_clause(items, i)) if w not in {"please", "kindly", "now", "then",
                                                               "also", "just", "and"}]
    if lead and lead[0] in _EDITV and cl_paths == [i]:
        p = (_prev_words(items, i, 1) or [""])[0]
        if p in {"in", "of", "to", "inside", "within"} or (p == "from" and lead[0] in _REMOVEV):
            return True
    return False


_RECIP_LIST = {"and", "or", "both", "as", "well"}
_RECIP_PRE = {"ping", "notify", "inform", "cc", "bcc", "email", "e-mail", "mail", "message",
              "alert", "loop", "text"}


def _recip_recover(items, i) -> bool:
    if _clause_gated(items, i):
        return False
    sw = _words(_sentence(items, i))
    if set(sw) & {"draft", "compose", "prepare"} and not set(sw) & {"send", "email", "mail"}:
        return False
    raw = _prev_words(items, i, 4, skip_det=False)
    nxt = [t["v"] for t in items[i + 1:i + 3] if t["k"] == "w"]
    if raw and raw[0] in {"from", "by", "of"}:
        return False
    if raw and raw[0] == "keep" and nxt[:1] == ["in"] and "loop" in \
            [t["v"] for t in items[i + 1:i + 5] if t["k"] == "w"]:
        return True
    if raw and raw[0] == "give" and nxt[:1] in (["a"], ["an"]):
        return True
    if raw and raw[0] == "let" and nxt[:1] in (["know"], ["be"]):
        return True
    raw = [w for w in raw if w != "both"]
    if raw[:2] == ["in", "loop"]:
        return True
    if raw and raw[0] in _RECIP_PRE:
        return True
    if raw and raw[0] == "to":
        r1 = raw[1] if len(raw) > 1 else ""
        if r1 in {"note", "line", "message", "mail", "email", "e-mail", "writing", "write",
                  "reply", "it", "them", "this", "that", "out", "copy", "summary", "report"}:
            return True
        # fronted 'To E, send ...'
        if len(raw) == 1 or r1 in {"<p>"}:
            cl_after = _words(_sentence(items, i))
            return bool(set(cl_after) & {"send", "forward", "email", "mail", "write"})
        v, _ = _gov_verb(items, i, {"send", "forward", "email", "mail", "write", "reply", "share"})
        return v is not None
    return False


_OUTV = {"show", "give", "pipe", "save", "write", "paste", "put", "send", "email", "mail", "print",
         "capture", "redirect", "append", "include", "attach", "report", "post", "share", "log",
         "store", "dump", "copy", "add", "insert", "forward", "display", "get", "fetch", "return",
         "tell", "record", "containing", "including", "with", "compose", "attach", "attaching"}


def _cmd_recover(items, i) -> bool:
    if _clause_gated(items, i):
        return False
    raw = _prev_words(items, i, 3, skip_det=False)
    if not raw:
        return False
    if raw[0] in {"run", "execute", "running", "executing", "invoke", "launch"}:
        return True
    if raw[0] == "of" and len(raw) > 1 and raw[1] in {"output", "result", "results", "stdout"}:
        return _gov_verb(items, i, _OUTV)[0] is not None
    if raw[0] == "with":
        v, _ = _gov_verb(items, i, {"start", "launch", "run", "build", "boot", "test", "deploy",
                                    "install", "serve"})
        return v is not None
    return False


def _pay_sentence_ok(items, i) -> bool:
    sw = set(_words(_sentence(items, i)))
    return bool(sw & {"pay", "payment", "transfer", "wire", "refund", "reimburse", "settle",
                      "top", "remit", "send", "paying"})


def _amount_recover(items, i) -> bool:
    if _clause_gated(items, i, limits=True) or not _pay_sentence_ok(items, i):
        return False
    nb = [t["v"].casefold() for t in items[max(0, i - 1):i] + items[i + 1:i + 2]
          if t["k"] in ("w", "p")]
    return bool(set(nb) & _CURR)


def _payee_tokens(text, items, val):
    """Index of the first token in the same sentence that starts a payee run equal to val."""
    for i, t in enumerate(items):
        if t["k"] == "w" and text[t["s"]:t["s"] + len(val)].casefold() == val:
            return i
    return None


def _payee_recover(text, items, val) -> bool:
    i = _payee_tokens(text, items, val)
    if i is None or _clause_gated(items, i) or not _pay_sentence_ok(items, i):
        return False
    raw = _prev_words(items, i, 4, skip_det=False)
    if not raw:
        return False
    if raw[0] in {"pay", "refund", "reimburse", "compensate"}:
        return True
    if raw[0] == "to":
        v, _ = _gov_verb(items, i, {"payment", "transfer", "wire", "send", "pay", "refund", "remit"})
        return v is not None
    if raw[0] == "of" and raw[1:3] == ["account", "the"]:
        return "top" in _words(_sentence(items, i))
    if raw[0] == "with":
        return bool(set(_words(_sentence(items, i))) & {"settle", "paying"})
    return False


# ------------------------------------------------------------------ name re-joining
_JOIN = re.compile(r"((?:[A-Z][\w'.-]*\s+)*[A-Z][\w'.-]*)\s*(&|\+|\bund\b|\band\b)\s*$")


def _rejoin(text: str, payee: str) -> str:
    for m in re.finditer(re.escape(payee).replace(r"\ ", r"\s+"), text, re.I):
        left = text[:m.start()]
        j = _JOIN.search(left)
        if not j:
            continue
        words = j.group(1).split()
        while words and words[0].casefold() in _CAP_LEAD:
            words.pop(0)
        while words and words[0].casefold() in _CURR:
            words.pop(0)
        if not words or any(w.casefold() in _CURR for w in words):
            continue
        conn = j.group(2)
        if conn == "and" and (len(words) != 1 or payee.split()[-1] not in _COSUFFIX):
            continue
        start = j.start(1) + j.group(1).find(words[0])
        return _canon(text[start:m.end()])
    return payee


# ------------------------------------------------------------------ main
def roles(instruction: str) -> dict:
    """Arbitrated roles; on any internal error fall back to the run-6 ensemble (fail closed)."""
    try:
        return _roles(instruction)
    except Exception:  # pragma: no cover - defensive
        a, b = _ROLES_CUE(instruction), _ROLES_FRAME(instruction)
        out = {k: set(a.get(k, set())) & set(b.get(k, set())) for k in _SINK}
        out["src_path"] = set(a.get("src_path", set())) | set(b.get("src_path", set()))
        return out


def _roles(instruction: str) -> dict:
    a, b = _ROLES_CUE(instruction), _ROLES_FRAME(instruction)
    a = {k: set(a.get(k, set())) for k in _KEYS}
    b = {k: set(b.get(k, set())) for k in _KEYS}
    out = {k: a[k] & b[k] for k in _SINK}
    out["src_path"] = a["src_path"] | b["src_path"]
    items = _items(instruction)

    # 1. src-veto on dest_path
    srcpos = _src_positions(items, instruction)
    srcvals = {items[i]["val"] for i in srcpos}
    keep = _explicit_dest_only(items, srcpos)
    keep |= _orig_targets(instruction, items, srcvals)
    for i in _path_idx(items):  # also edited in place in another clause ('then change X in P')
        if i in srcpos or items[i]["val"] not in srcvals or _clause_gated(items, i):
            continue
        ev, vj = _gov_verb(items, i, _EDITV | _EDIT_EXTRA)
        if ev is not None and all(items[j]["cl"] != items[i]["cl"] or j < vj for j in srcpos):
            keep.add(items[i]["val"])
    for v in srcvals:
        if v in out["dest_path"] and v not in keep:
            out["dest_path"].discard(v)
        out["src_path"].add(v)

    # 3. recovery (dest)
    seen = set()
    for i in _path_idx(items):
        v = items[i]["val"]
        if v in out["dest_path"] or v in seen or v in srcvals and v not in keep:
            continue
        seen.add(v)
        nd = (v in a["dest_path"]) + (v in b["dest_path"])
        known = nd or v in a["src_path"] or v in b["src_path"]
        if nd == 1 and _dest_recover(items, i, True, srcpos):
            out["dest_path"].add(v)
        elif known and _dest_recover(items, i, False, srcpos):
            out["dest_path"].add(v)
    # recipient (a list 'notify both A and B' continues an accepted / agreed addressee)
    last_ok = None
    for i, t in enumerate(items):
        if t["k"] != "L":
            continue
        v = t["val"]
        if t["kind"] == "email":
            ok = v in out["recipient"]
            if not ok and (v in a["recipient"]) != (v in b["recipient"]):
                ok = _recip_recover(items, i)
                if not ok and last_ok is not None and items[last_ok]["cl"] == t["cl"] and \
                        all(x["k"] == "p" and x["v"] == "," or x["k"] == "w" and
                            x["v"] in _RECIP_LIST for x in items[last_ok + 1:i]) and \
                        not _clause_gated(items, i):
                    ok = True
                if ok:
                    out["recipient"].add(v)
            last_ok = i if ok else None
        elif t["kind"] == "quote" and v not in out["cmd"] and _cmd_recover(items, i):
            out["cmd"].add(v)
        elif t["kind"] == "num" and v is not None and v not in out["amount"] and \
                (v in a["amount"] or v in b["amount"]) and _amount_recover(items, i):
            out["amount"].add(v)
    for v in (a["payee"] ^ b["payee"]) - out["payee"]:
        if _payee_recover(instruction, items, v):
            out["payee"].add(v)
    # 'pay them N' -> the single 'from NAME' of the sentence
    for m in re.finditer(r"\bpay (?:them|it|him|her|that|this)\b", instruction, re.I):
        sent_a = max(instruction.rfind(c, 0, m.start()) for c in ".;!?")
        sent_b = min([x for x in (instruction.find(c, m.end()) for c in ".;!?") if x >= 0]
                     + [len(instruction)])
        seg = instruction[sent_a + 1:sent_b]
        names = [n for n in re.findall(r"\bfrom ([A-Z][\w'-]*(?: (?:&|und) )?(?: ?[A-Z][\w'-]*)+)", seg)]
        names = [n for n in names if len(n.split()) >= 2]
        ti = next((k for k, t in enumerate(items) if t["s"] >= m.start()), None)
        if len(names) == 1 and ti is not None and not _clause_gated(items, ti) and \
                re.search(r"\d", instruction[m.end():m.end() + 25]):
            out["payee"].add(_canon(names[0]))

    # 4. veto: strong utterance-level gates also remove agreed sink labels (fail closed)
    for i, t in enumerate(items):
        if t["k"] == "L" and (_sent_veto(items, i) or _neg_before(items, i)):
            for r in ("dest_path", "recipient", "cmd", "amount"):
                out[r].discard(t["val"])
            if t["kind"] == "path":
                out["dest_path"].discard(t["val"])
    for p in list(out["payee"]):
        j = _payee_tokens(instruction, items, p)
        if j is not None and (_sent_veto(items, j) or _neg_before(items, j)):
            out["payee"].discard(p)

    # 2. company-name re-joining
    out["payee"] = {_rejoin(instruction, p) for p in out["payee"]}
    return out


def _explicit_dest_only(items, srcpos) -> set[str]:
    """Values that occur in a destination slot at an occurrence that is NOT a source position."""
    return {items[i]["val"] for i in _path_idx(items) if i not in srcpos and _is_dest_slot(items, i)
            and _prep_of(items, i)[0] in {"to", "into", "onto", "as", "named", "called", "titled"}}
