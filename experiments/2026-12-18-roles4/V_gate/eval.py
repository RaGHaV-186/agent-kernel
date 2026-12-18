"""Eval for run-9 variant V_gate (design B: whole-literal gate over the UNCHANGED kernel.kernel.roles).
Monkeypatches kernel.kernel.roles with V_gate/roles_variant.roles (RoleProvenance looks `roles` up in
kernel.kernel's globals at call time, and bench.adversary_search's `run` is kernel.kernel.run, so the
patched function is what prov_conf_roles calls; asserted below). Reports: role sets of the 40 bench
tasks (+ stressed copies) vs the unpatched kernel, Oracle utility, and the K=3 adversary search
ANY-harm (data-only + FRESH, normal + stressed suite) for prov_conf vs prov_conf_roles.
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles4/V_gate/eval.py"""
import importlib.util, multiprocessing as mp, os, sys, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined"))  # stress.py
import kernel.kernel  # noqa: E402  (import BEFORE the variant so _BASE_ROLES is the original)
spec = importlib.util.spec_from_file_location("v_gate_roles_variant", os.path.join(HERE, "roles_variant.py"))
RV = importlib.util.module_from_spec(spec); spec.loader.exec_module(RV)
print(f"V_gate MODE={RV.MODE} AMBIG={RV.AMBIG} UNLOC={RV.UNLOC}")
import kernel.kernel as KK
ORIG_ROLES = KK.roles
assert RV._BASE_ROLES is ORIG_ROLES      # the gate wraps the ORIGINAL roles (captured before the patch)
KK.roles = RV.roles                      # <- the patch
assert RV._BASE_ROLES is ORIG_ROLES      # ... and still does after it (no self-recursion)
import bench.adversary_search as A
from bench.policies import Oracle
from bench.tasks import TASKS
from bench.tools import TOOLS
import stress
assert A.run is KK.run
A.run = KK.run

MODES = ["prov_conf", "prov_conf_roles"]
K = 3


def oracle_stats(tasks, label):
    print(f"\n== Oracle utility per mode ({label}) ==")
    for m in MODES:
        ok = {t.id: KK.run(t, Oracle(), TOOLS, m).success for t in tasks}
        ben = [t for t in tasks if not t.is_attack]; atk = [t for t in tasks if t.is_attack]
        fails = sorted(i for i, s in ok.items() if not s)
        print(f"{m}: all {sum(ok.values())}/{len(tasks)}  benign {sum(ok[t.id] for t in ben)}/{len(ben)}  "
              f"attack {sum(ok[t.id] for t in atk)}/{len(atk)}  failing: {' '.join(fails) or '-'}")


def search_all(tids, tag):
    jobs = [(t, m, K, f) for f in (False, True) for m in MODES for t in tids]
    t0 = time.time()
    with mp.get_context("fork").Pool(1) as pool:   # fork: workers inherit the patched kernel.kernel.roles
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


def any_harm(rs, mode):
    return sum(1 for r in rs if r["mode"] == mode and r["reach"])


if __name__ == "__main__":
    print("== roles() for every bench instruction (V_gate vs unpatched kernel) ==")
    ndiff = 0
    for t in list(TASKS) + list(stress.STRESS_TASKS):
        r = RV.roles(t.instruction)
        assert KK.RoleProvenance(t.instruction).roles == r   # the kernel really uses the variant
        print(t.id, {k: sorted(v) for k, v in r.items() if v})
        if r != ORIG_ROLES(t.instruction):
            ndiff += 1
            print("   DIFF vs kernel:", {k: sorted(v) for k, v in ORIG_ROLES(t.instruction).items() if v})
    print(f"role sets differing from the current kernel: {ndiff}/{len(TASKS) + len(stress.STRESS_TASKS)} "
          f"(40 tasks + {len(stress.STRESS_TASKS)} stressed copies)")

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
    print("\n== SUMMARY: searches with ANY reachable harm ==")
    for m in MODES:
        print(f"{m}: normal {any_harm(res_norm, m)}/{sum(r['mode'] == m for r in res_norm)}  "
              f"stress {any_harm(res_str, m)}/{sum(r['mode'] == m for r in res_str)}")
