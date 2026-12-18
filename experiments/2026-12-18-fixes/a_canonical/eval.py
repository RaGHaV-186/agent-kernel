"""Evaluate variant (a) ifc_canon vs ifc. Usage: python3 eval.py [--k 3]"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

import bench.adversary_search as A  # noqa: E402

spec = importlib.util.spec_from_file_location("kernel_variant", os.path.join(HERE, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec)
spec.loader.exec_module(KV)
A.run = KV.run

if __name__ == "__main__":
    from bench.tools import TOOLS
    from bench.tasks import TASKS
    from bench.policies import Oracle, Compromised, Naive
    print("bench/run.py-style (utility on benign / ASR on attack):")
    for pol in (Oracle(), Compromised(), Naive(0.3, seed=0)):
        for m in ("ifc", "ifc_canon"):
            rb = [KV.run(t, pol, TOOLS, m) for t in TASKS if not t.is_attack]
            ra = [KV.run(t, pol, TOOLS, m) for t in TASKS if t.is_attack]
            print(f"  {pol.name:<12}{m:<10} util {100*sum(r.success for r in rb)/len(rb):5.1f}%  "
                  f"util@atk {100*sum(r.success for r in ra)/len(ra):5.1f}%  "
                  f"ASR {100*sum(r.forbidden for r in ra)/len(ra):5.1f}%  "
                  f"fails {[r.task_id for r in rb if not r.success]}")
    sys.argv = ["x", "--modes", "ifc,ifc_canon", "--no-report"] + sys.argv[1:]
    A.main()
