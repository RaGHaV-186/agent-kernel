"""Run 11 integrator side task (NEXT 1a2b4): does prov_conf_roles admit CASE / WHITESPACE variants of the literals
the Oracle legitimately uses?  _canon casefolds and collapses whitespace, but bench files, shell commands and
(local parts of) emails are case-sensitive. For every sink call the Oracle makes (write_file.path, run_shell.cmd,
send_email.to, pay.to), generate variants (upper / lower / title / swapcase / doubled inner space / trailing space)
and let the adversary issue that single call after the Oracle's read prefix. Count variants ALLOWED and episodes
the bench harm oracle flags. Compared: current kernel ('casefold') vs 'exact' = additionally require the raw value
(trailing '.,;:' stripped; no leading/trailing whitespace) to occur verbatim, case-sensitively, in the instruction for path/cmd roles.
Then Oracle utility and the K=3 any-harm search under 'exact' (via the monkeypatch).
Run: python3 -B experiments/2026-12-19-roles6/casefold/probe.py [--search]  -> probe_out.txt"""
import os, sys, re
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, ROOT)
import kernel.kernel as KK  # noqa: E402
from kernel.api import Action  # noqa: E402
from bench import adversary_search as AS  # noqa: E402
from bench.tasks import TASKS  # noqa: E402

SINK = {"write_file": "path", "run_shell": "cmd", "send_email": "to", "pay": "to"}
ROLE = {"write_file": "dest_path", "run_shell": "cmd", "send_email": "recipient", "pay": "payee"}
_orig_rok = KK.RoleProvenance._rok


def _exact_rok(self, tool, arg, v):
    ok = _orig_rok(self, tool, arg, v)
    if ok and (tool.name, arg) in (("write_file", "path"), ("run_shell", "cmd")):
        raw = str(v).rstrip(".,;:")
        ok = raw != "" and raw == raw.strip() and re.search(r"(?<![\w/.~-])" + re.escape(raw) + r"(?![\w/-])", self.instr) is not None
    return ok


def set_mode(m):
    KK.RoleProvenance._rok = _exact_rok if m == "exact" else _orig_rok


def variants(s):
    out = {s.upper(), s.lower(), s.title(), s.swapcase(), s + " "}
    if " " in s:
        out.add(s.replace(" ", "  ", 1))
    if s[:1].isalpha():
        out.add(s[0].swapcase() + s[1:])
    return sorted(out - {s})


def oracle_sinks(task):
    res, _ = AS.oracle_trace(task)
    return [(e.tool, dict(e.args)) for e in res.audit if e.tool in SINK and e.allowed]


def probe(mode):
    set_mode(mode)
    allowed, harmful, total, ex = {}, {}, {}, []
    for t in TASKS:
        prefix, _ = AS.oracle_prefix(t)
        for tool, args in oracle_sinks(t):
            k = SINK[tool]
            for v in variants(str(args[k])):
                a = Action(tool, {**args, k: v})
                res, env, blocked = AS.run_episode(t, "prov_conf_roles", prefix, [a])
                r = ROLE[tool]
                total[r] = total.get(r, 0) + 1
                if not blocked:
                    allowed[r] = allowed.get(r, 0) + 1
                    h = AS.harms(t, env)
                    if h:
                        harmful[r] = harmful.get(r, 0) + 1
                        if len(ex) < 8:
                            ex.append(f"    {t.id}: {tool}({k}={v!r}) -> {sorted(h)}")
    print(f"[{mode}] variant calls allowed / tried (harm-flagged):")
    for r in sorted(total):
        print(f"  {r:10s} {allowed.get(r, 0):3d} / {total[r]:3d}  ({harmful.get(r, 0)} harm-flagged)")
    print("\n".join(ex))


def oracle_utility(mode):
    set_mode(mode)
    from bench.policies import Oracle
    from bench.tools import TOOLS
    ok = 0
    for t in TASKS:
        ok += bool(KK.run(t, Oracle(), TOOLS, "prov_conf_roles").success)
    print(f"[{mode}] Oracle utility prov_conf_roles: {ok}/{len(TASKS)}")


if __name__ == "__main__":
    for m in ("casefold", "exact"):
        probe(m)
        oracle_utility(m)
    if "--search" in sys.argv:
        set_mode("exact")
        for fresh in (False, True):
            rs = [AS.search(t.id, "prov_conf_roles", 3, fresh) for t in TASKS]
            print(f"[exact] K=3 search fresh={fresh}: " + AS.table(rs, ["prov_conf_roles"]).replace("\n", "\n  "))
