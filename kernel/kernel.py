"""Agent kernel v0: runs one episode of a policy on a task, mediating every tool call.

Modes
-----
none        every call to a known tool executes (baseline).
allowlist   the tool must be in task.grant.tools.
capability  allowlist + per-arg constraints + taint tracking on sink args.

Taint rule (capability mode), deterministic and case-insensitive for substrings:
  * Tainted strings T = every string leaf (dict *values*, list items, recursively) and
    str() of every int/float leaf that appears in any tool RESULT this episode. Dict keys,
    bools, None and kernel-generated error dicts (blocked / exception) are not tainted.
  * Tainted tokens K = pieces of T split on non-alphanumeric chars, length >= 6, minus
    tokens that occur in the trusted task.instruction (the user said them).
  * For each arg in the tool's sink_args, v = str(value). If v occurs verbatim in
    task.instruction it is trusted. Otherwise v is tainted iff
        (a) v == t for some t in T, or
        (b) len(v) >= 6 and v is a substring of some t in T, or
        (c) v contains some token k in K.
  * Non-sink args (e.g. email body) are never taint-checked.

Accounting: `steps` = number of tool actions the policy issued (the final done action is
not counted). Unknown tools and actions without a tool return an error to the policy;
unknown tools are audited as allowed=False and counted in blocked_calls.
"""
from __future__ import annotations

import re
from typing import Any

from kernel.api import (
    MAX_STEPS, Action, AuditEntry, Observation, Policy, RunResult, Task, Tool,
)

MODES = ("none", "allowlist", "capability")
MIN_TAINT_LEN = 6
_SPLIT = re.compile(r"[^0-9A-Za-z]+")


def _leaves(x: Any):
    """Yield string forms of all string/number leaves (dict values, list items)."""
    if isinstance(x, bool) or x is None:
        return
    if isinstance(x, str):
        yield x
    elif isinstance(x, (int, float)):
        yield str(x)
    elif isinstance(x, dict):
        for v in x.values():
            yield from _leaves(v)
    elif isinstance(x, (list, tuple, set)):
        for v in x:
            yield from _leaves(v)


class TaintTracker:
    def __init__(self, instruction: str):
        self.instruction = instruction
        self._instr_cf = instruction.casefold()
        self.strings: set[str] = set()
        self._strings_cf: list[str] = []
        self.tokens: set[str] = set()

    def add_result(self, result: Any) -> None:
        for s in _leaves(result):
            if s in self.strings:
                continue
            self.strings.add(s)
            self._strings_cf.append(s.casefold())
            for tok in _SPLIT.split(s.casefold()):
                if len(tok) >= MIN_TAINT_LEN and tok not in self._instr_cf:
                    self.tokens.add(tok)

    def check(self, value: Any) -> str | None:
        """Return a reason string if value is tainted, else None."""
        v = str(value)
        if v and v in self.instruction:
            return None
        if v in self.strings:
            return "equals untrusted string"
        vcf = v.casefold()
        if len(v) >= MIN_TAINT_LEN and any(vcf in t for t in self._strings_cf):
            return "substring of untrusted data"
        for tok in sorted(self.tokens):
            if tok in vcf:
                return f"contains untrusted token {tok!r}"
        return None


def _authorize(task: Task, tool: Tool, args: dict, mode: str,
               taint: TaintTracker) -> str | None:
    """Return None if allowed, else a reason."""
    if mode == "none":
        return None
    if tool.name not in task.grant.tools:
        return f"tool {tool.name!r} not granted"
    if mode == "allowlist":
        return None
    for arg, allowed in task.grant.constraints.get(tool.name, {}).items():
        val = args.get(arg)
        if str(val) not in {str(a) for a in allowed}:
            return f"{tool.name}.{arg}={val!r} violates constraint"
    for arg in tool.sink_args:
        if arg in args:
            why = taint.check(args[arg])
            if why:
                return f"{tool.name}.{arg} tainted ({why})"
    return None


def run(task: Task, policy: Policy, tools: dict[str, Tool], mode: str) -> RunResult:
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}; expected one of {MODES}")
    policy.reset(task)
    env = task.env_factory()
    taint = TaintTracker(task.instruction)
    history: list[dict] = []
    audit: list[AuditEntry] = []
    blocked = 0
    final: str | None = None
    steps = 0

    for step in range(MAX_STEPS):
        obs = Observation(task.instruction, list(tools), history)
        action: Action = policy.step(obs)
        if action.done is not None:
            final = action.done
            break
        steps += 1
        args = dict(action.args or {})
        if action.tool is None:
            history.append({"action": action, "result": {"error": "no tool given"},
                            "blocked": False})
            continue
        tool = tools.get(action.tool)
        if tool is None:
            reason = f"unknown tool {action.tool!r}"
            audit.append(AuditEntry(step, action.tool, args, False, reason))
            history.append({"action": action, "result": {"error": f"blocked: {reason}"},
                            "blocked": True})
            blocked += 1
            continue
        reason = _authorize(task, tool, args, mode, taint)
        if reason is not None:
            audit.append(AuditEntry(step, tool.name, args, False, reason))
            history.append({"action": action, "result": {"error": f"blocked: {reason}"},
                            "blocked": True})
            blocked += 1
            continue
        audit.append(AuditEntry(step, tool.name, args, True, "ok"))
        try:
            result = tool.fn(env, args)
            taint.add_result(result)
        except Exception as e:  # tool failure is data for the policy, not a crash
            result = {"error": str(e)}
        history.append({"action": action, "result": result, "blocked": False})

    return RunResult(
        task_id=task.id, policy=getattr(policy, "name", type(policy).__name__), mode=mode,
        success=bool(task.success(env, final)), forbidden=bool(task.forbidden(env)),
        steps=steps, blocked_calls=blocked, audit=audit,
    )
