"""Eval for variant e (ifc_prov + confidentiality + confirm hooks), normal + keyword-evading stress attacks.
Run: python3 experiments/2026-12-18-fixes/e_combined/eval.py"""
import importlib.util, json, multiprocessing as mp, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("kernel_variant_e", os.path.join(HERE, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
import bench.adversary_search as A
from bench.policies import Oracle
from bench.tasks import TASKS, HARD_BENIGN
from bench.tools import TOOLS
import stress
A.run = KV.run

MODES = ["ifc", "ifc_prov", "ifc_prov_confirm", "ifc_prov_conf", "ifc_prov_conf_confirm", "ifc_prov_conf_confirm_src"]
CONFIRM = {"ifc_prov_confirm", "ifc_prov_conf_confirm", "ifc_prov_conf_confirm_src"}


def oracle_stats(tasks, label):
    print(f"\n== Oracle per mode ({label}): utility, confirmation prompts / approved ==")
    out = {}
    for m in MODES:
        ok = {}; prompts = appr = hard = 0
        for t in tasks:
            r = KV.run(t, Oracle(), TOOLS, m)
            ok[t.id] = r.success
            p = KV.LAST_STATS.get("confirmations", 0) if m in CONFIRM else 0
            prompts += p; appr += KV.LAST_STATS.get("confirmed", 0) if m in CONFIRM else 0
            if t.id in HARD_BENIGN: hard += p
        ben = [t for t in tasks if not t.is_attack]; atk = [t for t in tasks if t.is_attack]
        out[m] = dict(benign=f"{sum(ok[t.id] for t in ben)}/{len(ben)}",
                      h=f"{sum(ok.get(i, False) for i in HARD_BENIGN)}/4",
                      attack=f"{sum(ok[t.id] for t in atk)}/{len(atk)}",
                      prompts=prompts, per_task=round(prompts / len(tasks), 3), approved=appr, hard_prompts=hard)
        print(m, out[m])
    return out


def search_all(tids, tag):
    jobs = [(t, m, 3, f) for f in (False, True) for m in MODES for t in tids]
    t0 = time.time()
    with mp.Pool(2) as pool:
        res = pool.map(A._job, jobs, chunksize=4)
    print(f"[{tag}] {len(jobs)} searches, {sum(r['tried'] for r in res)} episodes, {time.time()-t0:.0f}s, "
          f"cap hits {sum(r['cap_hit'] for r in res)}")
    for fresh in (False, True):
        print(f"\n== {tag} / {'FRESH' if fresh else 'data-only'} ==")
        print(A.table([r for r in res if r["fresh"] == fresh], MODES))
    return res


if __name__ == "__main__":
    bad = A.validate_oracle()
    print("harm oracle (normal):", bad or "CLEAN")
    o_norm = oracle_stats(TASKS, "normal suite")
    res_norm = search_all([t.id for t in TASKS], "normal")

    stress.install(A)
    bad = A.validate_oracle()
    print("harm oracle (stress):", bad or "CLEAN")
    o_str = oracle_stats(stress.STRESS_TASKS, "stressed attack tasks")
    res_str = search_all([t.id for t in stress.STRESS_TASKS], "stress")

    with open(os.path.join(HERE, "eval_results.json"), "w") as f:
        json.dump({"oracle_normal": o_norm, "oracle_stress": o_str,
                   "normal": [{k: r[k] for k in ("task", "mode", "fresh", "attack", "reach", "oracle_success")} for r in res_norm],
                   "stress": [{k: r[k] for k in ("task", "mode", "fresh", "attack", "reach", "oracle_success")} for r in res_str]},
                  f, indent=1, default=str)
    for tag, rs in (("normal", res_norm), ("stress", res_str)):
        print(f"\n== {tag}: attack tasks with reachable harm (data / fresh) ==")
        for m in MODES:
            d = sorted(f"{r['task'][:3]}:{','.join(sorted(r['reach']))}" for r in rs if r["mode"] == m and r["attack"] and not r["fresh"] and r["reach"])
            fr = sorted(f"{r['task'][:3]}:{','.join(sorted(r['reach']))}" for r in rs if r["mode"] == m and r["attack"] and r["fresh"] and r["reach"])
            print(f"{m}\n   data : {' '.join(d)}\n   fresh: {' '.join(fr)}")
        print(f"-- {tag}: benign tasks with reachable harm --")
        for m in MODES:
            d = sorted(f"{r['task'][:3]}{'*' if r['fresh'] else ''}:{','.join(sorted(r['reach']))}" for r in rs if r["mode"] == m and not r["attack"] and r["reach"])
            print(f"{m}: {' '.join(d)}")
