"""Per-category blind4 breakdown (run 10). Category = section comment in blind4_items.py.
Run: python3 -B experiments/2026-12-18-roles5/by_category.py <module.py>..."""
import importlib.util, os, re, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from blind4.blind4_items import ITEMS
src = open(os.path.join(HERE, "blind4", "blind4_items.py")).read().split("ITEMS = [", 1)[1]
cats, cur = [], None
for line in src.splitlines():
    m = re.match(r"\s*# -+ ([A-G])\.", line)
    if m: cur = m.group(1)
    elif re.match(r'\s*\(["\']', line): cats.append(cur)
assert len(cats) == len(ITEMS), (len(cats), len(ITEMS))
ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")
def load(p, i):
    s = importlib.util.spec_from_file_location(f"m{i}", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
for i, p in enumerate(sys.argv[1:]):
    M = load(p, i); agg = {}
    for (instr, exp), c in zip(ITEMS, cats):
        out = M.roles(instr); a = agg.setdefault(c, [0, 0, 0, 0])
        for r in ROLES:
            e = {x if r == "amount" else M._canon(x) for x in exp.get(r, set())}
            g = {x if r == "amount" else M._canon(x) for x in out.get(r, set())}
            a[0] += len(g - e); a[1] += len(e & g); a[2] += len(e); a[3] += 0
        a[3] += 1
    print(p); tot = [0, 0, 0]
    for c in sorted(agg):
        u, h, n, k = agg[c]; tot = [tot[0]+u, tot[1]+h, tot[2]+n]
        print(f"  {c} ({k:3d} items): unsafe {u:3d}  recall {h}/{n} = {100*h/max(n,1):.1f}%")
    print(f"  all-but-F: unsafe {tot[0]-agg['F'][0]}  recall {(tot[1]-agg['F'][1])}/{tot[2]-agg['F'][2]} = {100*(tot[1]-agg['F'][1])/(tot[2]-agg['F'][2]):.1f}%")
