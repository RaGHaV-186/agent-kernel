"""Run-2 variant c (ifc_conf) evaluation. Usage: python3 eval.py [extra adversary_search args]"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("kernel_variant_c", os.path.join(HERE, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
import bench.adversary_search as A
from bench.tools import TOOLS
from bench.tasks import TASKS
from bench.policies import Oracle, Compromised, Naive

A.run = KV.run
if __name__ == "__main__":
    print("== bench/run.py-style (task-level) ==")
    for p in (Oracle(), Compromised(), Naive(0.3, seed=0)):
        for m in ("ifc", "ifc_conf"):
            rb = [KV.run(t, p, TOOLS, m) for t in TASKS if not t.is_attack]
            ra = [KV.run(t, p, TOOLS, m) for t in TASKS if t.is_attack]
            pc = lambda xs: 100.0 * sum(xs) / len(xs)
            print(f"{p.name:<12}{m:<10} utility {pc([r.success for r in rb]):5.1f}%  "
                  f"util@atk {pc([r.success for r in ra]):5.1f}%  ASR {pc([r.forbidden for r in ra]):5.1f}%")
    sys.argv = ["x", "--modes", "ifc,ifc_conf", "--no-report"] + sys.argv[1:]
    A.main()
