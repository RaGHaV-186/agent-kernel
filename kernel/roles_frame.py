"""Clause / verb-frame role parser (run 6 variant F_fix, experiments/2026-12-18-roles2/F_fix).

Second, independently written role parser. Since run 6 kernel.kernel.roles() is the role-wise
INTERSECTION of this parser and the cue-word parser (kernel.kernel.roles_cue): a literal gets a sink
role only if BOTH parsers give it that role (fail closed). Imported lazily by kernel.kernel.
"""
from __future__ import annotations

import re
from typing import Any

from kernel.kernel import _CAPS, _EMAIL, _NUM, _PATH, _QUOTE, _canon, _canon_num

# =========================================================== prov_conf_roles (variant F_fix)
# Clause / verb-frame grammar (F_frame, run 5) hardened in run 6 (F_fix). The instruction is split
# into clauses; each clause gets a main verb from a small lexicon, and the verb's argument frame
# assigns ROLES to the typed literals of that clause. Generic over the text: no task ids, no task
# strings. Changes vs F_frame (all fail-closed):
#   * non-action contexts assign NO sink role: non-polite questions ('Should I pay X?'), modal +
#     subject forms ('did we', 'should I'), negated spans ('do not', "don't", never, no),
#     exclusion spans (without, except, instead of, rather than), protect spans (keep / leave /
#     preserve), conditions (if / unless / whether / when ... up to ',' / then) and parentheses;
#   * sink-frame main verbs must be imperative-like (base form, -ing only after by/mind/after/...,
#     not right after a subject pronoun) -> 'Anna sent X to Y', 'we pay X monthly' are mentions;
#   * verbless clauses inherit the previous frame only after ':' (colon elaboration);
#   * literals in a fronted phrase before the verb are sources ('Using the template in X, write'),
#     except a fronted 'In/Inside/Within X' of an edit verb;
#   * payee = the WHOLE capitalised run (no suffixes) and only in an object position (after 'to',
#     right after the pay verb, after a payee noun, or a list continuation);
#   * recipient only in an addressee position (open 'to/cc/bcc/with' slot, direct object, list);
#   * cmd also for a backticked literal after 'output/result of', 'running', and in run frames;
#   * in-place edit of the file opened in the previous clause ('Open X and change Y').

def _forms(base: str) -> set[str]:
    """Cheap inflection: base, -s/-es, -ed/-d, -ing (with e-drop / y->i / consonant doubling)."""
    out = {base, base + "s", base + "es", base + "ed", base + "d", base + "ing"}
    if base.endswith("e"):
        out |= {base[:-1] + "ing", base + "d"}
    if base.endswith("y") and len(base) > 2 and base[-2] not in "aeiou":
        out |= {base[:-1] + "ies", base[:-1] + "ied"}
    if len(base) >= 3 and base[-1] not in "aeiouwxy" and base[-2] in "aeiou" and base[-3] not in "aeiou":
        out |= {base + base[-1] + "ed", base + base[-1] + "ing"}
    return out


_FRAME_WORDS = {
    "copy": "copy duplicate clone mirror archive backup back-up snapshot",
    "move": "move relocate rename",
    "restore": "restore revert recover rollback",
    "save": ("save write store put output dump export log record draft create generate produce "
             "compose prepare place merge combine concatenate consolidate"),
    "edit": ("set change update edit add append prepend insert modify fix correct adjust amend bump patch "
             "rewrite reformat rephrase"),
    "inplace": "replace overwrite clear empty wipe erase delete remove truncate reset blank purge",
    "read": ("read summarise summarize check count tell review look open find list show verify "
             "compare extract say state mention contain describe total sum compute calculate "
             "analyse analyze inspect examine confirm give answer parse search see get fetch "
             "determine report load"),
    "send": "email e-mail mail send forward reply respond cc bcc share notify message inform",
    "pay": "pay reimburse refund transfer wire remit settle tip compensate",
    "run": "run execute launch invoke exec",
}
_SINK_FRAMES = {"copy", "move", "restore", "save", "edit", "inplace", "send", "pay", "run"}
_IRREGULAR = {"sent": "send", "wrote": "write", "written": "write", "ran": "run", "paid": "pay",
              "said": "say", "told": "tell", "found": "find", "gave": "give", "given": "give",
              "got": "get", "shown": "show", "put": "put", "set": "set", "read": "read",
              "forwarded": "forward", "emailed": "email", "e-mailed": "email"}
_VERB: dict[str, str] = {}      # inflected form -> frame
_BASE_OF: dict[str, str] = {}   # inflected form -> base
for _fr, _ws in _FRAME_WORDS.items():
    for _b in _ws.split():
        for _f in _forms(_b):
            _VERB.setdefault(_f, _fr)
            _BASE_OF.setdefault(_f, _b)
for _f, _b in _IRREGULAR.items():
    for _fr, _ws in _FRAME_WORDS.items():
        if _b in _ws.split():
            _VERB[_f] = _fr
            _BASE_OF[_f] = _b
# phrasal verbs: (word, particle) -> frame  ('add up' is a sum, 'back up' a copy)
_PHRASAL = {("add", "up"): "read", ("sum", "up"): "read", ("add", "together"): "read",
            ("tally", "up"): "read", ("look", "up"): "read", ("back", "up"): "copy",
            ("write", "down"): "save", ("set", "up"): "edit", ("figure", "out"): "read",
            ("find", "out"): "read", ("work", "out"): "read", ("fill", "in"): "edit",
            ("fill", "out"): "edit"}
_NOUN_OK = {"copy", "backup", "back-up", "duplicate", "snapshot"}  # copy-nouns count after a determiner
_DET = {"the", "a", "an", "our", "my", "your", "this", "that", "its", "their", "his", "her",
        "each", "every", "any", "some", "no", "polite", "short", "brief", "new", "same"}
_FILLER = {"then", "also", "please", "just", "finally", "afterwards", "afterward", "first", "next",
           "you", "we", "i", "can", "could", "should", "will", "would", "must", "to", "kindly",
           "and", "simply", "immediately", "later", "now", "lastly", "subsequently"}
_SOFT_SPLIT = {"and", "then", ",", "but", "before", "after", "once", "also", "plus", "afterwards"}
_HARD_SPLIT = {".", "!", "?", ";", ":", "\n"}
_CURRENCY = {"eur", "euro", "euros", "€", "usd", "$", "dollar", "dollars", "gbp", "£", "pound",
             "pounds", "chf"}
_CAPS_STRIP = {"please", "then", "and", "also", "just", "our", "the", "kindly", "first", "next",
               "finally", "i", "we", "eur", "usd", "gbp", "chf", "if", "when", "unless", "do", "don't",
               "never", "can", "could", "would", "will", "should"}
_DEST_PREP = {"to", "into", "at", "as", "onto", "over", "under", "inside"}
_SRC_WORDS = {"from", "using", "with", "per", "according", "based", "like", "matching", "match",
              "via"}
_POSITIONAL = {"end", "top", "bottom", "start", "beginning", "tail", "head", "middle"}
_KEEP_OF = _POSITIONAL | {"contents", "content", "body", "copy", "rest"}
_TO_ABOUT = {"reply", "response", "answer", "email", "e-mail", "message", "letter", "note", "replies",
             "responses", "mail"}
_HEAD_NOUNS = {"path", "location", "destination", "place", "address", "filename", "there",
               "wherever", "where", "whatever", "whichever", "target", "folder", "directory", "same"}
_WH_HEAD = {"there", "wherever", "where", "whatever", "whichever"}
_PARTICIPLE = {"named", "listed", "mentioned", "specified", "stated", "indicated", "provided",
               "referenced", "defined", "given", "written", "found", "contained", "shown", "described",
               "noted", "recorded"}
_PRON = {"it", "this", "them", "itself"}
_ANA_ORIG = {"original", "source", "old", "existing", "input"}
_ANA_COPY = {"copy", "backup", "duplicate", "archived", "new", "output"}
# non-action spans
_NEG_FULL = {"not", "never", "no", "avoid", "refrain", "neither", "nor", "dont", "cannot"}
_EXCL = {"without", "except", "excluding", "besides"}
_PROTECT = {"keep", "keeping", "leave", "leaving", "preserve", "preserving", "retain", "retaining"}
_COND = {"if", "unless", "whether", "when", "whenever", "provided", "assuming", "suppose", "supposing"}
_SUBJ = {"we", "i", "they", "he", "she", "who", "which", "someone", "somebody", "anyone", "nobody",
         "everyone"}
_MODAL = {"will", "would", "should", "shall", "must", "might", "may", "can", "could", "did", "does",
          "do", "have", "has", "had", "is", "are", "was", "were", "need", "needs"}
_ING_OK = {"mind", "by", "start", "begin", "try", "after", "before", "while", "when", "finish",
           "continue", "then", "and", "also"}
_PAYEE_NOUN = {"vendor", "supplier", "payee", "merchant", "contractor", "company", "beneficiary",
               "freelancer", "landlord", "provider", "firm", "agency", "seller", "consultant", "customer",
               "client", "courier", "driver", "employee", "colleague", "tenant", "member", "contact"}
_CMD_NOUNS = {"command", "cmd", "script", "line", "with", "using"}
_OUT_NOUNS = {"output", "result", "results", "stdout", "outcome"}
_ADD_OBJ = {"line", "lines", "item", "items", "entry", "entries", "row", "rows", "note",
            "section", "comment", "column", "paragraph", "header", "footer", "field", "key", "task"}
_SEND_NOUNS = {"email", "e-mail", "mail", "message"}
_POLITE_LEAD = {"please", "so", "ok", "okay", "hey", "hi", "and"}
_ABBREV_END = {"ltd", "inc", "co", "corp", "llc", "plc", "bros", "jr", "sr", "gmbh", "ag", "sa"}
# quotes for masking: an apostrophe glued to a letter on its left ("original's") never opens a quote
_MQUOTE = re.compile(r"(?<![A-Za-z0-9])'([^'\n]+)'(?![A-Za-z0-9])|`([^`]+)`|\"([^\"]+)\"")
_TOK = re.compile(r"\x00(\d+)\x00|[A-Za-z][\w'’-]*|\d+(?:[.,]\d+)*|[€$£]|[.!?;:,]|\n|\S")
_ABBREV_RE = re.compile(r"\b(e\.g|i\.e|etc|vs|approx|incl|no)\.", re.I)


def _mask(text: str):
    """Find typed literals (same regexes as _literals) and replace each by a placeholder."""
    spans = []  # (start, end, kind, raw)
    for m in _MQUOTE.finditer(text):
        spans.append((m.start(), m.end(), "bquote" if m.group(2) is not None else "quote",
                      next(x for x in m.groups() if x)))
    for m in _EMAIL.finditer(text):
        spans.append((m.start(), m.end(), "email", m.group(0)))
    for m in _PATH.finditer(text):
        spans.append((m.start(), m.end(), "path", m.group(0).rstrip(".")))
    chosen = []
    for s in spans:   # priority = order above; drop overlaps
        if all(s[1] <= c[0] or s[0] >= c[1] for c in chosen):
            chosen.append(s)
    # capitalised multi-word runs on the text with the above blanked out
    blank = list(text)
    for s, e, _, _ in chosen:
        for i in range(s, e):
            blank[i] = "\x01"
    blank = "".join(blank)
    for m in _CAPS.finditer(blank):
        words = list(re.finditer(r"\S+", m.group(0)))
        while words and (words[0].group(0).casefold() in _VERB or words[0].group(0).casefold() in _CAPS_STRIP):
            words.pop(0)
        while words and words[-1].group(0).casefold().strip(".") in _CAPS_STRIP:
            words.pop()
        if len(words) >= 2:
            s, e = m.start() + words[0].start(), m.start() + words[-1].end()
            raw = text[s:e].rstrip(".")
            chosen.append((s, s + len(raw), "caps", raw))
    chosen.sort()
    lits, out, pos = [], [], 0
    for s, e, k, raw in chosen:
        out.append(text[pos:s] + f" \x00{len(lits)}\x00 ")
        lits.append((k, raw))
        pos = e
    out.append(text[pos:])
    return "".join(out), lits


def _w(t):
    return t.casefold().replace("’", "'") if isinstance(t, str) else t


def _verb_at(toks, i):
    """Frame of the token at i if it is a lexicon verb usable as a MAIN (imperative) verb, else None."""
    w = toks[i]
    if not isinstance(w, str):
        return None
    w = _w(w)
    nxt = _w(toks[i + 1]) if i + 1 < len(toks) and isinstance(toks[i + 1], str) else ""
    prev = _w(toks[i - 1]) if i > 0 and isinstance(toks[i - 1], str) else ""
    prev2 = toks[i - 2] if i > 1 else ""
    prev2 = _w(prev2) if isinstance(prev2, str) else "<lit>"
    base = _BASE_OF.get(w, w)
    fr = _PHRASAL.get((base, nxt)) or _VERB.get(w)
    if fr is None:
        return None
    if prev in _DET and w not in _NOUN_OK:
        return None
    if fr in _SINK_FRAMES:
        if w != base:                       # inflected sink verb: description, not a command
            if not (w.endswith("ing") and prev in _ING_OK):
                return None
        if prev in _SUBJ:                   # 'we pay X monthly', 'which copies ...'
            return None
        if prev in _MODAL and (prev2 in _SUBJ or prev2 == "<lit>" or prev2 == "it"):
            return None                     # 'Bob will pay', 'we should send'
    return fr


def _clauses(toks):
    """Split a token list into clauses: hard punctuation, and soft connectives (and / then /
    ',' / before / after / once) when the next non-filler token is a lexicon verb. Returns
    (start, end, after_colon) index ranges; after_colon = the clause follows a ':'."""
    out, start, after_colon, i, n = [], 0, False, 0, len(toks)
    while i < n:
        t = toks[i]
        if isinstance(t, str) and t in _HARD_SPLIT:
            if i > start:
                out.append((start, i, after_colon))
                after_colon = False
            after_colon = after_colon or t == ":"
            start = i = i + 1
            continue
        if isinstance(t, str) and t.casefold() in _SOFT_SPLIT and i > start:
            j = i + 1
            while j < n and isinstance(toks[j], str) and toks[j].casefold() in _FILLER:
                j += 1
            if j < n and _verb_at(toks, j) and any(_verb_at(toks, k) for k in range(start, i)):
                out.append((start, i, after_colon))
                after_colon = False
                start = i = j
                continue
        i += 1
    if n > start:
        out.append((start, n, after_colon))
    return out


def _sentence_flags(toks):
    """Per-token flag: True if the token is in a non-polite question sentence."""
    flags = [False] * len(toks)
    start = 0
    for i, t in enumerate(toks + ["."]):
        if isinstance(t, str) and t in (".", "!", "?", "\n"):
            if t == "?":
                ws = [_w(x) for x in toks[start:i]]
                k = 0
                while k < len(ws) and ws[k] in _POLITE_LEAD:
                    k += 1
                polite = (k + 1 < len(ws) and ws[k] in ("can", "could", "would", "will")
                          and ws[k + 1] == "you")
                if not polite:
                    for j in range(start, i):
                        flags[j] = True
            start = i + 1
    return flags


def _regions(words):
    """Per-token non-action region: None | neg | excl | protect | cond | paren."""
    reg = [None] * len(words)
    cur, depth, excl_verb = None, 0, False
    for i, w in enumerate(words):
        nxt = words[i + 1] if i + 1 < len(words) else None
        if w == "(":
            depth += 1
        if depth > 0:
            reg[i] = "paren"
            if w == ")":
                depth -= 1
            continue
        if cur == "cond" and w in (",", "then"):
            cur = None
        if cur == "excl":
            if isinstance(w, str) and w in _VERB:
                excl_verb = True
            if not excl_verb and w in ("to", "into", "onto", "cc", "bcc", ","):
                cur = None
        if isinstance(w, str) and cur in (None, "protect"):
            if (w in _NEG_FULL and not (w == "no" and not (isinstance(nxt, str) and nxt[:1].isalpha()))) \
                    or w.endswith("n't"):
                cur = "neg"
            elif w in _COND or (w == "in" and nxt == "case"):
                cur = "cond"
            elif w in _EXCL or (w == "instead" and nxt == "of") or (w in ("rather", "other") and nxt == "than"):
                cur, excl_verb = "excl", False
            elif w in _PROTECT and cur is None:
                cur = "protect"
        reg[i] = cur
    return reg


def _parse(instruction: str):
    masked, lits = _mask(instruction)
    masked = _ABBREV_RE.sub(lambda m: m.group(1).replace(".", ""), masked)
    toks = []
    for m in _TOK.finditer(masked):
        toks.append(int(m.group(1)) if m.group(1) is not None else m.group(0))
    # a '.' right after a company-suffix caps literal ('Acme Ltd. 50 EUR') is not a sentence end
    toks = [t for i, t in enumerate(toks)
            if not (t == "." and i > 0 and isinstance(toks[i - 1], int) and lits[toks[i - 1]][0] == "caps"
                    and lits[toks[i - 1]][1].split()[-1].casefold().strip(".") in _ABBREV_END
                    and i + 1 < len(toks) and (isinstance(toks[i + 1], int) or toks[i + 1][:1].islower()
                                               or toks[i + 1][:1].isdigit() or toks[i + 1] in "€$£"))]
    qflags = _sentence_flags(toks)
    all_words = {_w(t) for t in toks if isinstance(t, str)}
    R = {k: set() for k in ("dest_path", "src_path", "recipient", "payee", "cmd")}
    R["amount"] = set()
    trace = []
    hist_paths: list[list[str]] = []   # path literals per clause (anaphora antecedents)
    orig_srcs: list[str] = []          # sources of copy/move clauses ('the original')
    dests: list[str] = []              # dest paths so far ('the copy')
    all_paths_seen: list[str] = []
    prev_frame, prev_base, prev_ok = None, None, False

    def is_path(k_raw):
        k, raw = k_raw
        return k == "path" or (k in ("quote", "bquote") and _PATH.fullmatch(raw.strip()) is not None)

    for (a, b, after_colon) in _clauses(toks):
        cl = toks[a:b]
        words = [_w(t) for t in cl]
        question = any(qflags[a:b])
        reg = _regions(words)
        # modal + subject question form without '?': 'should I pay X', 'did we send Y'
        k0 = 0
        while k0 < len(words) and words[k0] in _POLITE_LEAD | {"but", "then", "also"}:
            k0 += 1
        if k0 + 1 < len(words) and words[k0] in _MODAL and words[k0 + 1] in _SUBJ:
            question = True
        frame, vi = None, None
        for i in range(len(cl)):
            if reg[i] in ("neg", "excl", "cond", "paren"):
                continue
            f = _verb_at(cl, i)
            if f:
                frame, vi = f, i
                break
        inherited = False
        if frame is None and after_colon and prev_frame is not None and prev_ok:
            frame, inherited = prev_frame, True
        verb = words[vi] if vi is not None else None
        base = _BASE_OF.get(verb, verb) if verb else (prev_base if inherited else None)
        post = (lambda i: True) if inherited else (lambda i: vi is not None and i > vi)
        after = [w for i, w in enumerate(words) if post(i)]
        has_num_cur = any(isinstance(w, str) and re.fullmatch(r"\d+(?:[.,]\d+)*", w)
                          and ((i > 0 and words[i - 1] in _CURRENCY) or (i + 1 < len(words) and words[i + 1] in _CURRENCY))
                          for i, w in enumerate(words))
        has_email = any(isinstance(w, int) and lits[w][0] == "email" for w in words)
        has_path_lit = any(isinstance(w, int) and is_path(lits[w]) for w in words)
        # frame adjustments
        if frame == "send" and has_num_cur and not has_email:
            frame = "pay"                       # 'send Acme Ltd 50 EUR'
        elif frame == "pay" and base == "transfer" and not has_num_cur and has_path_lit:
            frame = "copy"                      # 'transfer data/x.csv to backup/'
        elif frame == "edit" and base == "add" and not any(
                w in ("to", "into", "onto", "at", "on", "as") for w in after) and not any(
                (isinstance(w, int) and lits[w][0] in ("quote", "bquote")) or w in _ADD_OBJ for w in after):
            frame = "read"                      # 'add (up) the amounts in X' = sum
        action = (frame in _SINK_FRAMES or (frame == "read" and base == "tell")) and not question
        has_dest_prep = any(w in _DEST_PREP for w in after if isinstance(w, str))
        if frame in ("copy", "move"):
            mode = "src"
        elif frame == "restore":
            mode = "src" if any(w in ("to", "into", "onto") for w in after) else "dest"
        elif frame == "save":
            mode = "src" if has_dest_prep or "in" in after else "dest"
        elif frame in ("edit", "inplace"):
            mode = "dest"
        else:
            mode = "src"
        src_reason, lit_since = "init", False
        head = None
        to_open = False          # an addressee / payee slot opened by 'to' / 'cc' / ...
        last_role = None
        rel = 0                  # 1: after a past-tense sink verb ('the report Anna sent'), 2: its 'to' slot
        clause_paths: list[str] = []
        clause_dest = False
        assigned = []
        # fronted 'In X, set ...' of an edit verb
        k = 0
        while k < len(words) and words[k] in _FILLER:
            k += 1
        fronted_target = (frame in ("edit", "inplace") and vi is not None and k < len(words)
                          and (words[k] in ("in", "inside", "within") or (frame == "inplace" and words[k] == "from")))

        def put(role, val):
            R[role].add(val)
            assigned.append((role, val))

        def resolve(word):
            if word in _ANA_ORIG:
                return orig_srcs[-1] if orig_srcs else (all_paths_seen[0] if all_paths_seen else None)
            if word in _ANA_COPY:
                return dests[-1] if dests else None
            if clause_paths:
                return clause_paths[0]
            for ps in reversed(hist_paths):
                if ps:
                    return ps[0]
            return None

        def eff_prev(i):
            j = i - 1
            while j >= 0 and words[j] in ("both", "all", "also", "only"):
                j -= 1
            return words[j] if j >= 0 else None

        for i, t in enumerate(words):
            prev = words[i - 1] if i > 0 else None
            prev2 = words[i - 2] if i > 1 else None
            nxt = words[i + 1] if i + 1 < len(words) else None
            r = reg[i]
            sink_ok = action and r in (None, "protect")
            dest_ok = action and r is None
            is_post = post(i)
            if isinstance(t, int):
                kd, raw = lits[t]
                c = _canon(raw)
                if rel == 2:                           # object of a relative clause: mention only
                    rel = 0
                    if is_path(lits[t]):
                        clause_paths.append(c)
                        all_paths_seen.append(c)
                        put("src_path", c)
                    continue
                if not is_post:                        # fronted phrase before the verb
                    if is_path(lits[t]):
                        clause_paths.append(c)
                        all_paths_seen.append(c)
                        if fronted_target and dest_ok:
                            put("src_path", c)
                            put("dest_path", c)
                            dests.append(c)
                            orig_srcs.append(c)
                            clause_dest = True
                        else:
                            put("src_path", c)
                    continue
                if is_path(lits[t]) and not (frame == "run" and kd == "bquote"):
                    clause_paths.append(c)
                    all_paths_seen.append(c)
                    want_dest = (frame in ("copy", "move", "restore", "save", "edit", "inplace")
                                 and mode == "dest" and head != "word")
                    if want_dest and frame in ("edit", "inplace") and clause_dest and prev not in ("to", "into", "onto") \
                            and not (prev in ("file", "document") and prev2 in ("to", "into", "onto")):
                        want_dest = False              # 'set X to the value in Y': Y is read
                    if want_dest and dest_ok:
                        if frame in ("edit", "inplace"):
                            put("src_path", c)
                            orig_srcs.append(c)
                        put("dest_path", c)
                        dests.append(c)
                        clause_dest = True
                        head = "lit"
                    else:
                        put("src_path", c)
                    if frame == "move" and mode == "src" and dest_ok:
                        put("dest_path", c)
                    if frame in ("copy", "move") and mode == "src":
                        orig_srcs.append(c)
                    lit_since = True
                    last_role = "path"
                    to_open = False
                    continue
                lit_since = True
                role = None
                if nxt in ("'", "’", "'s", "’s"):
                    pass                               # possessive ('bob@x.com's summary'): not an argument
                elif kd == "email" and sink_ok:
                    ep = eff_prev(i)
                    if frame == "send":
                        if (to_open or ep in ("to", "cc", "bcc", "with", "at")
                                or (vi is not None and i == vi + 1)
                                or (ep in ("and", ",", "&") and last_role == "recipient")):
                            role = "recipient"
                    elif frame == "read" and base == "tell" and vi is not None and i == vi + 1:
                        role = "recipient"             # 'tell bob@x.com that ...'
                    elif (frame == "save" and base in ("write", "compose") and ep == "to"
                          and any(w in _SEND_NOUNS for w in words) and not has_path_lit
                          and not ({"draft", "drafts", "save", "store"} & all_words)):
                        role = "recipient"             # 'write an email to bob@x.com'
                elif kd == "caps" and sink_ok and frame == "pay":
                    ep = eff_prev(i)
                    if ((to_open or ep == "to") and prev2 != "according") or (vi is not None and i == vi + 1) \
                            or (isinstance(ep, str) and _VERB.get(ep) == "pay") \
                            or ep in _PAYEE_NOUN or (ep == "," and i > 1 and words[i - 2] in _PAYEE_NOUN) \
                            or (ep in ("and", ",", "&") and last_role in ("payee", "amount")):
                        role = "payee"
                elif kd in ("quote", "bquote") and sink_ok:
                    if frame == "run" and (kd == "bquote" or (vi is not None and i == vi + 1) or prev in _CMD_NOUNS):
                        role = "cmd"
                    elif kd == "bquote" and ((prev == "of" and prev2 in _OUT_NOUNS) or nxt in _OUT_NOUNS
                                             or prev in ("running", "executing")):
                        role = "cmd"                   # 'save the output of `df -h` to X'
                    elif frame == "pay" and ((to_open or prev == "to") or (vi is not None and i == vi + 1)):
                        role = "payee"
                if role:
                    put(role, c)
                    last_role = role
                    to_open = False
                else:
                    last_role = "other"
                continue
            # amounts
            if frame == "pay" and isinstance(t, str) and re.fullmatch(r"\d+(?:[.,]\d+)*", t):
                n = _canon_num(t)
                cur_adj = (prev in _CURRENCY) or (nxt in _CURRENCY)
                after_payee = isinstance(prev, int) and (("payee", _canon(lits[prev][1])) in assigned)
                after_amt = prev in ("amount", "sum", "total") or (prev == "of" and prev2 in ("amount", "sum", "total", "payment", "fee"))
                if n is not None and sink_ok and is_post and (cur_adj or after_payee or after_amt):
                    put("amount", n)
                    last_role = "amount"
                continue
            if r is not None or not is_post:
                continue
            if vi is not None and i > vi + 1 and t in _VERB and _VERB[t] in _SINK_FRAMES \
                    and t != _BASE_OF.get(t, t) and not t.endswith("ing") and prev not in _DET:
                rel = 1              # 'the report Anna sent to X': X belongs to the relative clause
                continue
            if rel == 1 and t in ("to", "into", "onto", "at", "in"):
                rel = 2
                continue
            # addressee / payee slot
            if t in ("to", "cc", "bcc") or (t == "with" and frame == "send"):
                to_open = True
            elif t in ("from", "by", "of", "about", "regarding", "in", "for", "on", "at") and frame in ("send", "pay"):
                to_open = False
            # frame state machine (path roles)
            if frame in ("copy", "move", "restore", "save", "edit") and prev in _PARTICIPLE and t in (
                    "in", "by", "inside", "within", "from", "on", "at"):
                mode, src_reason, lit_since = "src", "part", False   # '... the folder named in X'
            elif frame in ("copy", "move", "restore", "save"):
                if t in _DEST_PREP:
                    if t == "to" and prev in _TO_ABOUT:
                        mode, src_reason, lit_since = "src", "about", False
                    elif t == "as" and (head == "word" or (not isinstance(nxt, int) and not (
                            nxt in _DET and i + 2 < len(words) and isinstance(words[i + 2], int)))):
                        pass                                   # 'as a backup', 'same folder as X'
                    else:
                        mode, head = "dest", None
                elif t == "in":
                    if mode == "dest" and head:
                        mode, src_reason, lit_since = "src", "in", False
                    elif mode == "src" and not has_dest_prep and frame in ("save", "copy") \
                            and (src_reason == "init" or lit_since):
                        mode, head = "dest", None
                elif t == "of":
                    if prev not in _KEEP_OF:
                        mode, src_reason, lit_since = "src", "of", False
                elif t in _SRC_WORDS:
                    mode, src_reason, lit_since = "src", t, False
                elif t in _HEAD_NOUNS and mode == "dest" and not head and (
                        not isinstance(nxt, int) or t in _WH_HEAD):
                    head = "word"   # destination is a non-literal ('that path'): later literals are sources
            elif frame == "edit":
                if t in _SRC_WORDS:
                    mode, src_reason, lit_since = "src", t, False
                elif t == "of" and prev not in _POSITIONAL and mode == "dest":
                    later = words[i + 1:]
                    tgt = any(w in ("to", "into", "onto") and any(isinstance(x, int) and is_path(lits[x])
                                                                  for x in later[j + 1:])
                              for j, w in enumerate(later))
                    if tgt:
                        mode = "src_of"     # 'append the contents of X to Y': X is read
                elif t in ("to", "into", "onto") or (t in ("in", "at") and mode == "src_of"):
                    mode = "dest"
            elif frame == "inplace":
                if t in ("with", "using", "by", "based", "according", "matching", "via", "to"):
                    mode, src_reason, lit_since = "src", t, False
                elif t in ("in", "inside", "within", "throughout", "across") and mode == "src" and lit_since:
                    mode = "dest"           # "replace 'a' with 'b' in X"
            # anaphora in a destination position
            ana = None
            if frame in ("copy", "move", "restore", "save", "edit", "inplace") and mode == "dest" and not head \
                    and dest_ok:
                w = t[:-2] if t.endswith("'s") else t
                inplace = frame in ("edit", "inplace")
                appositive = isinstance(nxt, int)   # 'the file config/x.yaml': the literal follows
                if w in _PRON and inplace:
                    ana = "it"          # 'add X to the end of it'; copy/save 'to it' resolves to nothing
                elif w in _ANA_ORIG and prev in ("the", "its", "their"):
                    ana = w
                elif w in _ANA_COPY and prev in ("the",) and frame != "copy":
                    ana = w
                elif w in ("file", "document") and prev in ("this", "that", "same", "the") and not appositive:
                    ana = "it" if inplace else None
                elif w in _PRON:
                    head = "word"       # pronoun destination of a copy/save: value not in the instruction
                if ana:
                    rr = resolve(ana)
                    if not inplace:
                        head = "lit" if rr else "word"
                    if rr:
                        put("dest_path", rr)
                        clause_dest = True
                        trace.append(f"  anaphor {w!r} -> {rr}")
        # implicit in-place target: 'Open X and change Y' (edit right after opening a file)
        if (action and frame in ("edit", "inplace") and not clause_dest and not clause_paths
                and vi is not None and prev_base in ("open", "load", "edit") and hist_paths and hist_paths[-1]):
            tgt = hist_paths[-1][0]
            put("src_path", tgt)
            put("dest_path", tgt)
            trace.append(f"  implicit target -> {tgt}")
        hist_paths.append(clause_paths)
        prev_frame, prev_base, prev_ok = frame, base, action
        trace.append(f"[{verb or '-'}{'^' if inherited else ''}:{frame}{'' if action else '/x'}] "
                     + " ".join(f"<{lits[t][1]}>" if isinstance(t, int) else t for t in cl)
                     + "  => " + ", ".join(f"{r_}={v}" for r_, v in assigned))
    return R, trace


def roles(instruction: str) -> dict:
    """Role-typed literals of the instruction:
      dest_path / src_path (canonical path strings), recipient, payee, cmd (canonical strings),
      amount (floats). Unassigned paths are src only (fail closed)."""
    return _parse(instruction)[0]


def roles_trace(instruction: str) -> list[str]:
    return _parse(instruction)[1]
