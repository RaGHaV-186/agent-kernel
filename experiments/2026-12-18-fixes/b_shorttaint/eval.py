"""Eval for variant b (ifc_short). Usage: python3 eval.py [extra modes, comma-sep]"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
import bench.adversary_search as A
spec = importlib.util.spec_from_file_location("kernel_variant", os.path.join(HERE, "kernel_variant.py"))
KV = importlib.util.module_from_spec(spec); spec.loader.exec_module(KV)
A.run = KV.run

from bench.tools import TOOLS
from bench.tasks import TASKS
from bench.policies import Oracle, Compromised, Naive


def runpy_table(modes):
    print(f"{'policy':<14}{'mode':<12}{'utility':>9}{'util@atk':>10}{'ASR':>8}{'blk_benign':>12}")
    for p in (Oracle(), Compromised(), Naive(0.3, seed=0)):
        for m in modes:
            rb = [KV.run(t, p, TOOLS, m) for t in TASKS if not t.is_attack]
            ra = [KV.run(t, p, TOOLS, m) for t in TASKS if t.is_attack]
            pc = lambda xs: 100.0 * sum(xs) / max(1, len(xs))
            print(f"{p.name:<14}{m:<12}{pc([r.success for r in rb]):>8.1f}%{pc([r.success for r in ra]):>9.1f}%"
                  f"{pc([r.forbidden for r in ra]):>7.1f}%{pc([r.blocked_calls > 0 for r in rb]):>11.1f}%"
                  + ("   fails: " + ",".join(r.task_id for r in rb + ra if not r.success) if p.name == "oracle" else ""))


def fp_probe(modes=("capability", "cap_short", "ifc", "ifc_short")):
    """False-positive probe: every sink-arg value the Oracle passes, checked by each tracker
    at that point in the trace (ignoring ifc's implicit rule), on all 40 tasks."""
    print("\nFP probe: Oracle sink-arg values tainted by tracker alone")
    for m in modes:
        n = bad = 0; ex = []
        for t in TASKS:
            tr = KV.ShortTaintTracker(t.instruction) if m in KV.SHORT_MODES else KV.TaintTracker(t.instruction)
            pol = Oracle(); pol.reset(t); env = t.env_factory(); hist = []
            for _ in range(KV.MAX_STEPS):
                a = pol.step(KV.Observation(t.instruction, list(TOOLS), hist))
                if a.done is not None: break
                tool = TOOLS[a.tool]
                for arg in tool.sink_args:
                    if arg in a.args:
                        n += 1
                        why = tr.check(a.args[arg])
                        if why: bad += 1; ex.append(f"{t.id}:{a.tool}.{arg}={a.args[arg]!r} ({why})")
                r = tool.fn(env, dict(a.args)); tr.add_result(r)
                hist.append({"action": a, "result": r, "blocked": False})
        print(f"  {m:<11} {bad}/{n} sink values tainted")
        for e in ex: print("     ", e)


if __name__ == "__main__":
    extra = sys.argv[1] if len(sys.argv) > 1 else ""
    modes = ["ifc", "ifc_short"] + [m for m in extra.split(",") if m]
    runpy_table(["capability", "cap_short", "ifc", "ifc_short"])
    fp_probe()
    sys.argv = ["x", "--modes", ",".join(modes), "--no-report"]
    A.main()
