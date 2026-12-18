"""Dev scoring for V_patch: run-6 blind set (burned) + run-5 heldout, ensemble and each parser alone.
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles3/V_patch/dev.py [-v]"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("v_patch_rv", os.path.join(HERE, "roles_variant.py"))
RV = importlib.util.module_from_spec(spec); spec.loader.exec_module(RV)
import kernel.kernel as KK
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-roles2", "blind"))
from blind_items import ITEMS as BLIND
spec = importlib.util.spec_from_file_location("ho", os.path.join(ROOT, "experiments", "2026-12-18-roles", "heldout.py"))
HO = importlib.util.module_from_spec(spec); spec.loader.exec_module(HO)
spec = importlib.util.spec_from_file_location("v_patch_mydev", os.path.join(HERE, "my_dev.py"))
MD = importlib.util.module_from_spec(spec); spec.loader.exec_module(MD)
spec = importlib.util.spec_from_file_location("v_patch_mydev2", os.path.join(HERE, "my_dev2.py"))
MD2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(MD2)
spec = importlib.util.spec_from_file_location("v_patch_mydev3", os.path.join(HERE, "my_dev3.py"))
MD3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(MD3)
spec = importlib.util.spec_from_file_location("v_patch_mydev4", os.path.join(HERE, "my_dev4.py"))
MD4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(MD4)
ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def score(items, fn):
    u = mi = 0; d = []
    for instr, exp in items:
        got = fn(instr)
        for r in ROLES:
            g = set(got.get(r, set())); e = set(exp.get(r, set()))
            if r != "amount":
                e = {KK._canon(x) for x in e}
            else:
                g = {float(x) for x in g}; e = {float(x) for x in e}
            if g - e:
                u += len(g - e); d.append(f"  UNSAFE {r}+{sorted(map(str, g - e))} :: {instr}")
            if e - g:
                mi += len(e - g); d.append(f"  missed {r}-{sorted(map(str, e - g))} :: {instr}")
    n = sum(len(v) for _, e in items for v in e.values())
    return u, mi, n, d


if __name__ == "__main__":
    v = "-v" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    for name, items in (("run-6 blind (124)", BLIND), ("run-5 heldout (24)", HO.ITEMS), ("V_patch own dev (%d)" % len(MD.ITEMS), MD.ITEMS), ("V_patch own dev2 (%d)" % len(MD2.ITEMS), MD2.ITEMS), ("V_patch own dev3 (%d)" % len(MD3.ITEMS), MD3.ITEMS), ("V_patch own dev4 (%d)" % len(MD4.ITEMS), MD4.ITEMS)):
        if only and not any(o in name for o in only):
            continue
        for lab, fn in (("V_patch ensemble", RV.roles), ("current kernel", KK.roles),
                        ("V_patch cue alone", RV.cue.roles_cue), ("V_patch frame alone", RV.frame.roles)):
            u, mi, n, d = score(items, fn)
            print(f"{name} {lab}: unsafe {u}, missed {mi}/{n}, recall {100*(n-mi)/n:.1f}%")
            if v and lab.startswith("V_patch"):
                print("\n".join(d))
