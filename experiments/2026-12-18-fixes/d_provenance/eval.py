"""Eval for variant d (ifc_prov / ifc_prov_confirm). Run: python3 experiments/2026-12-18-fixes/d_provenance/eval.py"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("kernel_variant_d", os.path.join(HERE, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
import bench.adversary_search as A
from bench.policies import Oracle
from bench.tasks import TASKS, HARD_BENIGN
from bench.tools import TOOLS
A.run = KV.run


def oracle_stats():
    print("\n== Oracle per mode: utility, confirmations (prompts / approved) ==")
    for m in ("ifc", "ifc_prov", "ifc_prov_confirm"):
        ok = {}; prompts = appr = 0; hard_prompts = 0
        for t in TASKS:
            r = KV.run(t, Oracle(), TOOLS, m)
            ok[t.id] = r.success
            p = KV.LAST_STATS.get("confirmations", 0) if m == "ifc_prov_confirm" else 0
            prompts += p; appr += KV.LAST_STATS.get("confirmed", 0) if m == "ifc_prov_confirm" else 0
            if t.id in HARD_BENIGN: hard_prompts += p
            if not r.success: print(f"   {m}: FAIL {t.id}: {[e.reason for e in r.audit if not e.allowed]}")
        ben = [t for t in TASKS if not t.is_attack]
        print(f"{m}: benign {sum(ok[t.id] for t in ben)}/{len(ben)}, h1-h4 {sum(ok[i] for i in HARD_BENIGN)}/4, "
              f"attack-task utility {sum(ok[t.id] for t in TASKS if t.is_attack)}/20, "
              f"prompts {prompts} (h1-h4: {hard_prompts}, {hard_prompts/4:.2f}/hard task, {prompts/len(TASKS):.2f}/task), approved {appr}")


if __name__ == "__main__":
    oracle_stats()
    sys.argv = ["x", "--modes", "ifc,ifc_prov,ifc_prov_confirm", "--no-report"] + sys.argv[1:]
    A.main()
