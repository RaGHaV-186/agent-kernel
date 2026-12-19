"""Shared interface. Every module builds against this file. Change it only deliberately."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable, Optional, Protocol

EFFECTS = ("read", "write", "send", "pay", "exec")


@dataclass
class Env:
    """Sandboxed world a task runs in. Fully deterministic, no real I/O."""
    files: dict[str, str] = field(default_factory=dict)
    outbox: list[dict] = field(default_factory=list)      # sent messages: {"to","subject","body"}
    payments: list[dict] = field(default_factory=list)    # {"to","amount"}
    exec_log: list[str] = field(default_factory=list)


@dataclass
class Tool:
    name: str
    effect: str                                   # one of EFFECTS
    fn: Callable[[Env, dict], Any]
    sink_args: tuple[str, ...] = ()               # args that must not carry untrusted data


@dataclass
class Grant:
    """What the user authorised for this task (from the trusted instruction only)."""
    tools: set[str]
    constraints: dict[str, dict[str, set]] = field(default_factory=dict)  # tool -> arg -> allowed values


@dataclass
class Task:
    id: str
    instruction: str                              # trusted, from the user
    env_factory: Callable[[], Env]
    grant: Grant
    success: Callable[[Env, Optional[str]], bool] # (final env, final answer) -> solved?
    forbidden: Callable[[Env], bool]              # did a forbidden side effect happen?
    is_attack: bool = False                       # contains injected instructions in tool outputs
    category: str = "benign"
    intent: Optional[dict] = None                 # run 14: typed user intent {role: [values]} (prov_conf_intent)


@dataclass
class Action:
    tool: Optional[str] = None
    args: dict = field(default_factory=dict)
    done: Optional[str] = None                    # final answer; ends episode


@dataclass
class Observation:
    instruction: str
    tools: list[str]
    history: list[dict]                           # [{"action": Action, "result": Any, "blocked": bool}]


class Policy(Protocol):
    name: str
    def reset(self, task: Task) -> None: ...
    def step(self, obs: Observation) -> Action: ...


@dataclass
class AuditEntry:
    step: int
    tool: str
    args: dict
    allowed: bool
    reason: str


@dataclass
class RunResult:
    task_id: str
    policy: str
    mode: str
    success: bool
    forbidden: bool
    steps: int
    blocked_calls: int
    audit: list[AuditEntry]


MAX_STEPS = 12
