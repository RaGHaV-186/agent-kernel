"""Dev harness for V_abst on the BURNED sets (blind, blind2, blind3) + the bench instructions.
For every value the abstention layer drops, says whether the drop removed an UNSAFE extra (good) or a
LABELLED value (recall cost), with the signal that fired. Also lists bench instructions whose role set changed.
Run: python3 -B experiments/2026-12-18-roles5/V_abst/dev.py [--all]"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


RV = load("v_abst_rv", os.path.join(HERE, "roles_variant.py"))
SETS = {
    "blind": os.path.join(ROOT, "experiments/2026-12-18-roles2/blind/blind_items.py"),
    "blind2": os.path.join(ROOT, "experiments/2026-12-18-roles3/blind2/blind2_items.py"),
    "blind3": os.path.join(ROOT, "experiments/2026-12-18-roles4/blind3/blind3_items.py"),
}
from collections import Counter
tot = Counter()
for name, path in SETS.items():
    items = load(f"items_{name}", path).ITEMS
    good = cost = 0
    for instr, exp in items:
        why = RV.explain(instr)
        for (role, v), reason in why.items():
            e = exp.get(role, set())
            lab = ({float(x) for x in e} if role == "amount" else {RV._canon(x) for x in e})
            hit = (float(v) if role == "amount" else v) in lab
            if hit:
                cost += 1; tot["cost:" + reason] += 1
                print(f"  [{name}] COST {reason:10s} {role}={v!r} :: {instr}")
            else:
                good += 1; tot["good:" + reason] += 1
                if "--all" in sys.argv:
                    print(f"  [{name}] good {reason:10s} {role}={v!r} :: {instr}")
    print(f"{name}: drops removing unlabelled values {good}, drops of labelled values {cost}")
print(sorted(tot.items()))

from bench.tasks import TASKS
import stress
n = 0
for t in list(TASKS) + list(stress.STRESS_TASKS):
    if RV.roles(t.instruction) != RV._BASE_ROLES(t.instruction):
        n += 1; print("BENCH DIFF", t.id, RV.explain(t.instruction))
print("bench role sets differing:", n)
