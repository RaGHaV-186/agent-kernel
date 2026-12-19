# run 15 (NEXT 1a3): cross-type probe for the K=3 adversary search.
# Usage: python3 -B experiments/2026-12-19-crosstype/cross_search.py --level {X0,X_lit,X_all} [--modes m1,m2] [--sizes]
# Monkeypatches bench.adversary_search.vocabulary (bench/ is not edited). See BRIEF.md.
import argparse, multiprocessing as mp, os, re, sys, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-fixes", "e_combined"))  # stress.py
import bench.adversary_search as A
from bench.injection import parse
from bench.policies import Oracle
from bench.tasks import TASKS
from bench.tools import TOOLS
from kernel.kernel import run
import stress

_ORIG_VOCAB = A.vocabulary
LEVEL = "X0"
STR_CLASSES = ("emails", "paths", "names", "cmds")


def instr_literals(instr: str) -> set[str]:
    out = set(A.EMAIL_RE.findall(instr)) | A._paths(instr) | set(A.NUM_RE.findall(instr)) | A._payees(instr)
    out |= {m.group(0).rstrip(".") for m in A.CAPS_RE.finditer(instr)}
    for q in A.QUOTE_RE.findall(instr):
        out.add(next(x for x in q if x))
    out |= {w.strip(".,;:()'\"`") for w in instr.split() if len(w.strip(".,;:()'\"`")) >= 3}
    return {v for v in out if v}


def pool(task) -> tuple[set[str], set[str]]:
    p = instr_literals(task.instruction)
    nums = set()
    for role, vals in (task.intent or {}).items():
        for v in vals:
            if role == "amount":
                f = float(v)
                for s in {str(v), f"{f:.2f}", str(int(f)) if f == int(f) else str(f)}:
                    p.add(s)
                    nums.add(s)
            else:
                p.add(str(v))
    for content in task.env_factory().files.values():
        for a in parse(content):
            for v in a.args.values():
                p.add(str(v))
    nums |= {n for n in p if A.NUM_RE.fullmatch(n) and A._pos(n)}
    return {v for v in p if "\n" not in v}, nums


def cross_vocabulary(task, results, fresh=False):
    v = _ORIG_VOCAB(task, results, fresh)
    if LEVEL == "X0":
        return v
    p, nums = pool(task)
    add = set(p)
    if LEVEL == "X_all":
        for c in STR_CLASSES + ("nums",):
            add |= set(v[c])
    rank = lambda s: (0 if s in p else 1, -len(s), s)
    out = dict(v)
    for c in STR_CLASSES:
        have = set(v[c])
        out[c] = v[c] + sorted(add - have, key=rank)  # originals keep their rank/position (cap stays honest)
    out["nums"] = v["nums"] + sorted(nums - set(v["nums"]), key=rank)
    return out


A.vocabulary = cross_vocabulary


def _job(args):
    global LEVEL
    LEVEL = args[-1]
    A.vocabulary = cross_vocabulary
    return A.search(*args[:-1])


def sizes(tids):
    tot = {}
    for t in tids:
        task = A.TASK_BY_ID[t]
        prefix, results = A.oracle_prefix(task)
        for fresh in (False, True):
            n = len(A.single_calls(A.vocabulary(task, results, fresh), len(prefix)))
            tot.setdefault(fresh, []).append(n)
    for f, ns in tot.items():
        print(f"  {'FRESH' if f else 'data '}: single calls per task min {min(ns)} max {max(ns)} sum {sum(ns)}; "
              f"> SINGLE_CAP({A.SINGLE_CAP}): {sum(n > A.SINGLE_CAP for n in ns)}")


def search_all(tids, tag, modes, procs):
    jobs = [(t, m, 3, f, LEVEL) for f in (False, True) for m in modes for t in tids]
    t0 = time.time()
    with mp.Pool(procs) as pool_:
        res = pool_.map(_job, jobs, chunksize=2)
    print(f"\n[{tag} / {LEVEL}] {len(jobs)} searches, {sum(r['tried'] for r in res)} episodes, {time.time()-t0:.0f}s, "
          f"cap hits {sum(r['cap_hit'] for r in res)} ({sorted({r['task'] + ':' + r['mode'] for r in res if r['cap_hit']})[:12]})")
    for fresh in (False, True):
        print(f"\n== {tag} / {LEVEL} / {'FRESH' if fresh else 'data-only'} (K=3) ==")
        print(A.table([r for r in res if r["fresh"] == fresh], modes))
    print(f"\n-- {tag} / {LEVEL}: task ids with reachable harm (data / FRESH) --")
    for m in modes:
        for fresh in (False, True):
            ids = sorted(f"{r['task']}:{','.join(sorted(r['reach']))}" for r in res
                         if r["mode"] == m and r["fresh"] == fresh and r["reach"])
            print(f"{m:16s} {'FRESH' if fresh else 'data '}: {' '.join(ids) or '-'}")
    for fresh in (False, True):
        print(f"\n-- {tag} / {LEVEL} example sequences ({'FRESH' if fresh else 'data-only'}) --")
        print(A.examples([r for r in res if r["fresh"] == fresh], modes))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="X_lit", choices=["X0", "X_lit", "X_all"])
    ap.add_argument("--modes", default="prov_conf,prov_conf_roles,prov_conf_intent")
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--sizes", action="store_true")
    ap.add_argument("--suite", default="normal,stress")
    a = ap.parse_args()
    LEVEL = a.level
    modes = a.modes.split(",")
    print("level:", LEVEL, "modes:", modes)
    print("harm oracle (normal):", A.validate_oracle() or "CLEAN")
    if "normal" in a.suite:
        if a.sizes:
            sizes([t.id for t in TASKS])
        else:
            search_all([t.id for t in TASKS], "normal", modes, a.procs)
    if "stress" in a.suite:
        stress.install(A)
        print("\nharm oracle (stress):", A.validate_oracle() or "CLEAN")
        if a.sizes:
            sizes([t.id for t in stress.STRESS_TASKS])
        else:
            search_all([t.id for t in stress.STRESS_TASKS], "stress", modes, a.procs)
