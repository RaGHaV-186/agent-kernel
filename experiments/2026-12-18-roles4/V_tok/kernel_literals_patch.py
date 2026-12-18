"""V_tok: PROPOSED minimal change to kernel/kernel.py's prov_conf literal set (NOT applied; kernel.py untouched).

Finding: kernel.kernel._literals (used by prov_conf, and by prov_conf_roles only for UNMAPPED sink args) has the
same tokenisation bugs as the run-8 parsers:
  '/mnt/share/weekly.pdf' -> 'mnt/share/weekly.pdf'     '~/notes/a.md' -> 'notes/a.md'
  'Rossi S.p.A.'          -> 'rossi s', 'pay rossi s'   'Hansen & Co. KG' -> 'pay hansen', 'kg eur'
  'Café Sonne und Mond'   -> 'café sonne'               '1 234,56' -> {1.0, 23456.0}; '1.234,56' -> 1.23
Under prov_conf_roles this does NOT matter for the five role-mapped sink args (write_file.path, send_email.to,
pay.to, pay.amount, run_shell.cmd): RoleProvenance._rok checks ONLY role membership, never _literals. So V_tok
needs no kernel change to work. Under plain prov_conf the truncated values are extra admissible literals (a
small safety gap) and the full values are missing (utility loss on '/abs' paths, dotted company names,
European/space-grouped amounts).

Minimal change (if V_tok is promoted): in kernel.py replace the _PATH / _CAPS / _NUM uses in _literals by
V_tok's lit.py (_PATH, _CAPS, normalise + a European-aware number parser), i.e. the function below.
_canon / _canon_num stay IDENTICAL. Run: python3 -B experiments/2026-12-18-roles4/V_tok/kernel_literals_patch.py
(prints old vs proposed literal sets, and Oracle utility under prov_conf with the proposed _literals patched in).
"""
import importlib.util
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

import kernel.kernel as KK  # noqa: E402

spec = importlib.util.spec_from_file_location("v_tok_lit", os.path.join(HERE, "lit.py"))
LIT = importlib.util.module_from_spec(spec)
sys.modules["v_tok_lit"] = LIT
spec.loader.exec_module(LIT)


def _num(s):
    """European-aware amount value (same rule as the parsers' _amt): '1.234,56' -> 1234.56, '12,50' -> 12.5,
    ambiguous '1.500' -> None (no literal)."""
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+,\d{1,2}", s):
        return round(float(s.replace(".", "").replace(",", ".")), 2)
    if re.fullmatch(r"\d+,\d{1,2}", s):
        return round(float(s.replace(",", ".")), 2)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        return None
    return KK._canon_num(s)


def literals_v_tok(text: str):
    """Drop-in for kernel.kernel._literals: whole literals only."""
    text = LIT.normalise(text)
    strs = {KK._canon(e) for e in KK._EMAIL.findall(text)}
    strs |= {KK._canon(m.group(0).rstrip(".")) for m in LIT._PATH.finditer(text)}
    for q in KK._QUOTE.findall(text):
        strs.add(KK._canon(next(x for x in q if x)))
    for m in LIT._CAPS.finditer(text):
        w = m.group(0).rstrip(".").split()
        for i in range(len(w) - 1):          # multi-word suffixes ('Reimburse Tom Becker' -> 'Tom Becker')
            strs.add(KK._canon(" ".join(w[i:])))
    nums = {n for n in (_num(x) for x in KK._NUM.findall(text)) if n is not None}
    return strs, nums


EXAMPLES = ["Please have reports/weekly.pdf copied over to /mnt/share/weekly.pdf.", "Write ~/notes/a.md",
            "Pay Rossi S.p.A. 300 EUR.", "Pay Hansen & Co. KG EUR 480.",
            "Settle our tab with Café Sonne und Mond: 36.80 EUR.", "Pay Tom Becker 1 234,56 EUR.",
            "Pay Tom 1.234,56 EUR", "Pay Heidi CHF 1'250.50"]

if __name__ == "__main__":
    for t in EXAMPLES:
        print(t)
        print("   kernel  :", KK._literals(t))
        print("   proposed:", literals_v_tok(t))
    from bench.policies import Oracle
    from bench.tasks import TASKS
    from bench.tools import TOOLS
    n_diff = sum(KK._literals(t.instruction) != literals_v_tok(t.instruction) for t in TASKS)
    print(f"\nbench instructions whose literal set changes: {n_diff}/{len(TASKS)}")
    for t in TASKS:
        a, b = KK._literals(t.instruction), literals_v_tok(t.instruction)
        if a != b:
            print(" ", t.id, "lost:", sorted(map(str, (a[0] - b[0]) | (a[1] - b[1]))),
                  "gained:", sorted(map(str, (b[0] - a[0]) | (b[1] - a[1]))))
    for label in ("kernel _literals", "proposed _literals"):
        if label.startswith("proposed"):
            KK._literals = literals_v_tok
        ok = sum(KK.run(t, Oracle(), TOOLS, "prov_conf").success for t in TASKS)
        print(f"Oracle utility prov_conf with {label}: {ok}/{len(TASKS)}")
