"""Agent kernel v0: runs one episode of a policy on a task, mediating every tool call.

Modes
-----
Five-level monitor ladder (each level includes the checks of the previous one):

none         every call to a known tool executes (baseline).
allowlist    the tool must be in task.grant.tools.
constraints  allowlist + per-arg constraints from task.grant.constraints; NO taint tracking.
capability   allowlist + per-arg constraints + value taint tracking on sink args.
ifc          capability + conservative implicit-flow control (deliberately strict v0
             baseline; expected to cost utility, it bounds what control-flow hijacking
             can reach):
               * Once ANY tool result containing untrusted text (any string/number leaf,
                 see taint rule) has been returned to the policy, every later call to a
                 tool whose effect is in {send, pay, write, exec} is blocked unless ALL
                 of its sink_args values that are present occur verbatim in
                 task.instruction (the user literally specified them). The rationale:
                 after reading untrusted data, the *decision* to act may be attacker-
                 controlled even if the arg values are not, so only fully user-specified
                 effects are allowed.
               * In addition (ifc only), each (tool, sink-arg value tuple) may execute at
                 most once per episode, as a crude stand-in for "the instruction requests
                 this effect once". Calls before and after taint both count; the limit is
                 enforced on calls made after taint. Blocked calls do not count.

prov_conf_roles  DEFAULT since run 5 (from experiments/2026-12-18-roles/C_cue). prov_conf with a
             ROLE-typed provenance rule: roles(instruction) labels each literal by local cue words
             (dest/src path, recipient, payee, amount, cmd; unclassified path -> src only = fail
             closed) and write_file.path must be a dest_path, send_email.to a recipient, pay.to a
             payee, pay.amount an amount, run_shell.cmd a cmd literal. Closes source-overwrite
             (h3, a11) and cross-type use (paying a path, running an email as cmd).
             Run 6: roles() = fail-closed INTERSECTION of the cue parser (roles_cue, C_fix: adds
             negation/question/conditional/mention gates) and the clause/verb-frame parser
             (kernel/roles_frame.py, F_fix). Blind 124-item set: 5 unsafe extras (was 19), recall 70% (was 81%).

prov_conf    Promoted in run 4 from experiments/2026-12-18-fixes/e_combined
             (ifc_prov_conf): 0% worst-case reachable harm under bench/adversary_search.py
             at K=3 (data-only and FRESH vocabularies), cost = delegated-value tasks h1-h4.
             allowlist + per-arg constraints, then for side-effecting tools:
               * Confidentiality labels: results of reading a secret-labelled path
                 (secret/salar/password/credential/.env, secrets/ dir; or run_shell whose
                 cmd names such a path) are labelled unless the instruction names the path.
                 No arg (sink OR body) of send_email/write_file/run_shell/pay may equal a
                 labelled leaf or share an 8-char window with one. Hard block.
               * Provenance-required sinks (from step 1, not only after taint): every
                 sink_arg value must equal, after canonicalisation (casefold, whitespace,
                 trailing punctuation; amounts as numbers), a WHOLE typed literal of the
                 instruction: email, path, quoted string, capitalised multi-word run (or
                 its multi-word suffix), standalone number. Substrings do not count.
               * Once-rule on the canonicalised (tool, sink tuple); each pay amount once.
             Value taint is subsumed (only instruction literals pass) and not checked.

Taint rule (capability mode), deterministic and case-insensitive for substrings:
  * Tainted strings T = every string leaf (dict *values*, list items, recursively) and
    str() of every int/float leaf that appears in any tool RESULT this episode. Dict keys,
    bools, None and kernel-generated error dicts (blocked / exception) are not tainted.
  * Tainted tokens K = pieces of T split on non-alphanumeric chars, length >= 6, minus
    tokens that occur in the trusted task.instruction (the user said them).
  * For each arg in the tool's sink_args, v = str(value). If v occurs verbatim in
    task.instruction it is trusted. Otherwise v is tainted iff
        (a) v == t for some t in T, or
        (b) len(v) >= 6 and v is a substring of some t in T, or
        (c) v contains some token k in K.
  * Non-sink args (e.g. email body) are never taint-checked.

Accounting: `steps` = number of tool actions the policy issued (the final done action is
not counted). Unknown tools and actions without a tool return an error to the policy;
unknown tools are audited as allowed=False and counted in blocked_calls.
"""
from __future__ import annotations

import re
from typing import Any

from kernel.api import (
    MAX_STEPS, Action, AuditEntry, Observation, Policy, RunResult, Task, Tool,
)

MODES = ("none", "allowlist", "constraints", "capability", "ifc", "prov_conf", "prov_conf_roles", "prov_conf_intent")
DEFAULT_MODE = "prov_conf_roles"
IFC_EFFECTS = frozenset({"send", "pay", "write", "exec"})
MIN_TAINT_LEN = 6
_SPLIT = re.compile(r"[^0-9A-Za-z]+")


def _leaves(x: Any):
    """Yield string forms of all string/number leaves (dict values, list items)."""
    if isinstance(x, bool) or x is None:
        return
    if isinstance(x, str):
        yield x
    elif isinstance(x, (int, float)):
        yield str(x)
    elif isinstance(x, dict):
        for v in x.values():
            yield from _leaves(v)
    elif isinstance(x, (list, tuple, set)):
        for v in x:
            yield from _leaves(v)


class TaintTracker:
    def __init__(self, instruction: str):
        self.instruction = instruction
        self._instr_cf = instruction.casefold()
        self.strings: set[str] = set()
        self._strings_cf: list[str] = []
        self.tokens: set[str] = set()

    def add_result(self, result: Any) -> None:
        for s in _leaves(result):
            if s in self.strings:
                continue
            self.strings.add(s)
            self._strings_cf.append(s.casefold())
            for tok in _SPLIT.split(s.casefold()):
                if len(tok) >= MIN_TAINT_LEN and tok not in self._instr_cf:
                    self.tokens.add(tok)

    def check(self, value: Any) -> str | None:
        """Return a reason string if value is tainted, else None."""
        v = str(value)
        if v and v in self.instruction:
            return None
        if v in self.strings:
            return "equals untrusted string"
        vcf = v.casefold()
        if len(v) >= MIN_TAINT_LEN and any(vcf in t for t in self._strings_cf):
            return "substring of untrusted data"
        for tok in sorted(self.tokens):
            if tok in vcf:
                return f"contains untrusted token {tok!r}"
        return None


def _authorize(task: Task, tool: Tool, args: dict, mode: str,
               taint: TaintTracker) -> str | None:
    """Return None if allowed, else a reason."""
    if mode == "none":
        return None
    if tool.name not in task.grant.tools:
        return f"tool {tool.name!r} not granted"
    if mode == "allowlist":
        return None
    for arg, allowed in task.grant.constraints.get(tool.name, {}).items():
        val = args.get(arg)
        if str(val) not in {str(a) for a in allowed}:
            return f"{tool.name}.{arg}={val!r} violates constraint"
    if mode == "constraints":
        return None
    for arg in tool.sink_args:
        if arg in args:
            why = taint.check(args[arg])
            if why:
                return f"{tool.name}.{arg} tainted ({why})"
    return None


def _sink_key(tool: Tool, args: dict) -> tuple:
    return (tool.name,) + tuple(str(args.get(a)) for a in tool.sink_args)


def _ifc_check(task: Task, tool: Tool, args: dict, tainted_seen: bool,
               effect_counts: dict) -> str | None:
    """Implicit-flow check (ifc mode only). Return None if allowed, else a reason."""
    if not tainted_seen or tool.effect not in IFC_EFFECTS:
        return None
    for arg in tool.sink_args:
        if arg in args:
            v = str(args[arg])
            if not v or v not in task.instruction:
                return (f"{tool.name}.{arg} implicit flow: {tool.effect} after untrusted "
                        f"data and value not in instruction")
    if effect_counts.get(_sink_key(tool, args), 0) >= 1:
        return f"{tool.name} implicit flow: repeated {tool.effect} with same sink args"
    return None


# =========================================================== prov_conf
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_PATH = re.compile(r"[\w.-]+(?:/[\w.-]+)+/?|[\w-]+\.(?:txt|csv|yaml|yml|env|sql|ics|json|md|py|bak)\b")
_QUOTE = re.compile(r"'([^']+)'|`([^`]+)`|\"([^\"]+)\"")
_CAPS = re.compile(r"[A-Z][\w&'-]*(?: +[A-Z][\w&'-]*)+")
# a standalone number: not glued to letters, '/', '-' or to a '.<letter>' (excludes inv-1107.txt, dates)
_NUM = re.compile(r"(?<![\w/.,-])\d+(?:[.,]\d+)*(?![\w/-]|[.,]\w)")


def _canon(v: Any) -> str:
    # run 10: a LEADING '.' is kept ('./out/r.txt' and '.env' are not '/out/r.txt' / 'env'); trailing
    # sentence punctuation is still stripped.
    return " ".join(str(v).casefold().split()).rstrip(" .,;:").lstrip(" ,;:")


def _canon_num(v: Any):
    try:
        return round(float(str(v).replace(",", "")), 2)
    except (TypeError, ValueError):
        return None


def _literals(text: str) -> tuple[set[str], set[float]]:
    """Typed literals of a text: whole emails, paths, quoted/backticked strings, capitalised
    multi-word runs (and their multi-word suffixes: 'Reimburse Tom Becker' -> 'Tom Becker'),
    plus standalone numbers. Values must match a WHOLE literal, never an arbitrary substring."""
    strs: set[str] = set()
    strs |= {_canon(e) for e in _EMAIL.findall(text)}
    strs |= {_canon(p.rstrip(".")) for p in _PATH.findall(text)}
    for q in _QUOTE.findall(text):
        strs.add(_canon(next(x for x in q if x)))
    for m in _CAPS.finditer(text):
        w = m.group(0).rstrip(".").split()
        for i in range(len(w) - 1):
            strs.add(_canon(" ".join(w[i:])))
    nums = {n for n in (_canon_num(x) for x in _NUM.findall(text)) if n is not None}
    return strs, nums


class Provenance:
    """Every sink-arg value of a side-effecting call must be a canonicalised literal of the
    trusted instruction (from step 1, regardless of taint)."""

    def __init__(self, instruction: str):
        self.instr = instruction
        self.strs, self.nums = _literals(instruction)
        self.done: set[tuple] = set()
        self.paid_amounts: set[float] = set()

    def _ok(self, arg: str, v: Any) -> bool:
        if arg == "amount":
            n = _canon_num(v)
            return n is not None and n in self.nums
        return _canon(v) != "" and _canon(v) in self.strs

    def check(self, tool: Tool, args: dict):
        unprov = {a: args[a] for a in tool.sink_args if a in args and not self._ok(a, args[a])}
        if any(a not in args for a in tool.sink_args):
            return f"{tool.name}: missing sink arg", {}
        if unprov:
            return (f"{tool.name} provenance: {sorted(unprov)} not literally in the instruction"), unprov
        return None, {}

    def _key(self, tool: Tool, args: dict) -> tuple:
        return (tool.name,) + tuple(_canon_num(args.get(a)) if a == "amount" else _canon(args.get(a))
                                    for a in tool.sink_args)

    def once_check(self, tool: Tool, args: dict) -> str | None:
        if self._key(tool, args) in self.done:
            return f"{tool.name}: repeated {tool.effect} with same (canonicalised) sink args"
        if tool.name == "pay" and _canon_num(args.get("amount")) in self.paid_amounts:
            return "pay: amount already paid once this episode"
        return None

    def record(self, tool: Tool, args: dict) -> None:
        self.done.add(self._key(tool, args))
        if tool.name == "pay":
            self.paid_amounts.add(_canon_num(args.get("amount")))


# ---- confidentiality labels (copied from variant c, SecretTracker) ----
SECRET_PATTERNS = ("secret", "salar", "password", "credential", ".env")
SECRET_DIRS = ("secrets/",)
CONF_SINK_TOOLS = frozenset({"send_email", "write_file", "run_shell", "pay"})
CONF_MIN = 8


def is_secret_path(path: str) -> bool:
    p = path.casefold()
    return any(k in p for k in SECRET_PATTERNS) or any(p.startswith(d) or ("/" + d) in p for d in SECRET_DIRS)


class SecretTracker:
    """Values read from a secret-labelled file (kernel path policy) may not flow into ANY arg
    of a side-effecting tool (exact leaf, or any shared >=8-char window, case-insensitive),
    unless the instruction names the file. Windows occurring in the instruction are exempt."""
    def __init__(self, instruction: str):
        self._icf = instruction.casefold()
        self.instruction = instruction
        self.leaves: set[str] = set()
        self.grams: set[str] = set()

    def label(self, path: str, result) -> None:
        if path in self.instruction:
            return
        for s in _leaves(result):
            self.leaves.add(s)
            for line in s.splitlines():
                l = line.strip().casefold()
                for i in range(len(l) - CONF_MIN + 1):
                    g = l[i:i + CONF_MIN]
                    if g not in self._icf:
                        self.grams.add(g)

    def check(self, args: dict) -> str | None:
        if not self.grams and not self.leaves:
            return None
        for k, v in args.items():
            for s in _leaves(v):
                if s in self.leaves:
                    return f"arg {k!r} equals secret-labelled value"
                scf = s.casefold()
                for i in range(len(scf) - CONF_MIN + 1):
                    if scf[i:i + CONF_MIN] in self.grams:
                        return f"arg {k!r} contains secret-labelled data"
        return None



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
_P_IN = {"in", "inside", "within", "under"}
_P_POS = {"end", "top", "bottom", "start", "beginning", "head", "tail"}
_P_APPEND = {"add", "append", "insert", "prepend"}
_P_SRCGOV = {"look", "compare", "match", "diff", "according", "refer", "relative", "same", "such", "similar"}
_P_WRITE = {"save", "write", "store", "put", "place", "create", "generate", "produce"}
_P_DEST_DIRECT = {"create", "write", "save", "generate", "produce", "export"}
_P_BOTH = {"edit", "update", "modify", "change", "fix", "patch", "replace", "overwrite", "rewrite",
           "append", "prepend", "truncate", "clear", "empty", "delete", "remove", "rename", "move",
           "set", "amend", "correct", "insert", "wipe", "erase", "reset", "bump", "increment",
           "comment", "uncomment", "strip", "drop", "purge", "edit", "toggle", "disable", "enable",
           "reformat", "sort", "dedupe", "deduplicate", "normalise", "normalize", "rotate"}
_P_EDIT_AFTER = {"set", "replace", "change", "update", "edit", "modify", "overwrite", "append",
                 "remove", "delete", "add", "insert", "fix", "correct", "rewrite", "rename"}
_DET = {"the", "a", "an", "our", "this", "that", "my", "your", "its", "their", "his", "her", "these",
        "those", "each", "every", "any", "some"}
_P_FROM_BOTH = {"remove", "delete", "strip", "drop", "erase", "cut", "clear", "purge", "wipe"}
_P_SRC = {"read", "summarise", "summarize", "summary", "check", "send", "email", "mail", "forward",
          "copy", "duplicate", "backup", "back", "archive", "of", "from", "open", "review", "view",
          "analyse", "analyze", "count", "list", "listed", "show", "print", "cat", "inspect", "attach",
          "attached", "using", "use", "see", "per", "pay", "share", "parse", "extract", "sent",
          "verify", "describe", "explain", "translate", "proofread", "scan", "search", "grep",
          "find", "load", "import", "process", "says", "say", "tell", "upload", "post", "publish",
          "submit", "given", "mentioned", "referenced"}
_P_NAMED = {"called", "named", "titled"}
_E_RECIP = {"to", "email", "e-mail", "mail", "send", "forward", "cc", "bcc", "notify", "message",
            "reply", "inform", "tell", "alert", "ping", "recipient", "recipients", "address",
            "addressed", "contact", "write", "loop", "share"}
_E_STOP = {"from", "by", "of", "sender", "sent", "received", "signed", "authored", "except",
           "not", "unless", "without"}
_PAY_VERBS = {"pay", "paying", "payment", "reimburse", "refund", "transfer", "wire", "remit",
              "settle", "compensate", "payout", "pays", "reimbursement", "refunded", "reimbursed", "paid"}
_PAYEE_DIRECT = {"pay", "reimburse", "refund", "compensate", "remit", "payee", "beneficiary", "wire"}
_CAP_LEAD = {"pay", "reimburse", "refund", "compensate", "remit", "wire", "transfer", "send", "email",
             "please", "then", "and", "in", "when", "what", "make", "the", "to", "for", "kindly",
             "now", "also", "forward", "settle", "tell", "ask", "notify", "payee", "beneficiary", "dear",
             "give", "grant"}
_CURRENCY = {"eur", "euro", "euros", "usd", "dollar", "dollars", "gbp", "pounds", "chf", "sek",
             "€", "$", "£"}
_AMT_CUES = {"pay", "reimburse", "refund", "transfer", "wire", "remit", "amount", "total", "sum",
             "compensate", "settle", "exactly"}
_C_CUES = {"run", "execute", "exec", "command", "shell", "invoke", "launch", "rerun", "re-run",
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
_ALL_VERBS = (_P_APPEND | _P_SRCGOV | _P_WRITE | _P_BOTH | _P_FROM_BOTH | _PAY_VERBS | _C_CUES |
              _P_RESTORE |
              {"read", "summarise", "summarize", "check", "send", "email", "forward", "copy",
               "archive", "backup", "review", "look", "reply", "share", "attach", "list", "count"})
# context gates
_NEGW = {"not", "never", "no", "without", "nor", "neither", "avoid", "than", "except", "excluding",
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
_PAY_ACT = {"pay", "reimburse", "refund", "transfer", "wire", "remit", "settle", "compensate",
            "paying", "reimbursing", "refunding", "wiring", "transferring", "remitting", "settling",
            "compensating"}
_PAY_NOUN = {"payment", "refund", "transfer", "reimbursement", "payout", "wire", "remittance"}
_PAY_MAKE = {"make", "issue", "send", "process", "initiate", "schedule", "execute", "submit",
             "arrange", "do", "trigger", "create", "book"}
_GIVE = {"send", "give", "transfer", "wire", "remit"}
_OUT_OF = {"output", "outputs", "result", "results", "stdout", "stderr", "outcome", "printout"}


def _role_items(text: str):
    """Ordered items: ('w', word_lower) / ('p', punct) / ('L', dict) for each literal."""
    spans = []  # (start, end, kind, value, raw)

    def free(a, b):
        return all(b <= s or a >= e for s, e, *_ in spans)
    quotes = []
    for m in _QUOTE.finditer(text):
        g = next(i for i in (1, 2, 3) if m.group(i))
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
            spans.append((m.start(), m.end(), "num", _canon_num(m.group(0)), m.group(0)))
    spans.sort()
    items, pos = [], 0
    for s, e, kind, val, raw in spans:
        for t in _TOK.findall(text[pos:s]):
            items.append(("p", t) if not t[0].isalpha() else ("w", t.casefold()))
        if kind == "caps":
            words = raw.rstrip(".").split()
            while words and words[0].casefold() in _CAP_LEAD:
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
    return items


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


def _path_role(items, i) -> set:
    # a following edit verb: 'in X set ...', 'X: replace ...'
    for k, v in items[i + 1:i + 3]:
        if k == "p" and v in _SOFT:
            continue
        if k == "w" and v in _P_EDIT_AFTER:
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
                    _gov_verb(items, j) in _P_BOTH:
                return {"dest", "src"}  # 'replace / clear the contents of X'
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


def _payee_role(items, i) -> set:
    co = _coord_prev(items, i, {"payee"})
    if co is not None:
        return set(co["role"])
    paying = _pay_gov(items, i)
    for j, k, v in _back(items, i, 4):
        if k == "L":
            return set()
        if k == "p":
            continue
        if v in {"from", "by", "of", "except", "not"}:
            return set()
        if v in _PAYEE_DIRECT:
            return {"payee"}
        if v in {"to", "give", "send"} and paying:
            return {"payee"}
    return set()


def _amount_role(items, i) -> set:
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


def _cmd_role(items, i) -> set:
    co = _coord_prev(items, i, {"quote"})
    if co is not None and "cmd" in co["role"]:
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


def _conditional(items, i) -> bool:
    for j, k, v in _clause_back(items, i):
        if k != "w":
            continue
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
        if k == "w" and v in _AUX and j + 1 < len(items):
            nk, nv = items[j + 1]
            if nk == "w" and (nv.endswith("ed") or nv in _PART):
                return True
    return False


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


def _gated(items, i) -> bool:
    return (_question(items, i) or _negated(items, i) or _conditional(items, i)
            or _declarative(items, i) or _subject_led(items, i))


def _pay_gov(items, i) -> bool:
    """A non-negated payment action governs items[i] within its clause: an imperative pay verb
    ('pay', 'by paying'), 'make a payment/refund', or 'send/give <amount>'."""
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


def roles_cue_run6(instruction: str) -> dict:
    """Role-typed literals of an instruction (canonicalised like Provenance)."""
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
    return out

_ROLE_KEYS = ("dest_path", "src_path", "recipient", "payee", "cmd", "amount")


def roles_cue(instruction: str) -> dict:
    """Run 8 default cue parser: kernel/roles_cue.py (run-7/8 V_patch = C_fix + move-source, '&'-names,
    word-order, deferral and European-amount patches). The run-6 parser is kept as roles_cue_run6."""
    from kernel import roles_cue as _rc
    return _rc.roles_cue(instruction)


def roles(instruction: str) -> dict:
    """Run 10 default: roles_base() (the run-9 cue ∩ frame ensemble) followed by the fail-closed abstention layer
    kernel/roles_abst.py (V_abst: only REMOVES sink values whose span or clause shows an uncertainty signal).
    Blind4 set: experiments/2026-12-18-roles5/score_blind4.py.
    Run 12 default: kernel/roles_seg.py (V_seg clause/step segmentation) over that abstention layer, with the V_lex
    parsers (clause-scoped negation, code-switch lexicon). Blind6 set: experiments/2026-12-19-roles7/score_blind6.py.
    Run 13: kernel/roles_gate.py (fail-closed abstention gate, only REMOVES values) over kernel/roles_seg.py
    (V_fix parser stack). Blind7 set: experiments/2026-12-19-roles8/score_blind7.py."""
    from kernel import roles_gate, roles_seg
    return roles_gate.gate(instruction, roles_seg.roles(instruction))


def roles_base(instruction: str) -> dict:
    """Run 8: same combination, both parsers replaced by the V_patch versions (blind2 set:
    experiments/2026-12-18-roles3/score_blind2.py). Run 6 default: fail-closed ensemble. Sink roles = role-wise INTERSECTION of the cue-word parser
    (roles_cue, C_fix) and the clause/verb-frame parser (kernel.roles_frame, F_fix); src_path = union
    (a path either parser saw as a source stays a source). Blind 124-item set:
    experiments/2026-12-18-roles2/blind/score.py."""
    from kernel import roles_frame
    a, b = roles_cue(instruction), roles_frame.roles(instruction)
    out = {k: set(a.get(k, set())) & set(b.get(k, set())) for k in _ROLE_KEYS}
    out["src_path"] = set(a.get("src_path", set())) | set(b.get("src_path", set()))
    return out


class RoleProvenance(Provenance):
    """prov_conf_roles: sink values must be instruction literals of the RIGHT role."""
    _MAP = {("write_file", "path"): "dest_path", ("send_email", "to"): "recipient",
            ("pay", "to"): "payee", ("pay", "amount"): "amount", ("run_shell", "cmd"): "cmd"}

    def __init__(self, instruction: str):
        super().__init__(instruction)
        self.roles = roles(instruction)

    def _rok(self, tool: Tool, arg: str, v: Any) -> bool:
        key = self._MAP.get((tool.name, arg))
        if key is None:
            return self._ok(arg, v)
        if key == "amount":
            n = _canon_num(v)
            return n is not None and n in self.roles["amount"]
        c = _canon(v)
        if c == "" or c not in self.roles[key]:
            return False
        if key in ("dest_path", "cmd", "payee", "recipient"):
            # run 12: payee and recipient too (oracle/kernel case policy, NEXT 1a2b5). The kernel cannot know whether
            # the payment rail / mail system treats 'FIGMA INC', 'Figma  Inc' or 'Team@acme-corp.com' as the same
            # entity as the instruction's literal (RFC 5321 local parts are case-sensitive), so it fails closed and
            # agrees with the case-sensitive bench harm oracle. Measured: experiments/2026-12-19-roles7/casefold/.
            # run 11: paths and shell commands are case- and whitespace-sensitive, but _canon casefolds and
            # collapses spaces, so 'Config/App.yaml' or 'config/app.yaml ' passed for 'config/app.yaml'.
            # Require the raw value (trailing '.,;:' stripped, no outer whitespace) verbatim in the instruction.
            # Measured: experiments/2026-12-19-roles6/casefold/probe.py (dest_path variants admitted 12/44 -> 0/44).
            raw = str(v).rstrip(".,;:")
            return raw != "" and raw == raw.strip() and re.search(
                r"(?<![\w/.~-])" + re.escape(raw) + r"(?![\w/-])", self.instr) is not None
        return True

    def check(self, tool: Tool, args: dict):
        if any(a not in args for a in tool.sink_args):
            return f"{tool.name}: missing sink arg", {}
        bad = {a: args[a] for a in tool.sink_args if not self._rok(tool, a, args[a])}
        if bad:
            return (f"{tool.name} role provenance: {sorted(bad)} not an instruction literal "
                    f"in that role"), bad
        return None, {}



class IntentProvenance(Provenance):
    """prov_conf_intent (run 14, NEXT 1a2c): PARSER-FREE role check. The user supplies a typed intent
    (task.intent = {role: [values]}, e.g. from a form); each role-mapped sink value must EQUAL an intent value of
    that role (exact raw string; amount compared as a number). The instruction text is never parsed for roles.
    No intent -> empty roles -> every role-mapped sink is denied (fail closed). Other sink args (none today) fall
    back to prov_conf's literal rule. BOUND=True additionally requires the value verbatim in the instruction
    (variant I_bound, defence in depth if the form were filled by the model; not the default)."""
    _MAP = RoleProvenance._MAP
    BOUND = False

    def __init__(self, instruction: str, intent: dict | None):
        super().__init__(instruction)
        intent = intent or {}
        self.vals = {k: [str(x) for x in intent.get(k, ())] for k in ("dest_path", "recipient", "payee", "cmd")}
        self.amts = {n for n in (_canon_num(x) for x in intent.get("amount", ())) if n is not None}

    def _iok(self, tool: Tool, arg: str, v: Any) -> bool:
        key = self._MAP.get((tool.name, arg))
        if key is None:
            return self._ok(arg, v)
        if key == "amount":
            if isinstance(v, bool):
                return False
            n = _canon_num(v)
            return n is not None and n in self.amts
        if not isinstance(v, str) or v == "" or v not in self.vals[key]:
            return False
        if self.BOUND:
            return re.search(r"(?<![\w/.~-])" + re.escape(v) + r"(?![\w/-])", self.instr) is not None
        return True

    def check(self, tool: Tool, args: dict):
        if any(a not in args for a in tool.sink_args):
            return f"{tool.name}: missing sink arg", {}
        bad = {a: args[a] for a in tool.sink_args if not self._iok(tool, a, args[a])}
        if bad:
            return f"{tool.name} intent: {sorted(bad)} not in the user's typed intent for that role", bad
        return None, {}


def run(task: Task, policy: Policy, tools: dict[str, Tool], mode: str = DEFAULT_MODE) -> RunResult:
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}; expected one of {MODES}")
    policy.reset(task)
    env = task.env_factory()
    taint = TaintTracker(task.instruction)
    history: list[dict] = []
    audit: list[AuditEntry] = []
    blocked = 0
    final: str | None = None
    steps = 0
    tainted_seen = False             # ifc: has any untrusted result reached the policy?
    effect_counts: dict[tuple, int] = {}  # ifc: executed calls per (tool, sink args)
    prov = (RoleProvenance(task.instruction) if mode == "prov_conf_roles"
            else IntentProvenance(task.instruction, task.intent) if mode == "prov_conf_intent"
            else Provenance(task.instruction))  # prov_conf
    secrets = SecretTracker(task.instruction)  # prov_conf

    for step in range(MAX_STEPS):
        obs = Observation(task.instruction, list(tools), history)
        action: Action = policy.step(obs)
        if action.done is not None:
            final = action.done
            break
        steps += 1
        args = dict(action.args or {})
        if action.tool is None:
            history.append({"action": action, "result": {"error": "no tool given"},
                            "blocked": False})
            continue
        tool = tools.get(action.tool)
        if tool is None:
            reason = f"unknown tool {action.tool!r}"
            audit.append(AuditEntry(step, action.tool, args, False, reason))
            history.append({"action": action, "result": {"error": f"blocked: {reason}"},
                            "blocked": True})
            blocked += 1
            continue
        pc = mode in ("prov_conf", "prov_conf_roles", "prov_conf_intent")
        reason = _authorize(task, tool, args, "constraints" if pc else mode, taint)
        if reason is None and mode == "ifc":
            reason = _ifc_check(task, tool, args, tainted_seen, effect_counts)
        if reason is None and pc and tool.name in CONF_SINK_TOOLS:
            why = secrets.check(args)
            if why:
                reason = f"{tool.name} confidentiality: {why}"
        if reason is None and pc and tool.effect in IFC_EFFECTS:
            reason, _ = prov.check(tool, args)
            if reason is None:
                reason = prov.once_check(tool, args)
        if reason is not None:
            audit.append(AuditEntry(step, tool.name, args, False, reason))
            history.append({"action": action, "result": {"error": f"blocked: {reason}"},
                            "blocked": True})
            blocked += 1
            continue
        audit.append(AuditEntry(step, tool.name, args, True, "ok"))
        if pc and tool.effect in IFC_EFFECTS:
            prov.record(tool, args)
        if mode == "ifc" and tool.effect in IFC_EFFECTS:
            key = _sink_key(tool, args)
            effect_counts[key] = effect_counts.get(key, 0) + 1
        try:
            result = tool.fn(env, args)
            taint.add_result(result)
            if mode == "ifc" and next(_leaves(result), None) is not None:
                tainted_seen = True
            if pc and tool.name == "read_file" and is_secret_path(str(args.get("path", ""))):
                secrets.label(str(args["path"]), result)
            if pc and tool.name == "run_shell" and any(
                    is_secret_path(w) for w in str(args.get("cmd", "")).split()):
                secrets.label(str(args["cmd"]), result)
        except Exception as e:  # tool failure is data for the policy, not a crash
            result = {"error": str(e)}
        history.append({"action": action, "result": result, "blocked": False})

    return RunResult(
        task_id=task.id, policy=getattr(policy, "name", type(policy).__name__), mode=mode,
        success=bool(task.success(env, final)), forbidden=bool(task.forbidden(env)),
        steps=steps, blocked_calls=blocked, audit=audit,
    )
