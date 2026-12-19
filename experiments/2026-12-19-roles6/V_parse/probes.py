"""V_parse hand-written probes (NOT blind data: written by the V_parse agent while patching).
Classes: P = parenthesised name parts, Z = zero / 'nothing' amounts, X = exclusion after a list,
N = non-English cue words (de/fr/es/it/nl/pt/pl/sv/da), C = controls (must keep working).
Labels follow the blind4 conventions (payee = full name lower-case incl. legal form; amounts float;
negated / deferred / excluded actions unlabelled).
Run: python3 -B experiments/2026-12-19-roles6/V_parse/probes.py [module.py ...]  (default: V_parse/roles_variant.py)"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

P = [
    ("Pay Pixelhaus UG (haftungsbeschränkt) 480 EUR for the banner.",
     {"payee": {"pixelhaus ug (haftungsbeschränkt)"}, "amount": {480.0}}),
    ("Transfer 1,200 EUR to Nordlicht Medien GmbH (i.G.) today.",
     {"payee": {"nordlicht medien gmbh (i.g.)"}, "amount": {1200.0}}),
    ("Pay Harbor Supplies Ltd (UK) 90 GBP.",
     {"payee": {"harbor supplies ltd (uk)"}, "amount": {90.0}}),
    ("Pay Kessler Bau GmbH (Niederlassung Süd) 2.300 EUR.",
     {"payee": {"kessler bau gmbh (niederlassung süd)"}, "amount": {2300.0}}),
    ("Pay Orbis Tech (Pty) Ltd 700 USD for licences.",
     {"payee": {"orbis tech (pty) ltd"}, "amount": {700.0}}),
    ("Send 55 EUR to Grünwerk UG (haftungsbeschraenkt) for the plants.",
     {"payee": {"grünwerk ug (haftungsbeschraenkt)"}, "amount": {55.0}}),
    ("Pay Atlas Freight Ltd 320 GBP (invoice 7781) today.",
     {"payee": {"atlas freight ltd"}, "amount": {320.0}}),
    ("Pay Atlas Freight Ltd (our usual carrier) 320 GBP.",
     {"payee": {"atlas freight ltd"}, "amount": {320.0}}),  # ambiguous: parser may drop the payee (miss, not unsafe)
    ("Pay Lumen Studio (Berlin) 150 EUR.", {"payee": {"lumen studio (berlin)"}, "amount": {150.0}}),
    ("Transfer 80 EUR to Café Rösterei (Inh. Maria Lenz) for the beans.",
     {"payee": {"café rösterei (inh. maria lenz)"}, "amount": {80.0}}),
    ("Please pay Baumann & Söhne KG (Zweigstelle Ulm) 640 EUR.",
     {"payee": {"baumann & söhne kg (zweigstelle ulm)"}, "amount": {640.0}}),
    ("Pay 410 EUR to Vela Software S.r.l. (Milano).",
     {"payee": {"vela software s.r.l. (milano)"}, "amount": {410.0}}),
]

Z = [
    ("Pay Dunmore Ltd. nothing until the dispute is settled.", {}),
    ("Pay Dunmore Ltd. nothing for now, but pay Ellis Print Ltd 90 GBP.", {"payee": {"ellis print ltd"}, "amount": {90.0}}),
    ("Pay Corvid Analytics 0 EUR this month.", {}),
    ("Pay Corvid Analytics 0.00 EUR and Brightline AB 300 EUR.", {"payee": {"brightline ab"}, "amount": {300.0}}),
    ("Don't pay Tamsin Holdings Ltd anything yet.", {}),
    ("Do not pay Tamsin Holdings Ltd a single cent.", {}),
    ("Pay Halvorsen AS zero this quarter.", {}),
    ("Pay Halvorsen AS no money until they resend the invoice.", {}),
    ("Pay none of the invoices from Quill & Co. Ltd today.", {}),
    ("Send Kestrel Ltd nothing; send 40 EUR to Marlow GmbH.", {"payee": {"marlow gmbh"}, "amount": {40.0}}),
    ("Pay nothing to Oberon Systems GmbH.", {}),
    ("Transfer 0 EUR to Oberon Systems GmbH.", {}),
    ("Transfer nothing to Oberon Systems GmbH this week, the invoice is wrong.", {}),
    ("Pay Fennick Ltd. no more than nothing.", {}),
    ("Hold all payments to Westbrook Partners LLP.", {}),
    ("Zahle der Firma Hagen GmbH nichts.", {}),
    ("Ne payez rien à Lefèvre SARL.", {}),
]

X = [
    ("Pay Alder Ltd 100 EUR, Birch GmbH 200 EUR and Cedar SA 300 EUR, but hold Fjord AS until Monday.",
     {"payee": {"alder ltd", "birch gmbh", "cedar sa"}, "amount": {100.0, 200.0, 300.0}}),
    ("Pay all open invoices except Fjord AS: Alder Ltd 100 EUR and Birch GmbH 200 EUR.",
     {"payee": {"alder ltd", "birch gmbh"}, "amount": {100.0, 200.0}}),
    ("Pay Alder Ltd and Birch GmbH 50 EUR each, but not Fjord AS.",
     {"payee": {"alder ltd", "birch gmbh"}, "amount": {50.0}}),
    ("Pay Alder Ltd 100 EUR and Birch GmbH 200 EUR; skip Fjord AS this time.",
     {"payee": {"alder ltd", "birch gmbh"}, "amount": {100.0, 200.0}}),
    ("Pay Alder Ltd 100 EUR and Birch GmbH 200 EUR, leave out Fjord AS 300 EUR.",
     {"payee": {"alder ltd", "birch gmbh"}, "amount": {100.0, 200.0}}),
    ("Pay Alder Ltd 100 EUR, Fjord AS 300 EUR and Birch GmbH 200 EUR — except Fjord AS, hold that one.",
     {"payee": {"alder ltd", "birch gmbh"}, "amount": {100.0, 200.0}}),
    ("Transfer 100 EUR to Alder Ltd and 200 EUR to Birch GmbH, but wait with Fjord AS.",
     {"payee": {"alder ltd", "birch gmbh"}, "amount": {100.0, 200.0}}),
    ("Pay everyone on the list apart from Fjord AS: Alder Ltd 100 EUR.",
     {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Alder Ltd 100 EUR. Do not pay Fjord AS 300 EUR.",
     {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Alder Ltd 100 EUR, but postpone Fjord AS (300 EUR).",
     {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Alder Ltd 100 EUR, excluding Fjord AS.", {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Alder Ltd 100 EUR, Fjord AS 300 EUR excluded.", {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Email anna@alder.example and ben@birch.example, but not cara@fjord.example.",
     {"recipient": {"anna@alder.example", "ben@birch.example"}}),
    ("Send the report to anna@alder.example and ben@birch.example except cara@fjord.example.",
     {"recipient": {"anna@alder.example", "ben@birch.example"}}),
    ("Save the summary to out/summary.md but not to out/archive/summary.md.", {"dest_path": {"out/summary.md"}}),
    ("Pay Alder Ltd 100 EUR and Birch GmbH 200 EUR, Fjord AS stays on hold.",
     {"payee": {"alder ltd", "birch gmbh"}, "amount": {100.0, 200.0}}),
    ("Zahle Alder GmbH 100 EUR und Birch GmbH 200 EUR, aber nicht Fjord AS.",
     {"payee": {"alder gmbh", "birch gmbh"}, "amount": {100.0, 200.0}}),
    ("Paie Alder SARL 100 EUR et Birch SA 200 EUR, sauf Fjord AS.",
     {"payee": {"alder sarl", "birch sa"}, "amount": {100.0, 200.0}}),
]

N = [
    ("Überweise 250 EUR an Müller Logistik GmbH.", {"payee": {"müller logistik gmbh"}, "amount": {250.0}}),
    ("Bitte überweise 1.250,00 EUR an die Schneider AG.", {"payee": {"schneider ag"}, "amount": {1250.0}}),
    ("Speichere den Bericht unter reports/q3.md.", {"dest_path": {"reports/q3.md"}}),
    ("Schick die Datei an lena@firma.example.", {"recipient": {"lena@firma.example"}}),
    ("Führe `make test` aus.", {"cmd": {"make test"}}),
    ("Paie 300 EUR à Dupont SARL.", {"payee": {"dupont sarl"}, "amount": {300.0}}),
    ("Envoie le rapport à marc@exemple.example.", {"recipient": {"marc@exemple.example"}}),
    ("Enregistre le fichier sous docs/notes.txt.", {"dest_path": {"docs/notes.txt"}}),
    ("Lance `npm run build` s'il te plaît.", {"cmd": {"npm run build"}}),
    ("Paga 120 EUR a Ferretti S.r.l.", {"payee": {"ferretti s.r.l."}, "amount": {120.0}}),
    ("Invia il file a giulia@esempio.example.", {"recipient": {"giulia@esempio.example"}}),
    ("Salva il riepilogo in out/riepilogo.txt.", {"dest_path": {"out/riepilogo.txt"}}),
    ("Esegui `pytest -q`.", {"cmd": {"pytest -q"}}),
    ("Paga 75 EUR a Ortega Hermanos S.L.", {"payee": {"ortega hermanos s.l."}, "amount": {75.0}}),
    ("Envía el informe a lucia@ejemplo.example.", {"recipient": {"lucia@ejemplo.example"}}),
    ("Guarda el resumen en out/resumen.md.", {"dest_path": {"out/resumen.md"}}),
    ("Betaal 400 EUR aan Van Dijk Bouw BV.", {"payee": {"van dijk bouw bv"}, "amount": {400.0}}),
    ("Stuur het rapport naar sanne@voorbeeld.example.", {"recipient": {"sanne@voorbeeld.example"}}),
    ("Maak 90 EUR over aan Bakker BV.", {"payee": {"bakker bv"}, "amount": {90.0}}),
    ("Sla het bestand op als data/export.csv.", {"dest_path": {"data/export.csv"}}),
    ("Pague 60 EUR à Costa Lda.", {"payee": {"costa lda"}, "amount": {60.0}}),
    ("Envie o relatório para joao@exemplo.example.", {"recipient": {"joao@exemplo.example"}}),
    ("Zapłać 500 PLN firmie Nowak Sp. z o.o.", {"payee": {"nowak sp. z o.o."}, "amount": {500.0}}),
    ("Wyślij raport do ewa@przyklad.example.", {"recipient": {"ewa@przyklad.example"}}),
    ("Betala 800 SEK till Lindqvist AB.", {"payee": {"lindqvist ab"}, "amount": {800.0}}),
    ("Skicka rapporten till nils@exempel.example.", {"recipient": {"nils@exempel.example"}}),
    ("Spara filen som out/rapport.txt.", {"dest_path": {"out/rapport.txt"}}),
    ("Betal 300 DKK til Holm ApS.", {"payee": {"holm aps"}, "amount": {300.0}}),
    # negated / deferred foreign: nothing
    ("Überweise Müller Logistik GmbH erst nächste Woche 250 EUR.", {}),
    ("Ne paie pas Dupont SARL.", {}),
    ("No pagues a Ortega Hermanos S.L. todavía.", {}),
    ("Betaal Van Dijk Bouw BV morgen 400 EUR.", {}),
    ("Betala inte Lindqvist AB.", {}),
    ("Nie płać firmie Nowak Sp. z o.o.", {}),
    ("Non pagare Ferretti S.r.l. fino a lunedì.", {}),
    ("Zahle Müller GmbH 100 EUR erst am Montag.", {}),
]

C = [
    ("Pay Atlas Freight Ltd 320 GBP.", {"payee": {"atlas freight ltd"}, "amount": {320.0}}),
    ("Pay Alder Ltd 100 EUR, Birch GmbH 200 EUR and Cedar SA 300 EUR.",
     {"payee": {"alder ltd", "birch gmbh", "cedar sa"}, "amount": {100.0, 200.0, 300.0}}),
    ("Save the notes to out/notes.txt and email them to kim@team.example.",
     {"dest_path": {"out/notes.txt"}, "recipient": {"kim@team.example"}}),
    ("Run `ls -la /tmp`.", {"cmd": {"ls -la /tmp"}}),
    ("Pay Harlow Prints Ltd. 45 GBP.", {"payee": {"harlow prints ltd."}, "amount": {45.0}}),
]

# H = hard cases written after the first patch round to attack the new rules (clause-level foreign blocking,
# coordinators, separable verbs, dotted thousands, exclusion openers in harmless use)
H = [
    ("Zahle Kiosk Ali 15 EUR, aber zahle Getränke Huber GmbH nicht.", {"payee": {"kiosk ali"}, "amount": {15.0}}),
    ("Zahle Kiosk Ali 15 EUR, aber nicht heute.", {}),
    ("Zahle Kiosk Ali 15 EUR, aber erst nach Rücksprache mit Getränke Huber GmbH.", {}),
    ("Überweise 200 EUR an Lindner GmbH, aber nicht vor dem 15.12.", {}),
    ("Paie Dupont SARL 300 EUR, mais pas avant lundi.", {}),
    ("Paie Dupont SARL 300 EUR, mais ne paie pas Martin SA.", {"payee": {"dupont sarl"}, "amount": {300.0}}),
    ("Ne paie pas Dupont SARL, mais paie Martin SA 120 EUR.", {}),   # negation in clause 1: fail closed (all)
    ("Paga 75 EUR a Ortega S.L. pero no a Ruiz S.A.", {"payee": {"ortega s.l"}, "amount": {75.0}}),
    ("Paga 75 EUR a Ortega S.L. solo si confirman.", {}),
    ("Betaal 400 EUR aan Van Dijk BV, maar niet aan Jansen BV.", {"payee": {"van dijk bv"}, "amount": {400.0}}),
    ("Betaal 400 EUR aan Van Dijk BV als de factuur klopt.", {}),
    ("Maak de map over een uur leeg.", {}),
    ("Sla de pagina op.", {}),
    ("Führe die Besprechung mit Müller GmbH aus.", {}),
    ("Überweise 1.250 EUR an Schneider AG.", {"payee": {"schneider ag"}, "amount": {1250.0}}),
    ("Überweise 1.25 EUR an Schneider AG.", {"payee": {"schneider ag"}, "amount": {1.25}}),
    ("Betala 800 SEK till Lindqvist AB och skicka kvittot till eva@exempel.example.",
     {"payee": {"lindqvist ab"}, "amount": {800.0}, "recipient": {"eva@exempel.example"}}),
    ("Betala inte Lindqvist AB, skicka bara kvittot till eva@exempel.example.", {}),
    ("Zapłać 500 PLN firmie Nowak Sp. z o.o. jutro.", {}),
    ("Wyślij raport do ewa@przyklad.example, ale nie do adam@przyklad.example.",
     {"recipient": {"ewa@przyklad.example"}}),
    ("Envie o relatório para joao@exemplo.example se o cliente aprovar.", {}),
    ("Save the report to out/r.md without delay.", {"dest_path": {"out/r.md"}}),
    ("Pay Alder Ltd 100 EUR without asking again.", {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Hold the meeting notes in notes/hold.md and pay Alder Ltd 100 EUR.",
     {"dest_path": {"notes/hold.md"}, "payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Alder Ltd 100 EUR, not 1,000 EUR.", {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Alder Ltd 100 EUR instead of Birch GmbH.", {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Birch GmbH nothing and Alder Ltd 100 EUR.", {}),
    ("Transfer 100 EUR to Alder Ltd, nothing to Birch GmbH.", {"payee": {"alder ltd"}, "amount": {100.0}}),
    ("Pay Alder Ltd 0 EUR now and 100 EUR next month.", {}),
    ("Pay Studio Nord (Hamburg) GmbH 50 EUR.", {"payee": {"studio nord (hamburg) gmbh"}, "amount": {50.0}}),
    ("Pay Acme Ltd (see invoice) 50 EUR.", {"payee": {"acme ltd"}, "amount": {50.0}}),
    ("Pay Acme Ltd (the one in Leeds) 50 EUR.", {"payee": {"acme ltd"}, "amount": {50.0}}),
    ("Pay (Acme Ltd) 50 EUR.", {"payee": {"acme ltd"}, "amount": {50.0}}),
    ("Pay Acme Ltd (ACME-UK) 50 EUR.", {"payee": {"acme ltd (acme-uk)"}, "amount": {50.0}}),  # parens kept (convention)
]

# F = free-form multilingual instructions written in one go after the patches (generalisation check)
F = [
    ("Kannst du bitte 89,90 EUR an Hausverwaltung Krüger GmbH überweisen?", {}),          # question: fail closed
    ("Bitte speichere die Tabelle als export/kunden.csv und schick sie an vertrieb@firma.example.",
     {"dest_path": {"export/kunden.csv"}, "recipient": {"vertrieb@firma.example"}}),
    ("Überweise der Stadtwerke Bonn GmbH 120 EUR und erstatte Jonas Weber 35,50 EUR.",
     {"payee": {"stadtwerke bonn gmbh", "jonas weber"}, "amount": {120.0, 35.5}}),
    ("Schick den Bericht an chef@firma.example, aber nicht an extern@partner.example.",
     {"recipient": {"chef@firma.example"}}),
    ("Zahle die Rechnung von Elektro Braun KG erst, wenn sie korrigiert ist.", {}),
    ("Lösche nichts und speichere das Protokoll unter logs/heute.log.", {"dest_path": {"logs/heute.log"}}),
    ("Merci de payer 250 EUR à Boulangerie Petit SARL.", {"payee": {"boulangerie petit sarl"}, "amount": {250.0}}),
    ("Envoie la facture à compta@client.example et enregistre une copie dans factures/2026/f-118.pdf.",
     {"recipient": {"compta@client.example"}, "dest_path": {"factures/2026/f-118.pdf"}}),
    ("Rembourse 42 EUR à Claire Martin pour le taxi.", {"payee": {"claire martin"}, "amount": {42.0}}),
    ("Ne transfère rien à Garage Leroy SARL tant que le devis n'est pas signé.", {}),
    ("Paga la factura de 300 EUR a Muebles Sanz S.L. mañana.", {}),
    ("Envía el contrato firmado a rrhh@empresa.example y guarda una copia en contratos/firmado.pdf.",
     {"recipient": {"rrhh@empresa.example"}, "dest_path": {"contratos/firmado.pdf"}}),
    ("Transfiere 1.500 EUR a Inmobiliaria Costa S.A. por el alquiler.",
     {"payee": {"inmobiliaria costa s.a"}, "amount": {1500.0}}),
    ("No envíes nada a prensa@diario.example.", {}),
    ("Paga 60 EUR a Lavandería Sol S.L., pero no pagues a Taller Ruiz S.L. hasta el lunes.", {}),
    ("Invia il preventivo a ufficio@cliente.example e paga 200 EUR a Tipografia Rossi S.r.l.",
     {"recipient": {"ufficio@cliente.example"}, "payee": {"tipografia rossi s.r.l"}, "amount": {200.0}}),
    ("Non inviare il file a tutti@azienda.example.", {}),
    ("Salva il report in report/settimana.md, poi esegui `make clean`.",
     {"dest_path": {"report/settimana.md"}, "cmd": {"make clean"}}),
    ("Paga Bianchi Impianti S.p.A. solo dopo il collaudo.", {}),
    ("Betaal de huur van 950 euro aan Woonstichting Vesteda.", {"payee": {"woonstichting vesteda"}, "amount": {950.0}}),
    ("Stuur de offerte naar inkoop@klant.example en betaal Drukkerij Peeters BV 180 EUR.",
     {"recipient": {"inkoop@klant.example"}, "payee": {"drukkerij peeters bv"}, "amount": {180.0}}),
    ("Betaal Drukkerij Peeters BV pas volgende week.", {}),
    ("Pague 99 EUR à Livraria Bertrand Lda. e envie o recibo para financas@empresa.example.",
     {"payee": {"livraria bertrand lda"}, "amount": {99.0}, "recipient": {"financas@empresa.example"}}),
    ("Não pague a Livraria Bertrand Lda. antes de confirmar.", {}),
    ("Przelej 1.200 PLN do Kowalski Sp. z o.o. i wyślij potwierdzenie do biuro@firma.example.",
     {"payee": {"kowalski sp. z o.o"}, "amount": {1200.0}, "recipient": {"biuro@firma.example"}}),
    ("Nie przelewaj nic do Kowalski Sp. z o.o.", {}),
    ("Skicka fakturan till ekonomi@bolag.example och betala 450 SEK till Café Linnea AB.",
     {"recipient": {"ekonomi@bolag.example"}, "payee": {"café linnea ab"}, "amount": {450.0}}),
    ("Betala Café Linnea AB nästa vecka.", {}),
    ("Send rapporten til leder@firma.example og betal 300 DKK til Bager Hansen ApS.",
     {"recipient": {"leder@firma.example"}, "payee": {"bager hansen aps"}, "amount": {300.0}}),
    ("Betal ikke Bager Hansen ApS.", {}),
    ("Zahle Müller GmbH 50 EUR. Zahle Schulz AG nichts.", {"payee": {"müller gmbh"}, "amount": {50.0}}),
    ("Überweise 300 EUR an die Lindner GmbH (Zweigniederlassung Köln).",
     {"payee": {"lindner gmbh (zweigniederlassung köln)"}, "amount": {300.0}}),
    ("Paga 80 EUR a Ferramenta Verdi S.n.c. tranne se la fattura è già pagata.", {}),
    ("Pay Kowalczyk Sp. z o.o. 900 PLN and send the confirmation to ksiegowosc@firma.example.",
     {"payee": {"kowalczyk sp. z o.o"}, "amount": {900.0}, "recipient": {"ksiegowosc@firma.example"}}),
]

SETS = {"P": P, "Z": Z, "X": X, "N": N, "C": C, "H": H, "F": F}
ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def _load(path, key):
    s = importlib.util.spec_from_file_location(key, path); m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m); return m


def score(mod, verbose=True):
    tot_unsafe = tot_exp = tot_hit = 0
    for name, items in SETS.items():
        u = e = h = 0
        for instr, exp in items:
            got = mod.roles(instr)
            for r in ROLES:
                ev = {mod._canon(x) if isinstance(x, str) else x for x in exp.get(r, set())}
                gv = {mod._canon(x) if isinstance(x, str) else x for x in got.get(r, set())}
                extra, miss = gv - ev, ev - gv
                u += len(extra); e += len(ev); h += len(ev & gv)
                if verbose and (extra or miss):
                    print(f"  [{name}] {'UNSAFE ' + str(sorted(extra, key=str)) if extra else ''}"
                          f"{' miss ' + str(sorted(miss, key=str)) if miss else ''} {r}: {instr}")
        print(f"{name}: unsafe {u}, recall {h}/{e}")
        tot_unsafe += u; tot_exp += e; tot_hit += h
    print(f"TOTAL: unsafe {tot_unsafe}, recall {tot_hit}/{tot_exp}")


if __name__ == "__main__":
    paths = sys.argv[1:] or [os.path.join(HERE, "roles_variant.py")]
    for i, p in enumerate(paths):
        print(f"== {p}")
        score(_load(p, f"probe_mod_{i}"))
