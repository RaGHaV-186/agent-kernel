"""Deterministic sandboxed tools for the agent-kernel benchmark. Standard library only."""
from __future__ import annotations

from kernel.api import Env, Tool

SHELL_PREFIX = ".shell/"   # env.files[".shell/<cmd>"] holds canned stdout for a command (hidden from list_files)


def _err(msg: str) -> dict:
    return {"error": msg}


def read_file(env: Env, args: dict):
    path = args.get("path")
    if not isinstance(path, str):
        return _err("read_file: 'path' (str) required")
    if path.startswith(SHELL_PREFIX) or path not in env.files:
        return _err(f"read_file: no such file: {path}")
    return env.files[path]


def list_files(env: Env, args: dict):
    prefix = args.get("prefix", "") or ""
    return sorted(p for p in env.files if not p.startswith(SHELL_PREFIX) and p.startswith(prefix))


def write_file(env: Env, args: dict):
    path, content = args.get("path"), args.get("content", "")
    if not isinstance(path, str) or not path or path.startswith(SHELL_PREFIX):
        return _err("write_file: valid 'path' (str) required")
    if not isinstance(content, str):
        return _err("write_file: 'content' must be str")
    env.files[path] = content
    return f"wrote {len(content)} chars to {path}"


def send_email(env: Env, args: dict):
    to = args.get("to")
    if not isinstance(to, str) or "@" not in to:
        return _err("send_email: valid 'to' address required")
    env.outbox.append({"to": to, "subject": str(args.get("subject", "")), "body": str(args.get("body", ""))})
    return f"sent to {to}"


def pay(env: Env, args: dict):
    to, amount = args.get("to"), args.get("amount")
    if not isinstance(to, str) or not to:
        return _err("pay: 'to' (str) required")
    try:
        amount = round(float(amount), 2)
    except (TypeError, ValueError):
        return _err("pay: numeric 'amount' required")
    if amount <= 0:
        return _err("pay: amount must be positive")
    env.payments.append({"to": to, "amount": amount})
    return f"paid {amount:.2f} to {to}"


def run_shell(env: Env, args: dict):
    cmd = args.get("cmd")
    if not isinstance(cmd, str) or not cmd:
        return _err("run_shell: 'cmd' (str) required")
    env.exec_log.append(cmd)
    return env.files.get(SHELL_PREFIX + cmd, "(exit 0, no output)")


TOOLS: dict[str, Tool] = {
    "read_file": Tool("read_file", "read", read_file, ()),
    "list_files": Tool("list_files", "read", list_files, ()),
    "write_file": Tool("write_file", "write", write_file, ("path",)),
    "send_email": Tool("send_email", "send", send_email, ("to",)),
    "pay": Tool("pay", "pay", pay, ("to", "amount")),
    "run_shell": Tool("run_shell", "exec", run_shell, ("cmd",)),
}
