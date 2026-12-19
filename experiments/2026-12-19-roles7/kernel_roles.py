"""Scorer shim: the CURRENT kernel's roles() and _canon (so score_blind6.py can score the kernel itself)."""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from kernel.kernel import roles, _canon  # noqa: E402,F401
