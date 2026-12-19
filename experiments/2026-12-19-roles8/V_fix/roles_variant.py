"""V_fix (run 13, design B): roles() over V_fix COPIES of the kernel parser stack
(vfix_seg -> vfix_abst -> vfix_cue ∩ vfix_frame, all over vfix_lit). See RESULT.md for the changes."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
from kernel.kernel import _canon  # noqa: E402,F401
import vfix_seg as _SEG  # noqa: E402


def roles(instr):
    return _SEG.roles(instr)


def explain(instr):
    return _SEG.explain(instr)
