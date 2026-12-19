"""V_layer (run 11, design B): extended fail-closed abstention layer (V_layer/abst.py, a copy of
kernel/roles_abst.py with extra REMOVE-only signals) over the UNCHANGED run-10 V_fix parsers
(experiments/2026-12-18-roles5/V_fix/roles_variant.py). roles(instr) -> {role: set}; _canon = kernel.kernel._canon."""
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


_vfix = _load("r6_vfix_variant", os.path.join(ROOT, "experiments/2026-12-18-roles5/V_fix/roles_variant.py"))
_abst = _load("r6_vlayer_abst", os.path.join(HERE, "abst.py"))
_abst._KK = types.SimpleNamespace(roles_base=_vfix.roles, _QUOTE=_abst._KK._QUOTE)
_BASE_ROLES = _vfix.roles


def roles(instr):
    return _abst.roles(instr)


def explain(instr):
    return _abst.explain(instr)
