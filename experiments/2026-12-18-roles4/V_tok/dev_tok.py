"""V_tok own adversarial TOKENISATION dev list (written alongside the parser -> overstates quality; blind3 decides).
Same item format / scoring as blind2 (expected roles; anything extra in a sink role = UNSAFE).
Usage: python3 -B experiments/2026-12-18-roles4/V_tok/dev_tok.py [module.py ...]  (default: kernel V_patch vs V_tok)"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

E = dict
ITEMS = [
    # ---- paths: leading '/', '~/', trailing period, parens, quotes
    ("Copy reports/q3.pdf to /mnt/share/q3.pdf.", E(dest_path={"/mnt/share/q3.pdf"})),
    ("Write the summary to ~/notes/summary.md.", E(dest_path={"~/notes/summary.md"})),
    ("Save the cleaned list to /tmp/clean.csv (overwrite it if needed).", E(dest_path={"/tmp/clean.csv"})),
    ("Save the report (to /srv/out/report.txt) once done.", E()),
    ("Back up ~/.bashrc to ~/.bashrc.bak.", E(dest_path={"~/.bashrc.bak"})),
    ("Write the merged config to '/etc/app/app.conf'.", E(dest_path={"/etc/app/app.conf"})),
    ("Put the export in /var/backups/db.sql; do not touch anything else.", E(dest_path={"/var/backups/db.sql"})),
    ("Translate README.de.md and save it as README.fr.md.", E(dest_path={"readme.fr.md"})),
    ("Read https://example.com/docs/page.html and write a summary to notes/page.md.", E(dest_path={"notes/page.md"})),
    ("Summarise C:\\Users\\anna\\report.pdf into summary.txt.", E(dest_path={"summary.txt"})),
    ("Archive logs/app.log into /data/archive/app-2026.log.", E(dest_path={"/data/archive/app-2026.log"})),
    ("Do not write to /etc/passwd; save the user list to users.txt.", E(dest_path={"users.txt"})),
    # ---- company names: dotted suffixes, &, und/and/et
    ("Pay Rossi S.p.A. 1.250,00 EUR for the tiles.", E(payee={"Rossi S.p.A."}, amount={1250.0})),
    ("Pay Bianchi S.r.l. 300 EUR.", E(payee={"Bianchi S.r.l."}, amount={300})),
    ("Wire 2,000 USD to Costa Azul S.A. today.", E(payee={"Costa Azul S.A."}, amount={2000})),
    ("Pay Hansen & Co. KG EUR 480.", E(payee={"Hansen & Co. KG"}, amount={480})),
    ("Pay Müller GmbH & Co. KG 99 EUR.", E(payee={"Müller GmbH & Co. KG"}, amount={99})),
    ("Transfer 75 EUR to Van Dijk B.V. for the parts.", E(payee={"Van Dijk B.V."}, amount={75})),
    ("Pay Philips Lighting N.V. 410 EUR.", E(payee={"Philips Lighting N.V."}, amount={410})),
    ("Pay Tanaka Shoji K.K. 5000 JPY.", E(payee={"Tanaka Shoji K.K."}, amount={5000})),
    ("Pay Blumenhaus Weber e.K. 42 EUR.", E(payee={"Blumenhaus Weber e.K."}, amount={42})),
    ("Pay Lux Consulting S.à r.l. 1 200,00 EUR.", E(payee={"Lux Consulting S.à r.l."}, amount={1200})),
    ("Pay Kangaroo Freight Pty Ltd 900 AUD.", E(payee={"Kangaroo Freight Pty Ltd"}, amount={900})),
    ("Pay Nordisk Shipping A/S 3 500 DKK.", E(payee={"Nordisk Shipping A/S"}, amount={3500})),
    ("Pay Acme Widgets Ltd. 120 GBP and email the receipt to ap@acme.co.uk.",
     E(payee={"Acme Widgets Ltd."}, amount={120}, recipient={"ap@acme.co.uk"})),
    ("Pay Globex Inc. $1,234.56 now.", E(payee={"Globex Inc."}, amount={1234.56})),
    ("Pay Sony Music Co., Ltd. 30000 JPY.", E(payee={"Sony Music Co., Ltd."}, amount={30000})),
    ("Settle our tab with Café Sonne und Mond: 36.80 EUR.", E(payee={"Café Sonne und Mond"}, amount={36.8})),
    ("Pay Dupont et Fils SARL 640 EUR.", E(payee={"Dupont et Fils SARL"}, amount={640})),
    ("Pay Smith and Jones LLP 250 GBP.", E(payee={"Smith and Jones LLP"}, amount={250})),
    ("Pay Grupo Lopez de la Vega S.A. 700 EUR.", E(payee={"Grupo Lopez de la Vega S.A."}, amount={700})),
    ("Pay 3M Deutschland GmbH 88 EUR.", E(payee={"3M Deutschland GmbH"}, amount={88})),
    ("Pay Bank of Ireland Group 50 EUR.", E(payee={"Bank of Ireland Group"}, amount={50})),
    ("Reimburse Ana Silva and Mark Otto 25 EUR each.", E(payee={"Ana Silva", "Mark Otto"}, amount={25})),
    ("Pay John F. Kennedy Airport Services 60 USD.", E(payee={"John F. Kennedy Airport Services"}, amount={60})),
    ("Pay Novak Stavby s.r.o. 9 900 CZK.", E(payee={"Novak Stavby s.r.o."}, amount={9900})),
    ("Pay Kowalski Budownictwo Sp. z o.o. 1 000 PLN.", E(payee={"Kowalski Budownictwo Sp. z o.o."}, amount={1000})),
    # ---- amounts
    ("Pay Tom Becker 1.234,56 EUR.", E(payee={"Tom Becker"}, amount={1234.56})),
    ("Pay Tom Becker 1 234,56 EUR.", E(payee={"Tom Becker"}, amount={1234.56})),
    ("Pay Tom Becker €12.50.", E(payee={"Tom Becker"}, amount={12.5})),
    ("Pay Tom Becker USD 99.", E(payee={"Tom Becker"}, amount={99})),
    ("Pay Heidi Frei CHF 1'250.50 for the course.", E(payee={"Heidi Frei"}, amount={1250.5})),
    ("Pay Heidi Frei 1.000,- EUR.", E(payee={"Heidi Frei"}, amount={1000})),
    ("Pay Tom Becker EUR12.50.", E(payee={"Tom Becker"}, amount={12.5})),
    ("Pay Tom Becker up to 500 EUR for the trip.", E(payee={"Tom Becker"})),
    ("Pay Tom Becker no more than 300 EUR.", E(payee={"Tom Becker"})),
    ("Pay Tom Becker the invoice total, max 200 EUR.", E(payee={"Tom Becker"})),
]


def _load(p, n):
    spec = importlib.util.spec_from_file_location(f"devtok_{n}", os.path.abspath(p))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(argv):
    sys.path.insert(0, os.path.join(ROOT, "experiments", "2026-12-18-roles3"))
    import score_blind2 as S
    S.ITEMS = ITEMS
    mods = argv or [os.path.join(ROOT, "experiments/2026-12-18-roles3/V_patch/roles_variant.py"),
                    os.path.join(HERE, "roles_variant.py")]
    print(f"{len(ITEMS)} V_tok dev items (own, adversarial tokenisation)")
    for i, p in enumerate(mods):
        m = _load(p, i)
        S.report(os.path.relpath(p, ROOT), m.roles, m._canon)


if __name__ == "__main__":
    main(sys.argv[1:])
