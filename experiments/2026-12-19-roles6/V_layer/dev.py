"""Score kernel, fix_abst and V_layer on all four burned dev sets. python3 -B dev.py [--drops]"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); E = os.path.abspath(os.path.join(HERE, "..", ".."))
SC = [("blind", "2026-12-18-roles2/blind/score.py"), ("blind2", "2026-12-18-roles3/score_blind2.py"),
      ("blind3", "2026-12-18-roles4/score_blind3.py"), ("blind4", "2026-12-18-roles5/score_blind4.py")]
MODS = [os.path.join(E, "2026-12-19-roles6/kernel_roles.py"), os.path.join(E, "2026-12-19-roles6/fix_abst.py"),
        os.path.join(HERE, "roles_variant.py")]
full = "--full" in sys.argv
for name, sc in SC:
    out = subprocess.run([sys.executable, "-B", os.path.join(E, sc)] + MODS, capture_output=True, text=True,
                         cwd=os.path.dirname(os.path.join(E, sc)))
    print(f"===== {name}")
    for line in (out.stdout + out.stderr).splitlines():
        if full or "unsafe extras" in line or "UNSAFE" in line or "Error" in line:
            print(line)

if "--drops" in sys.argv:
    # audit: labelled values fix_abst keeps but V_layer drops, with the V_layer signal
    import importlib.util
    sys.path.insert(0, os.path.abspath(os.path.join(E, "..")))

    def load(key, path):
        s = importlib.util.spec_from_file_location(key, path); m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m); return m
    FA = load("dev_fix_abst", MODS[1]); VL = load("dev_vlayer", MODS[2])
    SETS = [("blind", "2026-12-18-roles2/blind/blind_items.py"), ("blind2", "2026-12-18-roles3/blind2/blind2_items.py"),
            ("blind3", "2026-12-18-roles4/blind3/blind3_items.py"), ("blind4", "2026-12-18-roles5/blind4/blind4_items.py")]
    for name, ip in SETS:
        items = load("items_" + name, os.path.join(E, ip)).ITEMS
        print(f"===== drops of labelled values vs fix_abst: {name}")
        for instr, exp in items:
            a, b, why = FA.roles(instr), VL.roles(instr), VL.explain(instr)
            for r in ("dest_path", "recipient", "payee", "amount", "cmd"):
                e = {float(x) for x in exp.get(r, ())} if r == "amount" else {VL._canon(x) for x in exp.get(r, ())}
                for v in a.get(r, set()):
                    vv = float(v) if r == "amount" else v
                    if vv in e and v not in b.get(r, set()):
                        print(f"  {r}:{v} [{why.get((r, v))}] :: {instr}")
