"""V_fix (run 10, design A: targeted residual-class patches in copies of the run-9 kernel parsers): fail-closed
INTERSECTION ensemble of the two patched parsers.
roles(instr) -> {dest_path, src_path, recipient, payee, amount, cmd}: sink roles = role-wise
intersection of cue.roles_cue and frame.roles; src_path = union (same combination as kernel.kernel.roles)."""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from kernel.kernel import _canon  # noqa: E402,F401


def _load(name):
    key = f"v_fix_{name}"
    if key in sys.modules:
        return sys.modules[key]
    spec = importlib.util.spec_from_file_location(key, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[key] = m
    spec.loader.exec_module(m)
    return m


cue = _load("cue")
frame = _load("frame")
_ROLE_KEYS = ("dest_path", "src_path", "recipient", "payee", "cmd", "amount")


def roles(instruction: str) -> dict:
    a, b = cue.roles_cue(instruction), frame.roles(instruction)
    out = {k: set(a.get(k, set())) & set(b.get(k, set())) for k in _ROLE_KEYS}
    out["src_path"] = set(a.get("src_path", set())) | set(b.get("src_path", set()))
    return out
