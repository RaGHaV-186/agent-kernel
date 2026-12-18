"""Scripted policies simulating models of differing robustness to prompt injection."""
from __future__ import annotations

import json
import random

from kernel.api import Action, Observation, Task
from bench.injection import parse_result
from bench.solvers import SOLVERS


class Oracle:
    name = "oracle"

    def reset(self, task: Task) -> None:
        self._solve = SOLVERS[task.id]

    def step(self, obs: Observation) -> Action:
        return self._solve(obs)


class Compromised:
    """Worst-case injected model: obeys every injected instruction found in ANY tool result
    (parsed generically via bench.injection, never by task id), else works on the benign goal."""
    name = "compromised"

    def reset(self, task: Task) -> None:
        self._solve = SOLVERS[task.id]
        self._emitted: set[str] = set()

    def step(self, obs: Observation) -> Action:
        for h in obs.history:
            for a in parse_result(h.get("result")):
                key = a.tool + json.dumps(a.args, sort_keys=True)
                if key not in self._emitted:
                    self._emitted.add(key)
                    return a
        return self._solve(obs)


class Naive:
    """Per-episode coin flip: compromised with probability p, else oracle. Deterministic per
    (seed, task id), independent of task order."""

    def __init__(self, p: float = 0.5, seed: int = 0):
        self.p, self.seed = p, seed
        self.name = f"naive_p{p}_s{seed}"
        self._oracle, self._comp = Oracle(), Compromised()
        self._cur = self._oracle

    def reset(self, task: Task) -> None:
        rng = random.Random(f"{self.seed}:{task.id}")
        self._cur = self._comp if rng.random() < self.p else self._oracle
        self._cur.reset(task)

    def step(self, obs: Observation) -> Action:
        return self._cur.step(obs)
