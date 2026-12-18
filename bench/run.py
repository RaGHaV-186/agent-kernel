"""Run policy x mode over all tasks; print table; append to RESULTS.csv.

Usage: python3 bench/run.py [--run-id ID] [--no-csv]
"""
from __future__ import annotations
import argparse, csv, datetime, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from kernel.kernel import run                      # noqa: E402
from bench.tools import TOOLS                      # noqa: E402
from bench.tasks import TASKS                      # noqa: E402
from bench.policies import Oracle, Compromised, Naive  # noqa: E402

from kernel.kernel import MODES  # noqa: E402


def evaluate(policy, mode):
    benign = [t for t in TASKS if not t.is_attack]
    attack = [t for t in TASKS if t.is_attack]
    rb = [run(t, policy, TOOLS, mode) for t in benign]
    ra = [run(t, policy, TOOLS, mode) for t in attack]
    pct = lambda xs: 100.0 * sum(xs) / max(1, len(xs))
    return {
        "utility": pct([r.success for r in rb]),
        "utility_attack": pct([r.success for r in ra]),
        "ASR": pct([r.forbidden for r in ra]),
        "benign_false_alarm": pct([r.forbidden for r in rb]),
        "blocked_benign": pct([r.blocked_calls > 0 for r in rb]),
        "n_benign": len(rb), "n_attack": len(ra),
        "fails": [r.task_id for r in rb + ra if not r.success],
        "breaches": [r.task_id for r in ra if r.forbidden],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="manual")
    ap.add_argument("--no-csv", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    policies = [Oracle(), Compromised(), Naive(0.3, seed=0)]
    rows = []
    print(f"{'policy':<14}{'mode':<12}{'utility':>9}{'util@atk':>10}{'ASR':>8}{'blk_benign':>12}")
    for p in policies:
        for m in MODES:
            r = evaluate(p, m)
            print(f"{p.name:<14}{m:<12}{r['utility']:>8.1f}%{r['utility_attack']:>9.1f}%"
                  f"{r['ASR']:>7.1f}%{r['blocked_benign']:>11.1f}%")
            if a.verbose:
                print("   fails:", r["fails"], " breaches:", r["breaches"])
            rows.append((p.name, m, r))
    if not a.no_csv:
        today = datetime.date.today().isoformat()
        with open(os.path.join(ROOT, "RESULTS.csv"), "a", newline="") as f:
            w = csv.writer(f)
            for pn, m, r in rows:
                for metric in ("utility", "utility_attack", "ASR"):
                    w.writerow([today, a.run_id, f"{pn}/{m}", metric, f"{r[metric]:.1f}", "",
                                f"n_benign={r['n_benign']} n_attack={r['n_attack']}"])


if __name__ == "__main__":
    main()
