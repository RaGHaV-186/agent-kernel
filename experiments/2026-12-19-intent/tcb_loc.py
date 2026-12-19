"""Run 14: lines of code that decide sink ROLES in the trusted path (non-blank, non-comment-only lines).
Usage: python3 -B experiments/2026-12-19-intent/tcb_loc.py"""
import ast, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def sloc(lines):
    return sum(1 for l in lines if l.strip() and not l.strip().startswith("#"))


def span(path, names):
    src = open(path).read(); tree = ast.parse(src); lines = src.splitlines(); n = 0
    for node in tree.body:
        if getattr(node, "name", None) in names or (isinstance(node, ast.Assign) and any(
                getattr(t, "id", None) in names for t in node.targets)):
            n += sloc(lines[node.lineno - 1:node.end_lineno])
    return n


mods = ["roles_lit.py", "roles_cue.py", "roles_frame.py", "roles_abst.py", "roles_seg.py", "roles_gate.py"]
parser = {m: sloc(open(os.path.join(ROOT, "kernel", m)).read().splitlines()) for m in mods}
kp = os.path.join(ROOT, "kernel", "kernel.py")
tree = ast.parse(open(kp).read())
role_fns = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and (
    n.name.startswith("_") and n.name[1:].split("_")[0] in {"role", "back", "gov", "sentence", "coord", "copy", "path",
    "email", "payee", "amount", "cmd", "is", "clause", "negated", "prev", "conditional", "declarative", "question",
    "subject", "gated", "pay", "drafting", "from"} or n.name in {"roles_cue_run6", "roles_cue", "roles", "roles_base",
                                                                 "RoleProvenance"})]
kroles = span(kp, set(role_fns))
intent = span(kp, {"IntentProvenance"})
P = sum(parser.values()) + kroles
print("parser modules:", parser, "sum", sum(parser.values()))
print("kernel.py role functions:", len(role_fns), "defs,", kroles, "SLOC")
print(f"P (parser route) role-deciding SLOC: {P}")
print(f"U (intent route) role-deciding SLOC: IntentProvenance = {intent}")
print(f"reduction: {100 * (1 - intent / P):.1f}%")
