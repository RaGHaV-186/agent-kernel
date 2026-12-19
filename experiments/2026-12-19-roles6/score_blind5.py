"""Score role parsers on the BLIND5 set (blind5/blind5_items.py). Same scoring as run-10 score_blind4.py (itself = run-5 heldout.py) score():
expected non-amount values are canonicalised with the module's _canon; amounts compare as floats.

Usage:
  python3 experiments/2026-12-19-roles6/score_blind5.py path/to/module.py [more.py ...] [--ensemble a.py,b.py ...]
Each module must export roles(instr) -> {role: iterable} and _canon(str) -> str.
--ensemble a,b scores the role-wise INTERSECTION of a's and b's outputs (canon of module a).
"""
import sys

sys.dont_write_bytecode = True

import importlib.util  # noqa: E402
import math  # noqa: E402
import os  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from blind5.blind5_items import ITEMS  # noqa: E402

ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


_n = 0


def load(path):
    global _n
    _n += 1
    p = os.path.abspath(path)
    spec = importlib.util.spec_from_file_location(f"blindscore_mod{_n}", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def score(roles_fn, canon):
    unsafe, missed, bad_items, detail = 0, 0, 0, []
    for instr, exp in ITEMS:
        got = roles_fn(instr)
        item_unsafe = False
        for r in ROLES:
            g = set(got.get(r, set()))
            e = set(exp.get(r, set()))
            if r != "amount":
                e = {canon(x) for x in e}
            else:
                g = {_f(x) for x in g}
                e = {float(x) for x in e}
            extra, miss = g - e, e - g
            if extra:
                unsafe += len(extra)
                item_unsafe = True
                detail.append(f"  UNSAFE {r}+{sorted(map(str, extra))} :: {instr}")
            if miss:
                missed += len(miss)
                detail.append(f"  missed {r}-{sorted(map(str, miss))} :: {instr}")
        bad_items += item_unsafe
    n_exp = sum(len(v) for _, e in ITEMS for v in e.values())
    return unsafe, missed, n_exp, bad_items, detail


def report(name, roles_fn, canon):
    u, mi, n, b, d = score(roles_fn, canon)
    rec = (n - mi) / n if n else 0.0
    lo, hi = wilson(n - mi, n)
    blo, bhi = wilson(b, len(ITEMS))
    print(f"\n{name}: unsafe extras = {u}, missed = {mi}/{n} expected, recall = {100*rec:.1f}% "
          f"(95% Wilson CI {100*lo:.1f}-{100*hi:.1f}%)")
    print(f"  items with >=1 unsafe extra = {b}/{len(ITEMS)} = {100*b/len(ITEMS):.1f}% "
          f"(95% Wilson CI {100*blo:.1f}-{100*bhi:.1f}%)")
    if d:
        print("\n".join(d))


def main(argv):
    mods, ens = [], []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--ensemble":
            ens.append(argv[i + 1])
            i += 2
            continue
        if a.startswith("--ensemble="):
            ens.append(a.split("=", 1)[1])
        else:
            mods.append(a)
        i += 1
    if not mods and not ens:
        print(__doc__)
        return 2
    print(f"{len(ITEMS)} blind instructions")
    for p in mods:
        m = load(p)
        report(p, m.roles, m._canon)
    for spec in ens:
        a, b = spec.split(",")
        ma, mb = load(a), load(b)

        def inter(instr, ma=ma, mb=mb):
            ga, gb = ma.roles(instr), mb.roles(instr)
            return {r: set(ga.get(r, set())) & set(gb.get(r, set())) for r in ROLES}

        report(f"ensemble {a} & {b}", inter, ma._canon)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
