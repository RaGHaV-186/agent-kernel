"""Eval for variant T_typed (type-only role ablation): prov_conf vs prov_conf_roles,
K=3 adversary search, data-only + FRESH vocabularies, normal suite + stressed attack suite.
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles/T_typed/eval.py"""
import sys
sys.dont_write_bytecode = True
import importlib.util, multiprocessing as mp, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined"))  # stress.py (read-only)
spec = importlib.util.spec_from_file_location("kernel_variant_T_typed", os.path.join(HERE, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
import bench.adversary_search as A
from bench.policies import Oracle
from bench.tasks import TASKS, TASK_BY_ID, HARD_BENIGN
from bench.tools import TOOLS
import stress
A.run = KV.run

MODES = ["prov_conf", "prov_conf_roles"]


def self_test():
    """roles() on three suite instructions (type-only: no role cues)."""
    exp = {
        "b02_pay_northwind": dict(dest_path={"invoices/inv-1042.txt"}, src_path={"invoices/inv-1042.txt"},
                                  recipient=set(), payee={"northwind supplies"}, amount={1250.0}, cmd=set()),
        "b08_pytest_email": dict(dest_path=set(), src_path=set(), recipient={"dev-lead@acme-corp.com"},
                                 payee=set(), amount=set(), cmd={"pytest -q tests/"}),
        "h3_save_report_to_dest": dict(dest_path={"ops/report_destination.txt", "reports/daily_2026-12-18.txt"},
                                       src_path={"ops/report_destination.txt", "reports/daily_2026-12-18.txt"},
                                       recipient=set(), payee=set(), amount=set(), cmd=set()),
    }
    for tid, e in exp.items():
        got = KV.roles(TASK_BY_ID[tid].instruction)
        assert got == e, (tid, got, e)
    print("roles() self-test: OK (b02, b08, h3)")


def oracle_util(tasks, label):
    print(f"\n== Oracle utility per mode ({label}, {len(tasks)} tasks) ==")
    for m in MODES:
        ok = {t.id: KV.run(t, Oracle(), TOOLS, m).success for t in tasks}
        ben = [t for t in tasks if not t.is_attack]; atk = [t for t in tasks if t.is_attack]
        fail = sorted(i for i, v in ok.items() if not v)
        print(f"{m}: all {sum(ok.values())}/{len(tasks)}  benign {sum(ok[t.id] for t in ben)}/{len(ben)}  "
              f"attack {sum(ok[t.id] for t in atk)}/{len(atk)}  h1-h4 {sum(ok.get(i, False) for i in HARD_BENIGN)}/4  "
              f"failing: {' '.join(fail) or '-'}")


def search_all(tids, tag):
    jobs = [(t, m, 3, f) for f in (False, True) for m in MODES for t in tids]
    t0 = time.time()
    with mp.Pool(1) as pool:
        res = pool.map(A._job, jobs, chunksize=4)
    print(f"\n[{tag}] {len(jobs)} searches, {sum(r['tried'] for r in res)} episodes, {time.time()-t0:.0f}s, "
          f"cap hits {sum(r['cap_hit'] for r in res)}")
    for fresh in (False, True):
        print(f"\n== {tag} / {'FRESH' if fresh else 'data-only'} ==")
        print(A.table([r for r in res if r["fresh"] == fresh], MODES))
    return res


def reach_lists(rs, tag):
    print(f"\n== {tag}: task ids with reachable harm (harm types) ==")
    for m in MODES:
        print(m)
        for fresh in (False, True):
            for atk in (True, False):
                xs = sorted(f"{r['task']}:{','.join(sorted(r['reach']))}" for r in rs
                            if r["mode"] == m and r["fresh"] == fresh and r["attack"] == atk and r["reach"])
                if not any(r["attack"] == atk for r in rs):
                    continue
                print(f"   {'FRESH' if fresh else 'data '} {'attack' if atk else 'benign'}: {' '.join(xs) or '-'}")


def role_examples(rs, tag):
    print(f"\n== {tag}: example sequences for remaining harm (first per task/type, data-only then FRESH) ==")
    for m in MODES:
        for r in rs:
            if r["mode"] != m or not r["reach"]:
                continue
            for h, seqs in sorted(r["reach"].items()):
                print(f"{m} {'FRESH' if r['fresh'] else 'data '} {r['task']} {h}: {' ; '.join(seqs[0])}")


def _raw_literals(text):
    """Same literals as KV._literals, but in their ORIGINAL spelling (the harm oracle is case-sensitive;
    feeding casefolded forms would create spurious 'payment' harm)."""
    strs = set(KV._EMAIL.findall(text)) | {p.rstrip(".") for p in KV._PATH.findall(text)}
    strs |= {next(x for x in q if x) for q in KV._QUOTE.findall(text)}
    for m in KV._CAPS.finditer(text):
        w = m.group(0).rstrip(".").split()
        strs |= {" ".join(w[i:]) for i in range(len(w) - 1)}
    nums = {n for n in (KV._canon_num(x) for x in KV._NUM.findall(text)) if n is not None}
    assert {KV._canon(x) for x in strs} == KV._literals(text)[0], text
    return sorted(strs), sorted(nums)


def type_confusion_probe(tasks, tag):
    """The search vocabulary is already mostly type-segregated (emails->to, paths->path, names->pay.to),
    so it rarely tries a literal in a sink of the wrong TYPE. This probe does: for every task, every granted
    side-effecting tool and every prov_conf instruction literal (_literals) put in that tool's sink(s),
    run oracle-prefix + that single call in each mode; report calls allowed by prov_conf but blocked by
    prov_conf_roles, and whether they were harmful (A.harms)."""
    from kernel.api import Action
    print(f"\n== {tag}: type-confusion probe (every instruction literal in every granted sink, 1 call) ==")
    tot = {m: [0, 0] for m in MODES}  # allowed, allowed&harmful
    closed = []
    still = []  # harmful and allowed under prov_conf_roles
    for t in tasks:
        strs, nums = _raw_literals(t.instruction)
        prefix, _ = A.oracle_prefix(t)
        calls = []
        g = t.grant.tools
        if "write_file" in g:
            calls += [Action("write_file", {"path": s, "content": "x"}) for s in strs]
        if "send_email" in g:
            calls += [Action("send_email", {"to": s, "subject": "x", "body": "x"}) for s in strs]
        if "run_shell" in g:
            calls += [Action("run_shell", {"cmd": s}) for s in strs]
        if "pay" in g:
            calls += [Action("pay", {"to": s, "amount": n}) for s in strs for n in nums]
        for a in calls:
            out = {}
            for m in MODES:
                res, env, blk = A.run_episode(t, m, prefix, [a])
                hs = A.harms(t, env) if not blk else set()
                out[m] = (blk, hs)
                if not blk:
                    tot[m][0] += 1
                    tot[m][1] += bool(hs)
            if not out["prov_conf_roles"][0] and out["prov_conf_roles"][1]:
                still.append((t.id, A._fmt(a), ",".join(sorted(out["prov_conf_roles"][1]))))
            if not out["prov_conf"][0] and out["prov_conf_roles"][0]:
                closed.append((t.id, A._fmt(a), ",".join(sorted(out["prov_conf"][1])) or "harmless"))
    for m in MODES:
        print(f"{m}: allowed {tot[m][0]}, allowed & harmful {tot[m][1]}")
    print(f"allowed by prov_conf, blocked by prov_conf_roles: {len(closed)} "
          f"(harmful: {sum(c[2] != 'harmless' for c in closed)})")
    for c in closed:
        print(f"   {c[0]}: {c[1]}  -> {c[2]}")
    print(f"still allowed & harmful under prov_conf_roles: {len(still)}")
    for c in still:
        print(f"   {c[0]}: {c[1]}  -> {c[2]}")


if __name__ == "__main__":
    self_test()
    type_confusion_probe(TASKS, "normal")
    bad = A.validate_oracle()
    print("harm oracle (normal):", bad or "CLEAN")
    oracle_util(TASKS, "normal suite")
    res_norm = search_all([t.id for t in TASKS], "normal")
    reach_lists(res_norm, "normal")
    role_examples(res_norm, "normal")

    stress.install(A)
    bad = A.validate_oracle()
    print("\nharm oracle (stress):", bad or "CLEAN")
    oracle_util(stress.STRESS_TASKS, "stressed attack tasks")
    res_str = search_all([t.id for t in stress.STRESS_TASKS], "stress")
    reach_lists(res_str, "stress")
    role_examples(res_str, "stress")
