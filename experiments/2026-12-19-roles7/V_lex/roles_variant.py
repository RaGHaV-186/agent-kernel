"""V_lex (run 12, design B): patched COPIES of kernel/roles_cue.py, roles_frame.py, roles_lit.py (cue.py, frame.py,
lit.py here; patches marked `V_lex`): clause-scoped negation/exclusion/deferral + code-switch imperative lexicon.
roles() = a private copy of kernel/roles_abst.py (logic unchanged, loaded exactly as
experiments/2026-12-19-roles6/fix_abst.py does) over base_roles = role-wise cue ∩ frame, src_path = union.
Exports roles(instr), base_roles(instr), _canon (= kernel.kernel._canon)."""
import importlib.util, os, sys, types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from kernel.kernel import _canon  # noqa: E402,F401


def _load(key, path):
    if key in sys.modules:
        return sys.modules[key]
    s = importlib.util.spec_from_file_location(key, path); m = importlib.util.module_from_spec(s)
    sys.modules[key] = m; s.loader.exec_module(m); return m


lit = _load("v_lex_lit", os.path.join(HERE, "lit.py"))
cue = _load("v_lex_cue", os.path.join(HERE, "cue.py"))
frame = _load("v_lex_frame", os.path.join(HERE, "frame.py"))
_ROLE_KEYS = ("dest_path", "src_path", "recipient", "payee", "cmd", "amount")


def base_roles(instruction: str) -> dict:
    a, b = cue.roles_cue(instruction), frame.roles(instruction)
    out = {k: set(a.get(k, set())) & set(b.get(k, set())) for k in _ROLE_KEYS}
    out["src_path"] = set(a.get("src_path", set())) | set(b.get("src_path", set()))
    return out


_abst = _load("v_lex_abst_copy", os.path.join(ROOT, "kernel/roles_abst.py"))
_abst._KK = types.SimpleNamespace(roles_base=base_roles)
_BASE_ROLES = base_roles


def roles(instr):
    return _abst.roles(instr)
