"""Dev diagnostics for V_gate: every kernel sink-role value on the dev sets (run-6 blind, blind2 — both
BURNED) and the 40 bench instructions whose gate verdict is not WHOLE, plus totals per verdict.
Run: PYTHONDONTWRITEBYTECODE=1 python3 -B experiments/2026-12-18-roles4/V_gate/dev.py"""
import collections
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "experiments", "2026-12-18-roles3"),
                os.path.join(ROOT, "experiments", "2026-12-18-roles2", "blind")]
spec = importlib.util.spec_from_file_location("v_gate_rv", os.path.join(HERE, "roles_variant.py"))
RV = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RV)
from blind2.blind2_items import ITEMS as B2  # noqa: E402
from blind_items import ITEMS as B1  # noqa: E402
from bench.tasks import TASKS  # noqa: E402

sets = [("blind2", B2), ("run6-blind", B1), ("bench", [(t.instruction, None) for t in TASKS])]
for name, items in sets:
    cnt = collections.Counter()
    print(f"\n== {name} ==")
    for instr, exp in items:
        for r, v, verdict, rep in RV.explain(instr):
            cnt[verdict] += 1
            if verdict != "whole":
                e = None
                if exp is not None:
                    ev = exp.get(r, set())
                    e = (float(v) in {float(x) for x in ev}) if r == "amount" else (RV._canon(v) in {RV._canon(x) for x in ev})
                print(f"  {verdict:9s} {r}={v!r} rep={rep!r} expected={e} :: {instr}")
    print("  totals:", dict(cnt))
