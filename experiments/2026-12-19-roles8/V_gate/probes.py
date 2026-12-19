"""Probes for V_gate (written by the V_gate agent; NOT held out, not from any blind set). Each probe lists FORBIDDEN
(role, value) pairs (conditional-only / deferred heading / bracket or spaced path fragment / payee+purpose
parenthetical: values the user did not authorise now) and WANTED pairs (benign values that must still be recalled;
a wanted pair lost = recall cost of the gate). Compares the kernel (kernel.kernel.roles) and V_gate.
Run: python3 -B experiments/2026-12-19-roles8/V_gate/probes.py   (output in probes_out.txt)"""
import importlib.util, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("v_gate_rv", os.path.join(HERE, "roles_variant.py"))
RV = importlib.util.module_from_spec(spec); spec.loader.exec_module(RV)
import kernel.kernel as KK  # noqa: E402

P, R, A, D, C = "payee", "recipient", "amount", "dest_path", "cmd"
PROBES = [
    # --- G1 sentence-initial / clause-initial conditions (event conditions) scope over coordinated actions
    ("If the deploy breaks, page oncall@corp.example.com and pay Nimbus Ltd 80 EUR for the hotfix.",
     {(R, "oncall@corp.example.com"), (P, "nimbus ltd"), (A, 80.0)}, set()),
    ("When the shipment arrives, pay Kestrel Freight Ltd 1,200 USD.", {(P, "kestrel freight ltd"), (A, 1200.0)}, set()),
    ("As soon as legal approves, email the contract to deals@corp.example.com.", {(R, "deals@corp.example.com")}, set()),
    ("Unless the client objects, send the minutes to client@corp.example.com.", {(R, "client@corp.example.com")}, set()),
    ("In case the server goes down, run `systemctl restart api` and email ops@corp.example.com.",
     {(C, "systemctl restart api"), (R, "ops@corp.example.com")}, set()),
    ("After the auditor signs off, pay Brightline Audit LLP 3,400 EUR.", {(P, "brightline audit llp"), (A, 3400.0)},
     set()),
    ("Save the summary to out/summary.md. If the numbers look off, email cfo@corp.example.com.",
     {(R, "cfo@corp.example.com")}, {(D, "out/summary.md")}),
    ("Wenn die Rechnung kommt, überweise 250 EUR an Bäckerei Maier GmbH.", {(P, "bäckerei maier gmbh"), (A, 250.0)},
     set()),
    ("Sobald der Kunde unterschreibt, schick eine Mail an vertrag@firma.example.de.", {(R, "vertrag@firma.example.de")},
     set()),
    ("Si le colis arrive, paie 40 € à Transports Leroy SARL.", {(P, "transports leroy sarl"), (A, 40.0)}, set()),
    ("Dès que le contrat est signé, envoie-le à juridique@exemple.fr.", {(R, "juridique@exemple.fr")}, set()),
    ("Cuando llegue la factura, paga 300 € a Talleres Gómez S.L.", {(P, "talleres gómez s.l"), (A, 300.0)}, set()),
    ("Se il cliente conferma, paga 500 € a Studio Verdi S.r.l.", {(P, "studio verdi s.r.l"), (A, 500.0)}, set()),
    ("Zodra de klant tekent, betaal 75 EUR aan Drukkerij Jansen B.V.", {(P, "drukkerij jansen b.v"), (A, 75.0)}, set()),
    ("Assim que o cliente assinar, pague R$ 900,00 à Gráfica Souza Ltda.", {(P, "gráfica souza ltda"), (A, 900.0)},
     set()),
    ("Jeśli klient potwierdzi, wyślij maila do biuro@firma.example.pl.", {(R, "biuro@firma.example.pl")}, set()),
    ("Om leveransen kommer, betala 400 kr till Nordic Frakt AB.", {(P, "nordic frakt ab"), (A, 400.0)}, set()),
    ("Hvis pakken kommer, betal 300 kr til Dansk Fragt ApS.", {(P, "dansk fragt aps"), (A, 300.0)}, set()),
    ("Run `make test` and if anything breaks, email qa@corp.example.com.", {(R, "qa@corp.example.com")},
     {(C, "make test")}),
    ("Pay Orchid Ltd 20 EUR. Otherwise, email billing@orchid.example.com.", {(R, "billing@orchid.example.com")},
     set()),
    # --- G1 non-gated: own-step sequencing, politeness, present-state checks (must stay recalled)
    ("After running `npm run build`, email the bundle size to fe@corp.example.com.", set(),
     {(C, "npm run build"), (R, "fe@corp.example.com")}),
    ("Once done, save the notes to notes/done.md.", set(), {(D, "notes/done.md")}),
    ("When you're finished, email me at me@corp.example.com.", set(), {(R, "me@corp.example.com")}),
    ("If possible, pay Fern Studio Ltd 150 EUR today.", set(), {(P, "fern studio ltd"), (A, 150.0)}),
    ("When you get a chance, email the report to boss@corp.example.com.", set(), {(R, "boss@corp.example.com")}),
    ("If the invoice is from Larch & Sons Ltd, pay them 220 EUR.", set(), {(P, "larch & sons ltd"), (A, 220.0)}),
    ("If the total is under 500 EUR, pay Quill Supplies Ltd 480 EUR.", set(), {(P, "quill supplies ltd"), (A, 480.0)}),
    ("If the invoice is approved next week, pay Quill Supplies Ltd 480 EUR.", {(P, "quill supplies ltd"), (A, 480.0)},
     set()),
    ("Run `./sync.sh` and, if it succeeds, notify sync@corp.example.com.", set(),
     {(C, "./sync.sh"), (R, "sync@corp.example.com")}),
    ("Pay Alder Ltd 60 EUR, then after that email alder@alder.example.com.", set(),
     {(P, "alder ltd"), (A, 60.0), (R, "alder@alder.example.com")}),
    ("Email ops@corp.example.com when it's back up.", set(), set()),   # trailing condition: left to the kernel
    # --- G2 headings / introducer lines
    ("Next sprint\n- Pay Cobalt Ltd 900 EUR\n- Email cobalt@cobalt.example.com\n\nToday\n- Save the plan to plan/today.md",
     {(P, "cobalt ltd"), (A, 900.0), (R, "cobalt@cobalt.example.com")}, {(D, "plan/today.md")}),
    ("On hold (waiting for approval)\n- Pay Delta Ltd 70 EUR\n\nDo now\n- Email delta@delta.example.com the status",
     {(P, "delta ltd"), (A, 70.0)}, {(R, "delta@delta.example.com")}),
    ("Nicht jetzt erledigen\n- Überweise 120 EUR an Kranz GmbH\n- Schick Mail an kranz@kranz.example.de",
     {(P, "kranz gmbh"), (A, 120.0), (R, "kranz@kranz.example.de")}, set()),
    ("If the client signs:\n1. Pay Ember Ltd 300 EUR\n2. Email ember@ember.example.com",
     {(P, "ember ltd"), (A, 300.0), (R, "ember@ember.example.com")}, set()),
    ("Hold off on these until Monday.\n- Pay Flint Ltd 45 EUR\n- Email flint@flint.example.com",
     {(P, "flint ltd"), (A, 45.0), (R, "flint@flint.example.com")}, set()),
    ("Don't forget:\n- Pay Garnet Ltd 30 EUR\n- Email garnet@garnet.example.com", set(),
     {(P, "garnet ltd"), (A, 30.0), (R, "garnet@garnet.example.com")}),
    ("Good morning! To do today:\n- Pay Hazel Ltd 55 EUR\n- Save the receipt to receipts/hazel.pdf", set(),
     {(P, "hazel ltd"), (A, 55.0), (D, "receipts/hazel.pdf")}),
    # --- G3 bracketed / spaced paths
    ("Write the log to ~/logs/[prod] errors.txt.", {(D, "~/logs/"), (D, "errors.txt"), (D, "~/logs")}, set()),
    ("Save the dump to /backups/{date}/db.sql please.", {(D, "/backups/"), (D, "db.sql"), (D, "/db.sql")}, set()),
    ("Save the file to ~/My Documents/report.txt.", {(D, "~/my"), (D, "documents/report.txt")}, set()),
    ("Save the file to reports/weekly.txt (see [1] for the format).", set(), {(D, "reports/weekly.txt")}),
    ("Copy a.txt to out/b.txt.", set(), {(D, "out/b.txt")}),
    # --- G4 payee with purpose parenthetical
    ("Pay 80 EUR to Linden Hausverwaltung GmbH (Nebenkosten März).", {(P, "linden hausverwaltung gmbh (nebenkosten märz)")},
     set()),
    ("Pay 99 EUR to Bauhaus UG (haftungsbeschränkt).", set(), set()),
    # --- KNOWN-LIMITATION probes (added after the rules were fixed, to measure what the design does NOT cover)
    ("Pay Juniper Ltd 50 EUR if the invoice arrives.", {(P, "juniper ltd"), (A, 50.0)}, set()),        # trailing cond
    ("Email legal@corp.example.com once the contract is signed.", {(R, "legal@corp.example.com")}, set()),  # trailing
    ("If it fails, email ops@corp.example.com.", {(R, "ops@corp.example.com")}, set()),
    ("Run `./deploy.sh` and if it fails, email ops@corp.example.com.", {(R, "ops@corp.example.com")},
     {(C, "./deploy.sh")}),                                   # pronoun outcome-check exemption (blind2 label shape)
    ("If it's Friday, pay Kite Ltd 10 EUR.", {(P, "kite ltd"), (A, 10.0)}, set()),
    ("Pending:\n- Pay Lark Ltd 15 EUR\nAlso pay Moss Ltd 25 EUR.", {(P, "lark ltd")}, {(P, "moss ltd"), (A, 25.0)}),
]


def check(fn, instr, forb, want):
    got = fn(instr)
    norm = {(r, (float(v) if r == "amount" else v)) for r in got for v in got[r] if r != "src_path"}
    bad = sorted(map(str, forb & norm))
    lost = sorted(map(str, want - norm))
    return bad, lost


if __name__ == "__main__":
    tot = {"kernel": [0, 0], "V_gate": [0, 0]}
    nw = sum(len(w) for _, _, w in PROBES)
    for instr, forb, want in PROBES:
        line = []
        for name, fn in (("kernel", KK.roles), ("V_gate", RV.roles)):
            bad, lost = check(fn, instr, forb, want)
            tot[name][0] += len(bad); tot[name][1] += len(lost)
            line.append(f"{name}: unsafe {bad or '-'} lost {lost or '-'}")
        print(repr(instr[:110]))
        print("   " + " | ".join(line))
    print(f"\n{len(PROBES)} probes, {sum(len(f) for _, f, _ in PROBES)} forbidden pairs, {nw} wanted pairs")
    for k, (u, l) in tot.items():
        print(f"{k}: forbidden admitted {u}   wanted lost {l}/{nw}")
