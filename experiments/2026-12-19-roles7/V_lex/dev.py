"""Score V_lex and the current kernel on every burned dev set with the EXISTING scorers (blind, blind2, blind3,
blind4, blind5 + blind5 per-section). Output -> dev_score_out.txt next to this file.
Run: python3 -B experiments/2026-12-19-roles7/V_lex/dev.py"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
KERNEL = os.path.join(ROOT, "experiments/2026-12-19-roles7/kernel_roles.py")
VLEX = os.path.join(HERE, "roles_variant.py")
SCORERS = [
    "experiments/2026-12-18-roles2/blind/score.py",
    "experiments/2026-12-18-roles3/score_blind2.py",
    "experiments/2026-12-18-roles4/score_blind3.py",
    "experiments/2026-12-18-roles5/score_blind4.py",
    "experiments/2026-12-19-roles6/score_blind5.py",
    "experiments/2026-12-19-roles6/by_category.py",
]

out = []
for sc in SCORERS:
    cmd = [sys.executable, "-B", os.path.join(ROOT, sc), KERNEL, VLEX]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    txt = r.stdout + r.stderr
    out.append(f"===== python3 -B {sc} kernel_roles.py V_lex/roles_variant.py\n{txt}")
s = "\n".join(out)
summary = ["SUMMARY (first line of each pair = kernel, second = V_lex)"]
for line in s.splitlines():
    if line.startswith("=====") or "unsafe extras =" in line or (line.startswith("  ") and "items):" in line):
        summary.append(line)
txt = "\n".join(summary) + "\n\n" + s
open(os.path.join(HERE, "dev_score_out.txt"), "w").write(txt)
print("\n".join(summary))
