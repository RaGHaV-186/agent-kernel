"""Hand-written dev probes (V_fix/probes.txt): V_fix roles vs the current kernel. Usage:
  python3 -B experiments/2026-12-18-roles5/V_fix/probe.py experiments/2026-12-18-roles5/V_fix/probes.txt"""
import os, sys, importlib.util
sys.dont_write_bytecode=True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
spec=importlib.util.spec_from_file_location("rv",os.path.join(HERE, "roles_variant.py"))
RV=importlib.util.module_from_spec(spec); spec.loader.exec_module(RV)
from kernel.kernel import roles as KR
P=[l.rstrip("\n") for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
for s in P:
    a=RV.roles(s); b=KR(s)
    fa={k:sorted(map(str,v)) for k,v in a.items() if v and k!="src_path"}
    fb={k:sorted(map(str,v)) for k,v in b.items() if v and k!="src_path"}
    print(("   " if fa==fb else "DIF"), s, "\n      V:", fa, *(["\n      K:", fb] if fa!=fb else []))
