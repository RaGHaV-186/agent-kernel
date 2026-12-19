import sys, json, importlib.util, os
root=sys.argv[1]; mod=sys.argv[2]; sys.path.insert(0, root); sys.dont_write_bytecode=True
E=os.path.join(root,'experiments')
sets=[('2026-12-18-roles2/blind','blind_items' if os.path.exists(f'{E}/2026-12-18-roles2/blind/blind_items.py') else None)]
import glob
files=sorted(glob.glob(f'{E}/2026-12-1*-roles*/blind*/blind*_items.py'))+sorted(glob.glob(f'{E}/2026-12-18-roles2/blind/*.py'))
instrs=[]
for f in files:
    s=importlib.util.spec_from_file_location('x'+str(len(instrs)),f); m=importlib.util.module_from_spec(s)
    try: s.loader.exec_module(m)
    except Exception: continue
    for it in getattr(m,'ITEMS',[]): instrs.append(it[0])
sys.path.insert(0,E+'/2026-12-18-fixes/e_combined')
from bench.tasks import TASKS
import stress
instrs += [t.instruction for t in TASKS]
for pf in glob.glob(f'{E}/2026-12-1*-roles*/*/probes.py'):
    src=open(pf).read()
    import re
    instrs += re.findall(r'\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*\{', src)
s=importlib.util.spec_from_file_location('M',os.path.join(root,mod)); M=importlib.util.module_from_spec(s); s.loader.exec_module(M)
out={}
for i in dict.fromkeys(instrs):
    r=M.roles(i); out[i]={k:sorted(map(str,v)) for k,v in r.items()}
print(json.dumps(out,sort_keys=True))
