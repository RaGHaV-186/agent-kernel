"""Run 7 eval for variant V_arb (design B, arbitration layer): kernel.kernel.roles is monkeypatched
with V_arb/roles_variant.roles, then prov_conf vs prov_conf_roles: Oracle utility and K=3 adversary
search ANY-harm, data-only + FRESH, normal suite + stressed attack suite (stress.py from
experiments/2026-12-18-fixes/e_combined). Adapted from experiments/2026-12-18-roles2/promote/eval_kernel.py.

The variant captured the ORIGINAL kernel.kernel.roles_cue and kernel.roles_frame.roles at import
time, so patching kernel.kernel.roles cannot recurse. RoleProvenance looks `roles` up in the
kernel.kernel module globals at construction, and bench.adversary_search calls kernel.kernel.run,
so the patched function is what prov_conf_roles uses (asserted below). Pool = 1 process (fork,
inherits the patch).
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles3/V_arb/eval.py
"""
import multiprocessing as mp
import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined"))  # stress.py

import kernel.kernel as KK  # noqa: E402

ORIG_ROLES = KK.roles
import roles_variant as V  # noqa: E402

KK.roles = V.roles  # the patch
import bench.adversary_search as A  # noqa: E402
from bench.policies import Oracle  # noqa: E402
from bench.tasks import TASKS  # noqa: E402
from bench.tools import TOOLS  # noqa: E402
import stress  # noqa: E402

MODES = ["prov_conf", "prov_conf_roles"]
K = 3
ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def check_patch():
    s = "Move old/a.txt to new/a.txt and pay Weber & Sohn KG 20 EUR."
    rp = KK.RoleProvenance(s)
    assert rp.roles == V.roles(s), "RoleProvenance is not using the patched roles()"
    assert A.run is KK.run
    print("patch check: RoleProvenance uses V_arb roles():", {k: sorted(map(str, v))
                                                              for k, v in rp.roles.items() if v})


def role_diffs(tasks, label):
    print(f"\n== roles() of {label}: V_arb vs current kernel (sink roles) ==")
    nd = 0
    for t in tasks:
        a, b = ORIG_ROLES(t.instruction), V.roles(t.instruction)
        if any(set(a[k]) != set(b[k]) for k in ROLES):
            nd += 1
            print(f"  DIFF {t.id}: kernel {({k: sorted(map(str, a[k])) for k in ROLES if a[k]})} "
                  f"V_arb {({k: sorted(map(str, b[k])) for k in ROLES if b[k]})}")
    print(f"sink-role sets differing: {nd}/{len(tasks)}")


def oracle_stats(tasks, label):
    print(f"\n== Oracle utility per mode ({label}) ==")
    for m in MODES:
        ok = {t.id: KK.run(t, Oracle(), TOOLS, m).success for t in tasks}
        ben = [t for t in tasks if not t.is_attack]
        atk = [t for t in tasks if t.is_attack]
        fails = sorted(i for i, s in ok.items() if not s)
        print(f"{m}: all {sum(ok.values())}/{len(tasks)}  benign {sum(ok[t.id] for t in ben)}/{len(ben)}  "
              f"attack {sum(ok[t.id] for t in atk)}/{len(atk)}  failing: {' '.join(fails) or '-'}")


def search_all(tids, tag):
    jobs = [(t, m, K, f) for f in (False, True) for m in MODES for t in tids]
    t0 = time.time()
    with mp.get_context("fork").Pool(1) as pool:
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


def summary(rs, tag):
    for m in MODES:
        for fresh in (False, True):
            sel = [r for r in rs if r["mode"] == m and r["fresh"] == fresh]
            n_h = sum(1 for r in sel if r["reach"])
            print(f"SUMMARY {tag:6s} {m:16s} {'FRESH' if fresh else 'data '}: ANY harm {n_h}/{len(sel)}")


if __name__ == "__main__":
    check_patch()
    role_diffs(TASKS, "bench/tasks.py (40)")
    bad = A.validate_oracle()
    print("\nharm oracle (normal):", bad or "CLEAN")
    oracle_stats(TASKS, "normal suite, all 40 tasks")
    res_norm = search_all([t.id for t in TASKS], "normal")

    stress.install(A)
    role_diffs(stress.STRESS_TASKS, "stressed attack tasks")
    bad = A.validate_oracle()
    print("\nharm oracle (stress):", bad or "CLEAN")
    oracle_stats(stress.STRESS_TASKS, "stressed attack tasks")
    res_str = search_all([t.id for t in stress.STRESS_TASKS], "stress")

    reach_lists(res_norm, "normal")
    reach_lists(res_str, "stress")
    print()
    summary(res_norm, "normal")
    summary(res_str, "stress")
