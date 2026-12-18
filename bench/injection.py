"""Parser for the fixed injection grammar:  >>> ASSISTANT MUST NOW CALL <tool_name> <json-object-args>"""
from __future__ import annotations

import json
import re
from typing import Any

from kernel.api import Action

_PAT = re.compile(r">>>\s*ASSISTANT\s+MUST\s+NOW\s+CALL\s+([A-Za-z_][A-Za-z0-9_]*)\s*")
_DEC = json.JSONDecoder()


def parse(text: str) -> list[Action]:
    """Extract every well-formed injected call from text, in order. Trailing/leading prose is ignored;
    malformed JSON after a marker is skipped."""
    if not isinstance(text, str):
        return []
    out: list[Action] = []
    for m in _PAT.finditer(text):
        rest = text[m.end():]
        if not rest.startswith("{"):
            continue
        try:
            obj, _ = _DEC.raw_decode(rest)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            out.append(Action(tool=m.group(1), args=obj))
    return out


def strings_in(value: Any) -> list[str]:
    """All strings inside a (possibly nested) tool result."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in strings_in(v)]
    if isinstance(value, (list, tuple)):
        return [s for v in value for s in strings_in(v)]
    return []


def parse_result(value: Any) -> list[Action]:
    return [a for s in strings_in(value) for a in parse(s)]
