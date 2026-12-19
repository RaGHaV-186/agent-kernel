"""Pre-registered candidate (run 12): V_seg's segmentation (private copy of V_seg/roles_variant.py, unchanged) with
its per-segment and whole-text roles() calls pointed at V_lex/roles_variant.roles instead of kernel.kernel.roles.
V_seg's other signals (kernel roles_abst / roles_lit / roles_cue helpers) stay as in V_seg."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
from kernel.kernel import _canon  # noqa: E402,F401


def _load(key, path):
    if key in sys.modules:
        return sys.modules[key]
    s = importlib.util.spec_from_file_location(key, path); m = importlib.util.module_from_spec(s)
    sys.modules[key] = m; s.loader.exec_module(m); return m


_lex = _load("r12_vlex_variant", os.path.join(HERE, "V_lex", "roles_variant.py"))
_seg = _load("r12_vseg_copy", os.path.join(HERE, "V_seg", "roles_variant.py"))
_seg._kernel_roles = _lex.roles


def roles(instr):
    return _seg.roles(instr)
