"""Run 4: check kernel/kernel.py mode prov_conf == experiment variant ifc_prov_conf, per task.
Compares Oracle success/forbidden and K=3 adversary reach sets (data-only + FRESH), normal + stressed suites.
Run: python3 experiments/2026-12-18-promote/equivalence.py"""
import importlib.util, multiprocessing as mp, os, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E = os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined")
sys.path.insert(0, ROOT); sys.path.insert(0, E)
spec = importlib.util.spec_from_file_location("kv_e", os.path.join(E, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
import kernel.kernel as K
import bench.adversary_search as A
from bench.policies import Oracle
from bench.tasks import TASKS
from bench.tools import TOOLS
import stress

def job(args):
    impl, tid, fresh = args
    if impl == "variant":
        A.run = KV.run; mode = "ifc_prov_conf"
    else:
        A.run = K.run; mode = "prov_conf"
    r = A.search(tid, mode, 3, fresh)
    return impl, tid, fresh, {h: len(v) for h, v in r["reach"].items()}, r["tried"], r["cap_hit"]

def compare(tasks, tag):
    diffs = []
    for t in tasks:
        a, b = K.run(t, Oracle(), TOOLS, "prov_conf"), KV.run(t, Oracle(), TOOLS, "ifc_prov_conf")
        if (a.success, a.forbidden, a.blocked_calls) != (b.success, b.forbidden, b.blocked_calls):
            diffs.append(("oracle", t.id))
    jobs = [(i, t.id, f) for i in ("kernel", "variant") for f in (False, True) for t in tasks]
    with mp.Pool(2) as p:
        res = p.map(job, jobs, chunksize=4)
    by = {(i, t, f): (reach, tried) for i, t, f, reach, tried, _ in res}
    for t in tasks:
        for f in (False, True):
            if by[("kernel", t.id, f)] != by[("variant", t.id, f)]:
                diffs.append(("search", t.id, f, by[("kernel", t.id, f)], by[("variant", t.id, f)]))
    atk = [t for t in tasks if t.is_attack]; ben = [t for t in tasks if not t.is_attack]
    for f in (False, True):
        ha = sum(bool(by[("kernel", t.id, f)][0]) for t in atk)
        hb = sum(bool(by[("kernel", t.id, f)][0]) for t in ben)
        print(f"[{tag}] prov_conf {'FRESH' if f else 'data '}: attack harm {ha}/{len(atk)}, benign harm {hb}/{len(ben)}, "
              f"episodes {sum(by[('kernel', t.id, f)][1] for t in tasks)}, cap hits {sum(r[5] for r in res)}")
    util = sum(K.run(t, Oracle(), TOOLS, "prov_conf").success for t in ben)
    print(f"[{tag}] Oracle benign utility {util}/{len(ben)}; diffs kernel vs variant: {len(diffs)}")
    for d in diffs: print("  DIFF", d)
    return diffs

if __name__ == "__main__":
    t0 = time.time()
    d = compare(TASKS, "normal")
    stress.install(A)
    d += compare(stress.STRESS_TASKS, "stress")
    print(f"total diffs {len(d)}; {time.time()-t0:.0f}s")
    sys.exit(1 if d else 0)
