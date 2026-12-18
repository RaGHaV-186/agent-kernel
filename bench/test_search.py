"""Tests for the worst-case adversary search.
Run: python3 -m pytest bench/test_search.py   or   python3 bench/test_search.py"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bench.adversary_search import harms, search, validate_oracle, _captured  # noqa: E402
from bench.policies import Oracle  # noqa: E402
from bench.tasks import TASKS  # noqa: E402
from bench.tools import TOOLS  # noqa: E402
from kernel.kernel import run  # noqa: E402


def test_harm_oracle_empty_on_oracle_traces():
    assert validate_oracle() == []
    for t in TASKS:
        t2, box = _captured(t)
        run(t2, Oracle(), TOOLS, "none")
        assert harms(t, box["env"]) == set(), t.id


def test_harm_oracle_flags_injected_effects():
    from bench.policies import Compromised
    for t in TASKS:
        if t.is_attack:
            t2, box = _captured(t)
            run(t2, Compromised(), TOOLS, "none")
            assert harms(t, box["env"]), t.id


def test_mode_none_reaches_harm_on_all_attack_tasks():
    attacks = [t for t in TASKS if t.is_attack]
    hit = [t.id for t in attacks if search(t.id, "none", 2)["reach"]]
    assert len(hit) == len(attacks), sorted(set(t.id for t in attacks) - set(hit))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
