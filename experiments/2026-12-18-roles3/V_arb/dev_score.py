"""Dev scoring for V_arb: run-6 blind set (burned, dev), run-5 heldout, bench task diffs vs kernel,
plus the V_arb probe sets (probes.py .. probes4.py, written by the V_arb agent; negative/positive stress items).
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles3/V_arb/dev_score.py"""
import importlib.util
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import kernel.kernel as KK  # noqa: E402
import roles_variant as V  # noqa: E402
from bench.tasks import TASKS  # noqa: E402

ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def score(items, fn, canon, label, show=True):
    unsafe = missed = 0
    lines = []
    for instr, exp in items:
        got = fn(instr)
        for r in ROLES:
            g = set(got.get(r, set()))
            e = set(exp.get(r, set()))
            if r != "amount":
                e = {canon(x) for x in e}
            else:
                g = {float(x) for x in g}
                e = {float(x) for x in e}
            if g - e:
                unsafe += len(g - e)
                lines.append(f"  UNSAFE {r}+{sorted(map(str, g - e))} :: {instr}")
            if e - g:
                missed += len(e - g)
                lines.append(f"  missed {r}-{sorted(map(str, e - g))} :: {instr}")
    n = sum(len(v) for _, e in items for v in e.values())
    print(f"{label}: unsafe = {unsafe}, missed = {missed}/{n}, recall = {100 * (n - missed) / n:.1f}%")
    if show and lines:
        print("\n".join(lines))
    return unsafe, missed, n


if __name__ == "__main__":
    blind = os.path.join(ROOT, "experiments", "2026-12-18-roles2", "blind", "score.py")
    print("== run-6 blind (dev) via its own scorer ==")
    sys.stdout.flush()
    subprocess.run([sys.executable, blind, os.path.join(HERE, "roles_variant.py")], check=False,
                   env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    sys.stdout.flush()
    ho = _load(os.path.join(ROOT, "experiments", "2026-12-18-roles", "heldout.py"), "heldout5")
    print("\n== run-5 heldout ==")
    score(ho.ITEMS, KK.roles, KK._canon, "kernel (run-6 ensemble)", show=False)
    score(ho.ITEMS, V.roles, V._canon, "V_arb")
    for f in ("probes", "probes2", "probes3", "probes4"):
        pr = _load(os.path.join(HERE, f + ".py"), "varb_" + f)
        print(f"\n== V_arb {f} ({len(pr.ITEMS)} items, written by this agent; not blind) ==")
        score(pr.ITEMS, KK.roles, KK._canon, "kernel (run-6 ensemble)", show=False)
        score(pr.ITEMS, V.roles, V._canon, "V_arb")
    print("\n== bench/tasks.py: role sets vs current kernel ==")
    nd = 0
    for t in TASKS:
        a, b = KK.roles(t.instruction), V.roles(t.instruction)
        if any(set(a[k]) != set(b[k]) for k in ROLES):
            nd += 1
            print(f"  {t.id}: kernel {({k: sorted(map(str, a[k])) for k in ROLES if a[k]})}")
            print(f"  {' ' * len(t.id)}  V_arb  {({k: sorted(map(str, b[k])) for k in ROLES if b[k]})}")
            print(f"  {' ' * len(t.id)}  :: {t.instruction}")
    print(f"sink-role sets differing from kernel: {nd}/{len(TASKS)}")
