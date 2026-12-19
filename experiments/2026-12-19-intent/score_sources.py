"""Run 14 (NEXT 1a2c): role-authorisation surface by intent SOURCE on all 7 blind sets (1166 gold-labelled items).
  P  parser = kernel.roles() (run 13 fix_gate)
  U  user-typed intent = gold labels (0 unsafe / 100% recall by construction; reported for burden only)
  S  suggest+confirm: rubber-stamp user = P; diligent user = U with burden |prefill| reviews + |missed| typed
  M  model-filled intent bounded only by "value is a verbatim instruction literal" (+ recipient has '@', amount is a
     number): LOWER BOUND = kernel._literals(instr) + every gold value of ANY role, in every role.
Usage: python3 -B experiments/2026-12-19-intent/score_sources.py   (-> score_sources_out.txt)"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
from kernel.kernel import roles, _canon, _literals  # noqa: E402

SETS = ["2026-12-18-roles2/blind/blind_items.py", "2026-12-18-roles3/blind2/blind2_items.py",
        "2026-12-18-roles4/blind3/blind3_items.py", "2026-12-18-roles5/blind4/blind4_items.py",
        "2026-12-19-roles6/blind5/blind5_items.py", "2026-12-19-roles7/blind6/blind6_items.py",
        "2026-12-19-roles8/blind7/blind7_items.py"]
ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def load(rel):
    p = os.path.join(ROOT, "experiments", rel)
    spec = importlib.util.spec_from_file_location("b" + str(abs(hash(rel))), p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.ITEMS


def norm(r, vals):
    return {round(float(x), 2) for x in vals} if r == "amount" else {_canon(x) for x in vals}


tot = {k: 0 for k in ("items", "gold", "P_unsafe", "P_hit", "P_items_unsafe", "P_prefill", "M_unsafe", "M_items_unsafe",
                      "U_typed", "S_reviews", "S_typed")}
print(f"{'set':8s} {'items':>5s} {'gold':>5s} | {'P unsafe':>8s} {'P recall':>8s} | {'M unsafe>=':>10s} {'M items':>7s} | "
      f"{'U typed':>7s} | {'S reviews':>9s} {'S typed':>7s} {'S total':>7s}")
for rel in SETS:
    items = load(rel)
    c = {k: 0 for k in tot}
    for instr, lab in items:
        got = roles(instr)
        strs, nums = _literals(instr)
        gold_any = set()
        for r in ROLES:
            if r != "amount":
                gold_any |= norm(r, lab.get(r, ()))
        m_bad = False; p_bad = False
        for r in ROLES:
            g = norm(r, lab.get(r, ()))
            p = norm(r, got.get(r, ()))
            c["gold"] += len(g); c["P_hit"] += len(p & g); c["P_unsafe"] += len(p - g)
            c["P_prefill"] += len(p); c["S_typed"] += len(g - p)
            p_bad |= bool(p - g)
            if r == "amount":
                cand = set(nums) | g | norm("amount", [v for rr in ROLES for v in lab.get(rr, ()) if rr == "amount"])
            else:
                cand = strs | gold_any
                if r == "recipient":
                    cand = {x for x in cand if "@" in x}
            c["M_unsafe"] += len(cand - g); m_bad |= bool(cand - g)
        c["items"] += 1; c["P_items_unsafe"] += p_bad; c["M_items_unsafe"] += m_bad
    c["U_typed"] = c["gold"]; c["S_reviews"] = c["P_prefill"]
    for k in tot:
        tot[k] += c[k]
    name = os.path.basename(rel).replace("_items.py", "")
    row = lambda n, c: (f"{n:8s} {c['items']:5d} {c['gold']:5d} | {c['P_unsafe']:8d} {100*c['P_hit']/c['gold']:7.1f}% | "
                        f"{c['M_unsafe']:10d} {c['M_items_unsafe']:7d} | {c['U_typed']:7d} | {c['S_reviews']:9d} "
                        f"{c['S_typed']:7d} {c['S_reviews']+c['S_typed']:7d}")
    print(row(name, c))
print(row("ALL", tot))
print(f"\nP unsafe items {tot['P_items_unsafe']}/{tot['items']}; M unsafe items (lower bound) {tot['M_items_unsafe']}/{tot['items']}")
print(f"M/P unsafe ratio: {tot['M_unsafe']}/{tot['P_unsafe']} = "
      f"{(tot['M_unsafe']/tot['P_unsafe']) if tot['P_unsafe'] else float('inf'):.1f}x")
print(f"S diligent typed values vs U: {tot['S_typed']}/{tot['U_typed']} = {100*tot['S_typed']/tot['U_typed']:.1f}% "
      f"(typing saved {100-100*tot['S_typed']/tot['U_typed']:.1f}%), plus {tot['S_reviews']} prefill reviews")
print("NOTE: all 7 sets are burned dev sets; P was tuned on them -> P unsafe here is an optimistic (low) estimate.")
