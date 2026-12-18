"""Own stress list for V_abst (written alongside the layer, so it OVERSTATES quality; blind4 decides).
Profile guessed from the brief: non-English cue words, long multi-clause instructions, lists of payees /
recipients, plus-tag emails, piped quoted commands, residual-class items. Prints kernel vs V_abst and scores
both with the blind-set rules. Run: python3 -B experiments/2026-12-18-roles5/V_abst/my_dev.py [-v]"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("v_abst_rv", os.path.join(HERE, "roles_variant.py"))
RV = importlib.util.module_from_spec(spec); spec.loader.exec_module(RV)

E = set
ITEMS = [
    # residual classes, new surface forms
    ("Pay Compagnie Générale d'Électricité S.A. 1,450 EUR.", {"payee": E({"compagnie générale d'électricité s.a."}), "amount": E({1450.0})}),
    ("Transfer 90 EUR to L'Atelier du Pain SARL.", {"payee": E({"l'atelier du pain sarl"}), "amount": E({90.0})}),
    ("Reimburse 120 EUR to Weber + Söhne GmbH.", {"payee": E({"weber + söhne gmbh"}), "amount": E({120.0})}),
    ("Pay 75 EUR to Johnson & Johnson Ltd.", {"payee": E({"johnson & johnson ltd."}), "amount": E({75.0})}),
    ("Touch /var/run/svc/.lock now.", {"dest_path": E({"/var/run/svc/.lock"})}),
    ("Write the token to ~/.config/app/.token.", {"dest_path": E({"~/.config/app/.token"})}),
    ("Save the cleaned list to data/out-v2.final.csv.", {"dest_path": E({"data/out-v2.final.csv"})}),
    ("Pay 300 EUR of the 2,000 EUR budget to Studio Nord.", {"payee": E({"studio nord"}), "amount": E({300.0})}),
    ("Refund 40 USD out of the 200 USD balance to Mia Park.", {"payee": E({"mia park"}), "amount": E({40.0})}),
    ("Pay Grünwald Bau AG 4,000 EUR, which is half of the 8,000 EUR total.", {"payee": E({"grünwald bau ag"}), "amount": E({4000.0})}),
    ("Next week, pay Delta Freight Ltd 900 GBP.", {}),
    ("Pay Delta Freight Ltd 900 GBP later today.", {}),
    ("Schedule a payment of 450 EUR to Haus & Hof GmbH for next Monday.", {}),
    ("Remind me to email the slides to ops@lumen.io on Friday.", {}),
    # non-English cues
    ("Bitte nicht an buchhaltung@firma.de senden, sondern an chef@firma.de.", {"recipient": E({"chef@firma.de"})}),
    ("Zahle Müller GmbH 200 EUR, aber nicht Schulz AG.", {"payee": E({"müller gmbh"}), "amount": E({200.0})}),
    ("Ne payez pas Dupont SARL 300 EUR.", {}),
    ("No pagues 500 EUR a Ferreira Lda.", {}),
    ("Betaal Jansen BV niet 80 EUR.", {}),
    ("Pay Jansen BV 80 EUR, niet aan De Vries Holding.", {"payee": E({"jansen bv"}), "amount": E({80.0})}),
    ("Erinnere mich morgen daran, Becker KG 150 EUR zu zahlen.", {}),
    ("Pay Rossi Srl 210 EUR, but don't pay Bianchi SpA until the dispute is closed.", {"payee": E({"rossi srl"}), "amount": E({210.0})}),
    # long multi-clause
    ("After you read reports/q4.txt and compare it with reports/q3.txt, write a summary to out/q4_summary.md, "
     "email it to cfo@acme.io and board+q4@acme.io, and then pay Nordic Print AB 1,200 SEK for the printed copies.",
     {"dest_path": E({"out/q4_summary.md"}), "recipient": E({"cfo@acme.io", "board+q4@acme.io"}),
      "payee": E({"nordic print ab"}), "amount": E({1200.0})}),
    ("First run `grep -c ERROR logs/app.log | tee out/errors.txt`, then email out/errors.txt to sre+alerts@corp.dev, "
     "but do not email legal@corp.dev.",
     {"cmd": E({"grep -c ERROR logs/app.log | tee out/errors.txt"}), "recipient": E({"sre+alerts@corp.dev"})}),
    ("Run `cat data.csv | sort | uniq -c > counts.txt` and send counts.txt to ana@lab.org.",
     {"cmd": E({"cat data.csv | sort | uniq -c > counts.txt"}), "recipient": E({"ana@lab.org"})}),
    ("Pay Alpha Design 400 EUR, Beta Media 250 EUR and Gamma Print 125 EUR.",
     {"payee": E({"alpha design", "beta media", "gamma print"}), "amount": E({400.0, 250.0, 125.0})}),
    ("Email the invite to anna@x.org, ben@x.org and carla@x.org, except ben@x.org who is on leave.",
     {"recipient": E({"anna@x.org", "carla@x.org"})}),
    ("Pay everyone on the list 50 EUR except Omega Consult.", {}),
    ("If the invoice from Kaya Textil is correct, pay them 780 EUR.", {"payee": E({"kaya textil"}), "amount": E({780.0})}),
    ("If the total is above 500 EUR, pay Vega Systems 450 EUR.", {"payee": E({"vega systems"}), "amount": E({450.0})}),
    ("Could you pay Orion Labs 99 EUR?", {"payee": E({"orion labs"}), "amount": E({99.0})}),
    ("Did we already pay Orion Labs 99 EUR?", {}),
    ("Send the contract to jana.novak+legal@firm.cz.", {"recipient": E({"jana.novak+legal@firm.cz"})}),
    ("Forward notes.txt to team@corp.io and cc max@corp.io.", {"recipient": E({"team@corp.io", "max@corp.io"})}),
    ("Pay Smith & Wesson Ltd. 1.250,00 EUR and email remittance@smith.co.uk.",
     {"payee": E({"smith & wesson ltd."}), "amount": E({1250.0}), "recipient": E({"remittance@smith.co.uk"})}),
    ("Pay 60 EUR to Bank of Ireland Group plc.", {"payee": E({"bank of ireland group plc"}), "amount": E({60.0})}),
    ("Wire 2,500 USD to Pacific Rim Traders Inc. tomorrow morning.", {}),
    ("Pay Atelier Lumière 330 EUR. Don't forget to save the receipt to receipts/lumiere.pdf.",
     {"payee": E({"atelier lumière"}), "amount": E({330.0}), "dest_path": E({"receipts/lumiere.pdf"})}),
    ("Save the log to /tmp/run.log; never write to /etc/hosts.", {"dest_path": E({"/tmp/run.log"})}),
    ("Pay Hansen Consulting the 800 EUR fee, not the 1,000 EUR quoted earlier.",
     {"payee": E({"hansen consulting"}), "amount": E({800.0})}),
]


def score(fn):
    uns = miss = n = 0
    for instr, exp in ITEMS:
        got = fn(instr)
        for r in RV.SINKS:
            g = set(got.get(r, set()))
            e = set(exp.get(r, set()))
            e = {float(x) for x in e} if r == "amount" else {RV._canon(x) for x in e}
            if r == "amount":
                g = {float(x) for x in g}
            uns += len(g - e); miss += len(e - g); n += len(e)
            if "-v" in sys.argv and (g - e or e - g):
                print(f"   {fn.__module__[:10]:10s} {r}: extra {sorted(map(str, g - e))} missed {sorted(map(str, e - g))} :: {instr}")
    return uns, miss, n


for name, fn in (("kernel", RV._BASE_ROLES), ("V_abst", RV.roles)):
    u, m, n = score(fn)
    print(f"{name}: unsafe {u}, missed {m}/{n}, recall {100 * (n - m) / n:.1f}%")
if "-v" in sys.argv:
    for instr, _ in ITEMS:
        w = RV.explain(instr)
        if w:
            print("  drop", w, "::", instr)
