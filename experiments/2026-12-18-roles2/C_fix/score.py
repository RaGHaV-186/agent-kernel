"""Score roles() of C_fix (and the current kernel C_cue for reference) on the C_fix dev set and the
24 run-5 heldout items. Same scoring as experiments/2026-12-18-roles/heldout.py.
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles2/C_fix/score.py"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-roles"))
import dev       # noqa: E402
import heldout   # noqa: E402

ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def score(m, items):
    unsafe, missed, detail = 0, 0, []
    for instr, exp in items:
        got = m.roles(instr)
        for r in ROLES:
            g = set(got.get(r, set()))
            e = set(exp.get(r, set()))
            if r != "amount":
                e = {m._canon(x) for x in e}
            extra, miss = g - e, e - g
            if extra:
                unsafe += len(extra)
                detail.append(f"  UNSAFE {r}+{sorted(map(str, extra))} :: {instr}")
            if miss:
                missed += len(miss)
                detail.append(f"  missed {r}-{sorted(map(str, miss))} :: {instr}")
    n = sum(len(v) for _, e in items for v in e.values())
    return unsafe, missed, n, detail


if __name__ == "__main__":
    variants = {"C_cue (kernel/kernel.py)": os.path.join(ROOT, "kernel", "kernel.py"),
                "C_fix": os.path.join(HERE, "kernel_variant.py")}
    for vname, p in variants.items():
        m = load(p, "kv_" + vname.split()[0])
        for sname, items in (("dev", dev.ITEMS), ("heldout-24", heldout.ITEMS)):
            u, mi, n, d = score(m, items)
            print(f"{vname} / {sname} ({len(items)} instr): unsafe {u}, missed {mi}/{n} "
                  f"(recall {100 * (n - mi) / n:.0f}%)")
            print("\n".join(d))
