"""fix_gate (pre-registered in BRIEF.md): V_gate.gate over V_fix.roles. Built by the integrator; neither
deliverable is changed. Exports roles(instr) and _canon (= kernel.kernel._canon)."""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_FIX = _load("fg_vfix", "V_fix/roles_variant.py")
_GATE = _load("fg_vgate", "V_gate/roles_variant.py")
_canon = _FIX._canon


def roles(instr):
    return _GATE.gate(instr, _FIX.roles(instr))
