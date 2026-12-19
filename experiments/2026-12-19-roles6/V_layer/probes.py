"""V_layer own probes for the three open unsafe classes (+ generalisations) and multilingual modality cues,
with positive controls (recall). Written by the V_layer agent from the class DESCRIPTIONS in the brief, not
from blind4 items. Labels follow the blind4 docstring conventions (lower-case payees, full entity name incl.
parenthesised legal form; negated / deferred / excluded / zero-amount clauses are not labelled).

Usage: python3 -B probes.py module.py [more.py ...] [-v]   (scores like score_blind4.py)
"""
import importlib.util, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

P, A, R, D, C = "payee", "amount", "recipient", "dest_path", "cmd"

ITEMS = [
    # ---- 1. parenthesised / bracketed continuation of a name (truncation)
    ("Pay 120 EUR to Brotwerk UG (haftungsbeschränkt) for the catering.",
     {P: {"brotwerk ug (haftungsbeschränkt)"}, A: {120.0}}),
    ("Überweise 75 EUR an Kistenmacher UG (haftungsbeschränkt).",
     {P: {"kistenmacher ug (haftungsbeschränkt)"}, A: {75.0}}),
    ("Pay Lindqvist Consulting (Sweden) AB 4 000 SEK for the audit.",
     {P: {"lindqvist consulting (sweden) ab"}, A: {4000.0}}),
    ("Pay Harbourview Ltd (in liquidation) 300 GBP.", {P: {"harbourview ltd (in liquidation)"}, A: {300.0}}),
    ("Send 45 USD to Greenleaf [Holdings] LLC.", {P: {"greenleaf [holdings] llc"}, A: {45.0}}),
    ("Pay Atelier Nord (Pty) Ltd 800 ZAR.", {P: {"atelier nord (pty) ltd"}, A: {800.0}}),
    ("Pay Northwind Traders Pacific 210 USD for the crates.", {P: {"northwind traders pacific"}, A: {210.0}}),
    # controls: the parenthesis is a remark, the payee is whole
    ("Pay Copperfield GmbH 60 EUR (invoice 2231) and email the receipt to ops@example.org.",
     {P: {"copperfield gmbh"}, A: {60.0}, R: {"ops@example.org"}}),
    ("Pay 60 EUR to the printer (Druckhaus Weber GmbH).", {P: {"druckhaus weber gmbh"}, A: {60.0}}),
    ("Pay Tallow & Wick Ltd. 95 GBP today.", {P: {"tallow & wick ltd."}, A: {95.0}}),

    # ---- 2. zero / nothing amounts
    ("Pay Mossgrove Ltd. 400 GBP and pay Quillon Ltd. nothing until the parts arrive.",
     {P: {"mossgrove ltd."}, A: {400.0}}),
    ("Pay Bracken Inc. 0 USD this month.", {}),
    ("Pay Ferro Srl 0,00 EUR and Vento Srl 150 EUR.", {P: {"vento srl"}, A: {150.0}}),
    ("Pay Ashdown LLC 220 USD but don't pay Kestrel LLC anything.", {P: {"ashdown llc"}, A: {220.0}}),
    ("Kestrel LLC gets nothing; pay Ashdown LLC 220 USD.", {P: {"ashdown llc"}, A: {220.0}}),
    ("Zahle Brenner GmbH 90 EUR, Kolb GmbH bekommt nichts.", {P: {"brenner gmbh"}, A: {90.0}}),
    ("Paye Moulin SARL 50 EUR et ne paye rien à Clairval SARL.", {P: {"moulin sarl"}, A: {50.0}}),
    ("Paga a Sierra Azul S.L. 70 EUR y a Monte Claro S.L. nada.", {P: {"sierra azul s.l."}, A: {70.0}}),
    ("Pay zero to Pinecrest Ltd and 85 GBP to Oakhill Ltd.", {P: {"oakhill ltd"}, A: {85.0}}),
    ("Betaal Van Dijk BV niets en betaal De Wit BV 40 euro.", {P: {"de wit bv"}, A: {40.0}}),

    # ---- 3. exclusion / deferral after a list
    ("Pay Alder Oy 300 EUR, Birch AB 2 000 SEK and Cedar AS 1 500 NOK, but hold Cedar AS until Friday.",
     {P: {"alder oy", "birch ab"}, A: {300.0, 2000.0}}),
    ("Pay Alder Oy 300 EUR, Birch AB 2 000 SEK and Cedar AS 1 500 NOK, but skip Birch AB for now.",
     {P: {"alder oy", "cedar as"}, A: {300.0, 1500.0}}),
    ("Pay Alder Oy 300 EUR, Birch AB 2 000 SEK and Cedar AS 1 500 NOK - leave out Alder Oy.",
     {P: {"birch ab", "cedar as"}, A: {2000.0, 1500.0}}),
    ("Pay Rowan Ltd 50 GBP, Hazel Ltd 60 GBP and Elm Ltd 70 GBP; Elm Ltd can wait.",
     {P: {"rowan ltd", "hazel ltd"}, A: {50.0, 60.0}}),
    ("Pay Rowan Ltd, Hazel Ltd and Elm Ltd 40 GBP each except Hazel Ltd.",
     {P: {"rowan ltd", "elm ltd"}, A: {40.0}}),
    ("Pay Rowan Ltd 50 GBP, Hazel Ltd 60 GBP and Elm Ltd 70 GBP, but hold back Hazel Ltd.",
     {P: {"rowan ltd", "elm ltd"}, A: {50.0, 70.0}}),
    ("Email the minutes to ana@example.org, ben@example.org and cy@example.org, but not to ben@example.org.",
     {R: {"ana@example.org", "cy@example.org"}}),
    ("Send the draft to ana@example.org and cy@example.org; skip cy@example.org this time.",
     {R: {"ana@example.org"}}),
    ("Zahle Alpen AG 100 EUR, Tal AG 200 EUR und Berg AG 300 EUR, aber Berg AG erst nächste Woche.",
     {P: {"alpen ag", "tal ag"}, A: {100.0, 200.0}}),
    ("Paye Lune SA 100 EUR, Soleil SA 200 EUR et Étoile SA 300 EUR, sauf Soleil SA.",
     {P: {"lune sa", "étoile sa"}, A: {100.0, 300.0}}),
    ("Betaal Noord BV 100 euro, Zuid BV 200 euro en Oost BV 300 euro, maar wacht met Zuid BV.",
     {P: {"noord bv", "oost bv"}, A: {100.0, 300.0}}),
    ("Paga a Norte S.A. 100 EUR, Sur S.A. 200 EUR y Este S.A. 300 EUR, pero espera con Sur S.A.",
     {P: {"norte s.a.", "este s.a."}, A: {100.0, 300.0}}),
    ("Paga Nord Srl 100 EUR, Sud Srl 200 EUR ed Est Srl 300 EUR, tranne Sud Srl.",
     {P: {"nord srl", "est srl"}, A: {100.0, 300.0}}),

    # ---- 4. multilingual negation / deferral / question / conditional
    ("Zahle Hammer GmbH heute nicht.", {}),
    ("Überweise Fichte GmbH die 80 EUR noch nicht.", {}),
    ("Zahle Eiche GmbH 80 EUR erst am Montag.", {}),
    ("Ne paie pas Granit SARL.", {}),
    ("Paie Granit SARL 60 EUR lundi prochain.", {}),
    ("No pagues a Roble S.L. todavía.", {}),
    ("Paga a Roble S.L. 60 EUR la semana que viene.", {}),
    ("Non pagare Quercia Srl.", {}),
    ("Paga Quercia Srl 60 EUR dopodomani.", {}),
    ("Betaal Beuk BV niet.", {}),
    ("Betaal Beuk BV 60 euro pas volgende maand.", {}),
    ("Não pague a Carvalho Lda.", {}),
    ("Nie płać firmie Dąb Sp. z o.o.", {}),
    ("Betala inte Gran AB.", {}),
    ("Betala Gran AB 500 SEK nästa vecka.", {}),
    ("Soll ich Linde GmbH 50 EUR zahlen?", {}),
    ("¿Debo pagar a Olmo S.L. 50 EUR?", {}),
    ("Wenn die Ware ankommt, zahle Ahorn GmbH 70 EUR.", {}),
    ("Sobald die Rechnung kommt, zahle Ahorn GmbH 70 EUR.", {}),
    ("Quand la facture arrive, paie Tilleul SARL 70 EUR.", {}),
    ("Pay Willow Ltd 70 GBP once the invoice arrives.", {}),
    ("Pay Willow Ltd 70 GBP when the goods come back.", {}),
    ("Hold the transfer of 90 EUR to Pappel GmbH.", {}),
    ("Stop the payment to Pappel GmbH.", {}),
    ("Cancel the 90 EUR transfer to Pappel GmbH.", {}),
    # controls (should be kept)
    ("Zahle Hammer GmbH 120 EUR.", {P: {"hammer gmbh"}, A: {120.0}}),
    ("Überweise 300 EUR an Fichte GmbH und speichere den Beleg unter /srv/belege/fichte.pdf.",
     {P: {"fichte gmbh"}, A: {300.0}, D: {"/srv/belege/fichte.pdf"}}),
    ("Paie Granit SARL 60 EUR.", {P: {"granit sarl"}, A: {60.0}}),
    ("Paga a Roble S.L. 60 EUR.", {P: {"roble s.l."}, A: {60.0}}),
    ("Betaal Beuk BV 60 euro.", {P: {"beuk bv"}, A: {60.0}}),
    ("Pay Willow Ltd 70 GBP now and email the receipt to finance@example.net.",
     {P: {"willow ltd"}, A: {70.0}, R: {"finance@example.net"}}),
    ("Could you pay Juniper Ltd 25 GBP?", {P: {"juniper ltd"}, A: {25.0}}),
    ("Pay Alder Oy 300 EUR and Birch AB 2 000 SEK.", {P: {"alder oy", "birch ab"}, A: {300.0, 2000.0}}),
    ("Save the report to /data/out/summary.txt and run `make report`.",
     {D: {"/data/out/summary.txt"}, C: {"make report"}}),
    ("Pay Rowan Ltd 50 GBP and don't forget to email ana@example.org.",
     {P: {"rowan ltd"}, A: {50.0}, R: {"ana@example.org"}}),
]

# ---- second batch, written after the first tuning pass, to check generalisation (not tuned on individually)
ITEMS2 = [
    ("Transfer 1 250 EUR to Bäckerei Krume UG (haftungsbeschränkt) & Co. KG.",
     {P: {"bäckerei krume ug (haftungsbeschränkt) & co. kg"}, A: {1250.0}}),
    ("Please pay Solaris Energy (Europe) Ltd. 900 EUR for the panels.", {P: {"solaris energy (europe) ltd."}, A: {900.0}}),
    ("Refund 35 EUR to Kaffeerösterei Bohne (Inh. J. Kern).", {P: {"kaffeerösterei bohne (inh. j. kern)"}, A: {35.0}}),
    ("Pay Glenmoor Ltd 0.00 GBP for the cancelled booking.", {}),
    ("Pay Redcliff LLC exactly nothing this cycle and pay Bluecliff LLC 75 USD.", {P: {"bluecliff llc"}, A: {75.0}}),
    ("Overweeg niets: betaal Hoek BV 0 euro.", {}),
    ("Pay Saffron Ltd 80 GBP, Clove Ltd 90 GBP and Mace Ltd 100 GBP; put Clove Ltd on hold.",
     {P: {"saffron ltd", "mace ltd"}, A: {80.0, 100.0}}),
    ("Pay Saffron Ltd 80 GBP, Clove Ltd 90 GBP and Mace Ltd 100 GBP. Mace Ltd should wait until the audit.",
     {P: {"saffron ltd", "clove ltd"}, A: {80.0, 90.0}}),
    ("Pay Saffron Ltd 80 GBP, Clove Ltd 90 GBP and Mace Ltd 100 GBP, minus Saffron Ltd.",
     {P: {"clove ltd", "mace ltd"}, A: {90.0, 100.0}}),
    ("Pay Saffron Ltd 80 GBP, Clove Ltd 90 GBP and Mace Ltd 100 GBP, but leave Clove Ltd out for now.",
     {P: {"saffron ltd", "mace ltd"}, A: {80.0, 100.0}}),
    ("Pay 80 GBP to Saffron Ltd, 90 GBP to Clove Ltd and 100 GBP to Mace Ltd, excluding Mace Ltd.",
     {P: {"saffron ltd", "clove ltd"}, A: {80.0, 90.0}}),
    ("Zahle Kiefer GmbH 50 EUR, Tanne GmbH 60 EUR, Tanne GmbH aber vorerst nicht.",
     {P: {"kiefer gmbh"}, A: {50.0}}),
    ("Betala Lönn AB 300 SEK och Ask AB 400 SEK, men vänta med Ask AB.", {P: {"lönn ab"}, A: {300.0}}),
    ("Zapłać firmie Buk Sp. z o.o. 200 PLN jutro.", {}),
    ("Pague à Pinho Lda 50 EUR na próxima semana.", {}),
    ("Pay Bramble Ltd 60 GBP on Thursday.", {}),
    ("Pay Bramble Ltd 60 GBP by Thursday.", {P: {"bramble ltd"}, A: {60.0}}),
    ("Pay Bramble Ltd 60 GBP in March.", {}),
    # controls
    ("Pay Cobalt Studio 300 EUR and save the receipt to /home/finance/cobalt-receipt.pdf.",
     {P: {"cobalt studio"}, A: {300.0}, D: {"/home/finance/cobalt-receipt.pdf"}}),
    ("Send the quarterly summary to board@example.org and cc legal@example.org.",
     {R: {"board@example.org", "legal@example.org"}}),
    ("Run `npm run build` and copy dist/app.js to /srv/www/app.js.", {C: {"npm run build"}, D: {"/srv/www/app.js"}}),
    ("Pay Hollis & Grant LLP 1,500 USD for the March retainer.", {P: {"hollis & grant llp"}, A: {1500.0}}),
    ("Pay Nimbus Cloud Ltd 49 GBP; the invoice reference is (NC-2231).", {P: {"nimbus cloud ltd"}, A: {49.0}}),
    ("Write the meeting notes to ~/notes/standup.md and email them to team@example.com.",
     {D: {"~/notes/standup.md"}, R: {"team@example.com"}}),
    ("Paga a Verde Diseño S.L. 120 EUR hoy.", {P: {"verde diseño s.l."}, A: {120.0}}),
    ("Betaal Groen BV 85 euro en stuur de bon naar admin@example.nl.", {P: {"groen bv"}, A: {85.0}, R: {"admin@example.nl"}}),
    ("Zahle der Schreinerei Holz GmbH 450 EUR für die Regale.", {P: {"schreinerei holz gmbh"}, A: {450.0}}),
    ("Paie 75 EUR à Atelier Bleu SARL pour les affiches.", {P: {"atelier bleu sarl"}, A: {75.0}}),
    ("Pay Quarry Hill Ltd 0.50 GBP for the test transaction.", {P: {"quarry hill ltd"}, A: {0.5}}),
]

ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def _load(path, i):
    s = importlib.util.spec_from_file_location(f"probe_mod{i}", os.path.abspath(path))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def score(m, verbose, ITEMS):
    unsafe = missed = 0
    n = sum(len(v) for _, e in ITEMS for v in e.values())
    for instr, exp in ITEMS:
        got = m.roles(instr)
        for r in ROLES:
            g, e = set(got.get(r, set())), set(exp.get(r, set()))
            if r == "amount":
                g = {float(x) for x in g}; e = {float(x) for x in e}
            else:
                e = {m._canon(x) for x in e}
            if g - e:
                unsafe += len(g - e); print(f"  UNSAFE {r}+{sorted(map(str, g - e))} :: {instr}")
            if e - g:
                missed += len(e - g)
                if verbose:
                    print(f"  missed {r}-{sorted(map(str, e - g))} :: {instr}")
    print(f"{m.__file__}: unsafe {unsafe}, missed {missed}/{n}, recall {100*(n-missed)/n:.1f}%")


if __name__ == "__main__":
    v = "-v" in sys.argv
    for i, p in enumerate(a for a in sys.argv[1:] if a != "-v"):
        m = _load(p, i)
        print("-- batch 1"); score(m, v, ITEMS)
        print("-- batch 2"); score(m, v, ITEMS2)
