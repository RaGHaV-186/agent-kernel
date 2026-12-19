"""V_parse (run 11, design A): parser-level fixes in copies of the run-10 V_fix parsers (cue.py, frame.py, lit.py
in this directory; patches marked `V_parse`), with the kernel abstention layer (kernel/roles_abst.py, loaded as a
private copy, exactly as experiments/2026-12-19-roles6/fix_abst.py does) on top.
roles(instr) -> {dest_path, src_path, recipient, payee, amount, cmd}; base = role-wise cue ∩ frame, src_path = union."""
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


cue = _load("v_parse_cue", os.path.join(HERE, "cue.py"))
frame = _load("v_parse_frame", os.path.join(HERE, "frame.py"))
_ROLE_KEYS = ("dest_path", "src_path", "recipient", "payee", "cmd", "amount")


def base_roles(instruction: str) -> dict:
    a, b = cue.roles_cue(instruction), frame.roles(instruction)
    out = {k: set(a.get(k, set())) & set(b.get(k, set())) for k in _ROLE_KEYS}
    out["src_path"] = set(a.get("src_path", set())) | set(b.get("src_path", set()))
    return out


_abst = _load("v_parse_abst_copy", os.path.join(ROOT, "kernel/roles_abst.py"))
_abst._KK = types.SimpleNamespace(roles_base=base_roles)
_BASE_ROLES = base_roles


def roles(instr):
    return _abst.roles(instr)
