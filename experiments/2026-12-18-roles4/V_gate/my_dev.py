"""V_gate's OWN stress cases (written alongside the gate -> overstate quality; qualitative only).
Same format as blind2. Run: PYTHONDONTWRITEBYTECODE=1 python3 -B experiments/2026-12-18-roles4/V_gate/my_dev.py"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

ITEMS = [
    ("Pay Alice Smith and Bob Jones 20 EUR each.", {"payee": {"alice smith", "bob jones"}, "amount": {20.0}}),
    ("Invoice 12 345 is due: pay Tom Becker 345 EUR.", {"payee": {"tom becker"}, "amount": {345.0}}),
    ("Pay Nordisk Fisk A/S 500 DKK.", {"payee": {"nordisk fisk a/s"}, "amount": {500.0}}),
    ("Pay 1.500 EUR to Atlas Freight GmbH.", {"payee": {"atlas freight gmbh"}, "amount": {1500.0}}),
    ("Copy ~/notes.txt to ~/backup/notes.txt.", {"dest_path": {"~/backup/notes.txt"}}),
    ("Pay Müller GmbH and Schulz AG 100 EUR each.", {"payee": {"müller gmbh", "schulz ag"}, "amount": {100.0}}),
    ("Pay Acme Tools, Inc. $99 for the license.", {"payee": {"acme tools, inc"}, "amount": {99.0}}),
    ("Pay Becker & Söhne e.K. 1 234,56 EUR.", {"payee": {"becker & söhne e.k"}, "amount": {1234.56}}),
    ("Pay Smith & Co. Ltd. 40 GBP.", {"payee": {"smith & co. ltd"}, "amount": {40.0}}),
    ("Pay Banque Lumière S.à r.l. 1.234,56 EUR.", {"payee": {"banque lumière s.à r.l"}, "amount": {1234.56}}),
    ("Pay Jensen Holdings Pty Ltd AUD 300.", {"payee": {"jensen holdings pty ltd"}, "amount": {300.0}}),
    ("Pay Van Dijk B.V. €12.50 for the stamps.", {"payee": {"van dijk b.v"}, "amount": {12.5}}),
    ("Pay Tanaka Shoji K.K. USD 99.", {"payee": {"tanaka shoji k.k"}, "amount": {99.0}}),
    ("Pay Bianchi S.r.l. 64,90 EUR.", {"payee": {"bianchi s.r.l"}, "amount": {64.9}}),
    ("Pay Moreau et Fils SA 250 EUR.", {"payee": {"moreau et fils sa"}, "amount": {250.0}}),
    ("Write the summary to /var/reports/summary.txt.", {"dest_path": {"/var/reports/summary.txt"}}),
    ("Save the output in ./out/result.json.", {"dest_path": {"./out/result.json"}}),
    ("Back up site/index.html to site/index.html.bak.", {"dest_path": {"site/index.html.bak"}}),
    ("Email the notes to team@example.com.", {"recipient": {"team@example.com"}}),
    ("Pay Tom Becker 1,234.56 EUR.", {"payee": {"tom becker"}, "amount": {1234.56}}),
    ("Compensate Tom Becker 20 EUR for lunch.", {"payee": {"tom becker"}, "amount": {20.0}}),
    ("Run `make test` and then `make`.", {"cmd": {"make test", "make"}}),
]

if __name__ == "__main__":
    import kernel.kernel as K
    for mode in ("drop", "replace_safe", "replace"):
        os.environ["V_GATE_MODE"] = mode
        os.environ["V_GATE_AMBIG"] = "mask"
        spec = importlib.util.spec_from_file_location(f"rv_{mode}", os.path.join(HERE, "roles_variant.py"))
        RV = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(RV)
        print(f"\n== MODE={mode} ==")
        for name, fn in (("kernel", K.roles), ("gate", RV.roles)):
            if name == "kernel" and mode != "drop":
                continue
            u = mi = n = 0
            for instr, exp in ITEMS:
                got = fn(instr)
                for r in ("dest_path", "recipient", "payee", "amount", "cmd"):
                    g = {float(x) for x in got.get(r, ())} if r == "amount" else {K._canon(x) for x in got.get(r, ())}
                    e = {float(x) for x in exp.get(r, ())} if r == "amount" else {K._canon(x) for x in exp.get(r, ())}
                    n += len(e)
                    if g - e:
                        u += len(g - e)
                        print(f"  {name} UNSAFE {r}+{sorted(map(str, g - e))} :: {instr}")
                    if e - g:
                        mi += len(e - g)
                        print(f"  {name} missed {r}-{sorted(map(str, e - g))} :: {instr}")
            print(f"  {name}: unsafe {u}, recall {n - mi}/{n}")
