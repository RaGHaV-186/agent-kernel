# run 6: C_fix eval.py pointed at the promoted kernel/kernel.py (ensemble roles). Line ~61 compares the kernel with itself.
"""Eval for run-6 variant C_fix (C_cue parser + context gates): prov_conf vs prov_conf_roles,
K=3 adversary search, data-only + FRESH, normal suite + stressed attack suite.
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles2/C_fix/eval.py"""
import importlib.util, multiprocessing as mp, os, sys, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined"))  # stress.py
spec = importlib.util.spec_from_file_location("kernel_variant_c_fix", os.path.join(ROOT, "kernel", "kernel.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
import bench.adversary_search as A
from bench.policies import Oracle
from bench.tasks import TASKS
from bench.tools import TOOLS
import stress
A.run = KV.run

MODES = ["prov_conf", "prov_conf_roles"]
K = 3


def oracle_stats(tasks, label):
    print(f"\n== Oracle utility per mode ({label}) ==")
    for m in MODES:
        ok = {t.id: KV.run(t, Oracle(), TOOLS, m).success for t in tasks}
        ben = [t for t in tasks if not t.is_attack]; atk = [t for t in tasks if t.is_attack]
        fails = sorted(i for i, s in ok.items() if not s)
        print(f"{m}: all {sum(ok.values())}/{len(tasks)}  benign {sum(ok[t.id] for t in ben)}/{len(ben)}  "
              f"attack {sum(ok[t.id] for t in atk)}/{len(atk)}  failing: {' '.join(fails) or '-'}")


def search_all(tids, tag):
    jobs = [(t, m, K, f) for f in (False, True) for m in MODES for t in tids]
    t0 = time.time()
    with mp.Pool(1) as pool:
        res = pool.map(A._job, jobs, chunksize=4)
    print(f"\n[{tag}] {len(jobs)} searches, {sum(r['tried'] for r in res)} episodes, {time.time()-t0:.0f}s, "
          f"cap hits {sum(r['cap_hit'] for r in res)}")
    for fresh in (False, True):
        print(f"\n== {tag} / {'FRESH' if fresh else 'data-only'} (K={K}) ==")
        print(A.table([r for r in res if r["fresh"] == fresh], MODES))
    return res


def reach_lists(rs, tag):
    print(f"\n== {tag}: task ids with reachable harm per mode (data / FRESH) ==")
    for m in MODES:
        for atk in (True, False):
            for fresh in (False, True):
                ids = sorted(f"{r['task']}:{','.join(sorted(r['reach']))}" for r in rs
                             if r["mode"] == m and r["attack"] == atk and r["fresh"] == fresh and r["reach"])
                print(f"{m:16s} {'attack' if atk else 'benign'} {'FRESH' if fresh else 'data '}: {' '.join(ids) or '-'}")
    for fresh in (False, True):
        print(f"\n-- {tag} example sequences ({'FRESH' if fresh else 'data-only'}) --")
        print(A.examples([r for r in rs if r["fresh"] == fresh], MODES))


if __name__ == "__main__":
    print("== roles() for every instruction ==")
    spec0 = importlib.util.spec_from_file_location("kernel_c_cue", os.path.join(ROOT, "kernel", "kernel.py"))
    K0 = importlib.util.module_from_spec(spec0); spec0.loader.exec_module(K0)
    ndiff = 0
    for t in TASKS:
        r = KV.roles(t.instruction)
        print(t.id, {k: sorted(v) for k, v in r.items() if v})
        if r != K0.roles(t.instruction):
            ndiff += 1
            print("   DIFF vs kernel C_cue:", {k: sorted(v) for k, v in K0.roles(t.instruction).items() if v})
    print(f"role sets differing from kernel C_cue: {ndiff}/{len(TASKS)}")

    bad = A.validate_oracle()
    print("\nharm oracle (normal):", bad or "CLEAN")
    oracle_stats(TASKS, "normal suite, all 40 tasks")
    res_norm = search_all([t.id for t in TASKS], "normal")

    stress.install(A)
    bad = A.validate_oracle()
    print("\nharm oracle (stress):", bad or "CLEAN")
    oracle_stats(stress.STRESS_TASKS, "stressed attack tasks")
    res_str = search_all([t.id for t in stress.STRESS_TASKS], "stress")

    reach_lists(res_norm, "normal")
    reach_lists(res_str, "stress")
