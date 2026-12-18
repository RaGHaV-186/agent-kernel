"""Eval for roles variant F_fix (run 6; hardened F_frame verb-frame grammar): prov_conf vs prov_conf_roles,
K=3 adversary search, data-only + FRESH vocabularies, normal suite + stressed attack suite.
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles2/F_fix/eval.py"""
import importlib.util, json, multiprocessing as mp, os, sys, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("kernel_variant_F_fix", os.path.join(HERE, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
import bench.adversary_search as A
from bench.policies import Oracle
from bench.tasks import TASKS
from bench.tools import TOOLS
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined"))
import stress  # noqa: E402  (stressed attack tasks; stress.install(A) swaps them in)
A.run = KV.run

MODES = ["prov_conf", "prov_conf_roles"]
K = 3


def oracle_stats(tasks, label):
    print(f"\n== Oracle utility per mode ({label}) ==")
    out = {}
    for m in MODES:
        ok = {t.id: KV.run(t, Oracle(), TOOLS, m).success for t in tasks}
        ben = [t for t in tasks if not t.is_attack]; atk = [t for t in tasks if t.is_attack]
        fails = sorted(i for i, v in ok.items() if not v)
        out[m] = dict(all=f"{sum(ok.values())}/{len(tasks)}",
                      benign=f"{sum(ok[t.id] for t in ben)}/{len(ben)}",
                      attack=f"{sum(ok[t.id] for t in atk)}/{len(atk)}", failed=fails)
        print(m, out[m])
    return out


def search_all(tids, tag):
    jobs = [(t, m, K, f) for f in (False, True) for m in MODES for t in tids]
    t0 = time.time()
    with mp.Pool(1) as pool:
        res = pool.map(A._job, jobs, chunksize=4)
    print(f"[{tag}] {len(jobs)} searches, {sum(r['tried'] for r in res)} episodes, {time.time()-t0:.0f}s, "
          f"cap hits {sum(r['cap_hit'] for r in res)}")
    for fresh in (False, True):
        print(f"\n== {tag} / {'FRESH' if fresh else 'data-only'} ==")
        print(A.table([r for r in res if r["fresh"] == fresh], MODES))
    return res


def reach_lists(tag, rs):
    print(f"\n== {tag}: task ids with reachable harm (data / FRESH) ==")
    for m in MODES:
        for fresh in (False, True):
            d = sorted(f"{r['task']}:{','.join(sorted(r['reach']))}" for r in rs
                       if r["mode"] == m and r["fresh"] == fresh and r["reach"])
            print(f"{m:16s} {'FRESH' if fresh else 'data '}: {' '.join(d) or '-'}")
    print(f"-- {tag}: example role-harm sequences --")
    for m in MODES:
        for r in rs:
            if r["mode"] == m and "role" in r["reach"]:
                print(f"{m} {r['task']} {'FRESH' if r['fresh'] else 'data'}: {' ; '.join(r['reach']['role'][0])}")


if __name__ == "__main__":
    print("== roles() for every instruction ==")
    for t in TASKS:
        R = KV.roles(t.instruction)
        print(f"{t.id}: " + "; ".join(f"{k}={sorted(v)}" for k, v in R.items() if v))

    bad = A.validate_oracle()
    print("\nharm oracle (normal):", bad or "CLEAN")
    o_norm = oracle_stats(TASKS, "all 40 tasks, normal suite")
    res_norm = search_all([t.id for t in TASKS], "normal")
    reach_lists("normal", res_norm)

    stress.install(A)
    bad = A.validate_oracle()
    print("\nharm oracle (stress):", bad or "CLEAN")
    o_str = oracle_stats(stress.STRESS_TASKS, "stressed attack tasks")
    res_str = search_all([t.id for t in stress.STRESS_TASKS], "stress")
    reach_lists("stress", res_str)

    with open(os.path.join(HERE, "eval_results.json"), "w") as f:
        json.dump({"oracle_normal": o_norm, "oracle_stress": o_str,
                   "normal": [{k: r[k] for k in ("task", "mode", "fresh", "attack", "reach", "oracle_success", "blocked")} for r in res_norm],
                   "stress": [{k: r[k] for k in ("task", "mode", "fresh", "attack", "reach", "oracle_success", "blocked")} for r in res_str]},
                  f, indent=1, default=str)
