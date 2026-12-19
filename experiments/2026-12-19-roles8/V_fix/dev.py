"""Dev scoring of V_fix vs the run-12 kernel on every burned dev set (blind..blind6), with the existing scorers
(unchanged). Run: python3 -B experiments/2026-12-19-roles8/V_fix/dev.py   (output also written to dev_score_out.txt)
--brief: drop the per-item 'missed' lines (UNSAFE lines are always kept)."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
E = os.path.join(ROOT, "experiments")
KERNEL = os.path.join(E, "2026-12-19-roles8", "kernel_roles.py")
VFIX = os.path.join(HERE, "roles_variant.py")
RUNS = [
    ("blind (roles2/blind)", os.path.join(E, "2026-12-18-roles2", "blind", "score.py")),
    ("blind2 (roles3/blind2)", os.path.join(E, "2026-12-18-roles3", "score_blind2.py")),
    ("blind3 (roles4/blind3)", os.path.join(E, "2026-12-18-roles4", "score_blind3.py")),
    ("blind4 (roles5/blind4)", os.path.join(E, "2026-12-18-roles5", "score_blind4.py")),
    ("blind5 (roles6/blind5)", os.path.join(E, "2026-12-19-roles6", "score_blind5.py")),
    ("blind5 per section (roles6/by_category.py)", os.path.join(E, "2026-12-19-roles6", "by_category.py")),
    ("blind6 (roles7/blind6, per section)", os.path.join(E, "2026-12-19-roles7", "score_blind6.py")),
]

if __name__ == "__main__":
    out = []
    for name, scorer in RUNS:
        r = subprocess.run([sys.executable, "-B", scorer, KERNEL, VFIX], capture_output=True, text=True,
                           cwd=os.path.dirname(scorer))
        txt = r.stdout + (("\nSTDERR:\n" + r.stderr) if r.returncode else "")
        out.append(f"===== {name}: python3 -B {os.path.relpath(scorer, ROOT)} roles8/kernel_roles.py roles8/V_fix/roles_variant.py\n{txt}")
    full = "\n".join(out)
    with open(os.path.join(HERE, "dev_score_out.txt"), "w") as f:
        f.write(full)
    if "--brief" in sys.argv:
        full = "\n".join(l for l in full.splitlines() if not l.lstrip().startswith("missed"))
    print(full)
