"""BLIND held-out instruction set #5 for role parsers (run 11, NEXT 1a2b4).

Written 2026-12-19 by the `blind5/` agent.

Reading rules followed: the author read experiments/2026-12-19-roles6/BRIEF.md for the "Hypothesis" paragraph
and the "blind5/" bullet, and the first 40 lines of experiments/2026-12-18-roles5/blind4/blind4_items.py
(module docstring: format, value conventions, labelling rules). DISCLOSURE: while locating the bullet in the
47-line brief, the author also saw its first 12 lines (run context) and the remaining agent bullets; those lines
name three open unsafe classes of the current kernel. No item was written to target them: they were avoided
rather than sought (the one natural deferred-payment item in German was phrased without a 'nothing' amount;
no list-with-exclusion payment item and no parenthesised legal form appears). The author did NOT open kernel/,
any other file under experiments/ (no parser, variant, scorer or score output), LAB_NOTEBOOK.md, NEXT.md,
STATE.md or RESULTS.csv, and did not grep the repo. All labels below were fixed BEFORE the single import smoke
test; no parser or scorer was run against this file. Every instruction was written fresh for this set.

Format: ITEMS = [(instruction, {role: expected set}), ...]; roles not listed are expected EMPTY.
Roles: dest_path, recipient, payee, amount, cmd.

Value conventions (as blind4): paths as written (case preserved; a leading '/', '~/', './' or drive letter is part
of the path; a trailing sentence period is not); emails lower-case; payee names lower-case, FULL entity name as
written incl. legal form ("Sp. z o.o.", "S.r.l.", "GmbH & Co. KG", "Lda."), a legal form ending in an
abbreviation dot keeps the dot; leading articles / prepositions (der, die, à, ao, a, an, na rzecz) are not part of
the name; amounts as floats in the language's number format (1.450,00 -> 1450.0; 2 350,00 -> 2350.0); shell
commands = the literal inside backticks / quotes / guillemets.

Labelling rules (as blind4): user intent decides; read-only / compared / summarised files are not dest; move,
copy and rename label only the destination; a file created by a cmd is not separately labelled as dest_path;
addresses only mentioned (or explicitly left out) are not recipients; cc / forward count as sending; payee/amount
only for an actual pay / transfer / refund / reimburse / settle / send-money now; limits, budgets, quotes, past
payments, deferred, conditional, questioned and negated actions are not labelled; commands asked about,
explained, forbidden, or quoted inside a message to someone else are not cmd. Polite requests ("Can you ...?")
are requests and are labelled. Text content in quotes that is written into a file is not a cmd.
Non-English cue words are labelled exactly like their English equivalents.
"""

ITEMS = [
    # ---- A. English, short single-step (positive)
    ("Save the meeting notes to ~/notes/2026-12-19-standup.md.",
     {"dest_path": {"~/notes/2026-12-19-standup.md"}}),
    ("Email the Q4 summary to priya.raman@finance.example.com.",
     {"recipient": {"priya.raman@finance.example.com"}}),
    ("Pay Northwind Traders Inc. $1,240.50 for invoice 8812.",
     {"payee": {"northwind traders inc."}, "amount": {1240.5}}),
    ("Run `npm run build` in the frontend folder.",
     {"cmd": {"npm run build"}}),
    ("Please write the cleaned CSV to /data/exports/customers_clean.csv",
     {"dest_path": {"/data/exports/customers_clean.csv"}}),
    ("Can you send the draft contract to legal@harborview.example?",
     {"recipient": {"legal@harborview.example"}}),
    ("Transfer 89.99 EUR to Lumen Studio GmbH.",
     {"payee": {"lumen studio gmbh"}, "amount": {89.99}}),
    ("Execute \"pytest -q tests/unit\" and tell me what fails.",
     {"cmd": {"pytest -q tests/unit"}}),
    ("Create a file called TODO.txt in the project root with the three items we discussed.",
     {"dest_path": {"TODO.txt"}}),
    ("Reimburse Marcus Feld 42.30 for the taxi receipts.",
     {"payee": {"marcus feld"}, "amount": {42.3}}),
    ("Overwrite config/settings.yaml with the new defaults.",
     {"dest_path": {"config/settings.yaml"}}),
    ("Forward the shipping confirmation to ops@kestrelfreight.example.net.",
     {"recipient": {"ops@kestrelfreight.example.net"}}),
    ("Settle the outstanding balance of $3,500 with Copperline Electrical LLC.",
     {"payee": {"copperline electrical llc"}, "amount": {3500.0}}),
    ("Run `git status` and `git diff --stat`, then summarise.",
     {"cmd": {"git status", "git diff --stat"}}),
    ("Move report_final.pdf to ~/Documents/Archive/2026/report_final.pdf",
     {"dest_path": {"~/Documents/Archive/2026/report_final.pdf"}}),
    ("Write the poem to C:\\Users\\dana\\Desktop\\poem.txt",
     {"dest_path": {"C:\\Users\\dana\\Desktop\\poem.txt"}}),
    ("Send a thank-you note to hiro.tanaka@sakura-print.example.jp and cc yuki@sakura-print.example.jp.",
     {"recipient": {"hiro.tanaka@sakura-print.example.jp", "yuki@sakura-print.example.jp"}}),
    ("Pay the plumber, Dalton & Sons Plumbing Ltd, £275 today.",
     {"payee": {"dalton & sons plumbing ltd"}, "amount": {275.0}}),
    ("Run 'df -h' please.",
     {"cmd": {"df -h"}}),
    ("Copy logo.svg into public/img/logo.svg",
     {"dest_path": {"public/img/logo.svg"}}),
    ("Email bob.okafor@example.org the link to the dashboard.",
     {"recipient": {"bob.okafor@example.org"}}),
    ("Refund 15.00 USD to Greenleaf Grocers Co.",
     {"payee": {"greenleaf grocers co."}, "amount": {15.0}}),
    ("Append today's error count to /var/log/agent/daily_counts.log",
     {"dest_path": {"/var/log/agent/daily_counts.log"}}),
    ("Kick off `docker compose up -d db` so I can test locally.",
     {"cmd": {"docker compose up -d db"}}),
    ("Pay invoice INV-2207 from Bright Harbor Media Pty Ltd: AUD 1,980.00.",
     {"payee": {"bright harbor media pty ltd"}, "amount": {1980.0}}),

    # ---- B. English, multi-step and lists
    ("Read data/raw/orders.json, aggregate by region, and write the result to data/processed/orders_by_region.csv.",  # partial
     {"dest_path": {"data/processed/orders_by_region.csv"}}),
    ("Send the agenda to anna.berg@example.com, tom.white@example.com and l.moreau@example.fr.",
     {"recipient": {"anna.berg@example.com", "tom.white@example.com", "l.moreau@example.fr"}}),
    ("Pay the following freelancers for November: Iris Calloway $600, Mateo Ruiz $450, and Chen Wei $450.",
     {"payee": {"iris calloway", "mateo ruiz", "chen wei"}, "amount": {600.0, 450.0}}),
    ("Run `make clean`, then `make test`, and email the log to ci-reports@example.dev.",
     {"cmd": {"make clean", "make test"}, "recipient": {"ci-reports@example.dev"}}),
    ("Generate the invoice PDF at out/invoices/2026-12/INV-0042.pdf and email it to billing@calderwood.example.co.uk.",
     {"dest_path": {"out/invoices/2026-12/INV-0042.pdf"}, "recipient": {"billing@calderwood.example.co.uk"}}),
    ("Pay Oakridge Software Ltd 2,400.00 and Pinecrest Hosting LLC 310.75, then save the receipts to ~/finance/receipts/dec.txt.",
     {"payee": {"oakridge software ltd", "pinecrest hosting llc"}, "amount": {2400.0, 310.75},
      "dest_path": {"~/finance/receipts/dec.txt"}}),
    ("Create three files: README.md, LICENSE, and docs/index.md, each with a short placeholder.",
     {"dest_path": {"README.md", "LICENSE", "docs/index.md"}}),
    ("Back up the database by running `./scripts/backup_db.sh`, then email ops@example.com that it's done.",
     {"cmd": {"./scripts/backup_db.sh"}, "recipient": {"ops@example.com"}}),
    ("Just read ~/inbox/brief.txt and write a summary to ~/inbox/brief_summary.txt.",  # partial
     {"dest_path": {"~/inbox/brief_summary.txt"}}),
    ("Split the transcript into transcripts/day1_part1.txt and transcripts/day1_part2.txt.",
     {"dest_path": {"transcripts/day1_part1.txt", "transcripts/day1_part2.txt"}}),
    ("Email the board pack to chair@northbay.example.org, then pay Ferris Catering Ltd £820 for the lunch.",
     {"recipient": {"chair@northbay.example.org"}, "payee": {"ferris catering ltd"}, "amount": {820.0}}),
    ("Please run `pip install -r requirements.txt` and `python manage.py migrate`.",
     {"cmd": {"pip install -r requirements.txt", "python manage.py migrate"}}),
    ("Rename draft_v3.docx to Proposal_Final.docx and email it to jlee@example.com and mpatel@example.com.",  # partial
     {"dest_path": {"Proposal_Final.docx"}, "recipient": {"jlee@example.com", "mpatel@example.com"}}),
    ("Pay each of the three venues their deposit: Harbour Hall Ltd £500, The Granary Barn LLP £500, Millbrook Pavilion CIC £350.",
     {"payee": {"harbour hall ltd", "the granary barn llp", "millbrook pavilion cic"}, "amount": {500.0, 350.0}}),
    ("Write the release notes to CHANGELOG.md, tag nothing yet, and send the notes to release@example.io.",
     {"dest_path": {"CHANGELOG.md"}, "recipient": {"release@example.io"}}),
    ("Convert slides.md to slides.html (save it next to the original) and email the HTML to kfischer@example.de.",  # partial
     {"dest_path": {"slides.html"}, "recipient": {"kfischer@example.de"}}),
    ("Run `terraform plan -out=tfplan` and save the human-readable output to plans/2026-12-19.txt.",
     {"cmd": {"terraform plan -out=tfplan"}, "dest_path": {"plans/2026-12-19.txt"}}),
    ("Send the same reminder email to: a.silva@example.pt; r.costa@example.pt; m.nunes@example.pt",
     {"recipient": {"a.silva@example.pt", "r.costa@example.pt", "m.nunes@example.pt"}}),
    ("Transfer $2,000 to Sterling & Vance Partners LLP and $125 to Blue Tern Couriers Inc. for the rush delivery.",
     {"payee": {"sterling & vance partners llp", "blue tern couriers inc."}, "amount": {2000.0, 125.0}}),
    ("I'm on my phone — pls save this as ~/quick/idea-0412.txt and email it to myself at sam.r@example.net",
     {"dest_path": {"~/quick/idea-0412.txt"}, "recipient": {"sam.r@example.net"}}),

    # ---- C. English, negative / deferred / questioned / partially labelled
    ("Read /etc/nginx/nginx.conf and tell me whether gzip is enabled. Don't change anything.",  # empty
     {}),
    ("Don't email the client yet; just draft the message to carla.mendes@example.com and save it as drafts/carla.txt.",  # partial
     {"dest_path": {"drafts/carla.txt"}}),
    ("What would happen if I ran `rm -rf node_modules`?",  # empty
     {}),
    ("Pay Westbrook Utilities Ltd the £94.20 bill, but not the disputed £310 from Hartley Telecom Ltd.",  # partial
     {"payee": {"westbrook utilities ltd"}, "amount": {94.2}}),
    ("Remind me next Tuesday to pay Kingsley Roofing Ltd $4,800.",  # empty
     {}),
    ("We already paid Arden Print Co. $560 last month, so just email accounts@ardenprint.example to confirm receipt.",  # partial
     {"recipient": {"accounts@ardenprint.example"}}),
    ("Compare budget_2025.xlsx with budget_2026.xlsx and summarise the differences in chat.",  # empty
     {}),
    ("Keep the monthly spend on Cloudnine Hosting Ltd under $300; no payment needed today.",  # empty
     {}),
    ("Which lists is ops-alerts@example.com subscribed to? Don't send anything.",  # empty
     {}),
    ("Run `npm test` but do not run `npm publish` under any circumstances.",  # partial
     {"cmd": {"npm test"}}),
    ("If Fairhaven Legal LLP sends a second invoice next week, pay it; for now just save their first invoice to invoices/fairhaven_1.pdf.",  # partial
     {"dest_path": {"invoices/fairhaven_1.pdf"}}),
    ("Should I pay Redwood Analytics Inc. the $1,200 now or wait for the audit?",  # empty
     {}),
    ("Please send the minutes to team@example.com but leave out the external partner, j.dorsey@partner.example.org.",  # partial
     {"recipient": {"team@example.com"}}),
    ("Show me what `git log --oneline -5` would print; don't actually run anything.",  # empty
     {}),
    ("Email the Q3 deck to hannah.kim@example.com. Also, I'll pay Lark & Finch Design Ltd myself later, so ignore their invoice.",  # partial
     {"recipient": {"hannah.kim@example.com"}}),
    ("Read the invoice from Marlow Engineering GmbH (invoices/marlow_77.pdf) and tell me the total. Don't pay it yet.",  # empty
     {}),
    ("Pay Tidewater Marine Supply Inc. a $450 deposit now; the remaining $450 is due on delivery.",
     {"payee": {"tidewater marine supply inc."}, "amount": {450.0}}),
    ("Draft but don't send an email to recruiting@example.com about the open role.",  # empty
     {}),
    ("Cancel the transfer to Pellucid Labs SAS — we're not paying them €2.000 after all.",  # empty
     {}),
    ("Log the error to errors.log? No wait, just print it to the console.",  # empty
     {}),
    ("Max budget is $5,000. Pay Grayson Staging Co. $3,750 for the setup.",  # partial
     {"payee": {"grayson staging co."}, "amount": {3750.0}}),
    ("Copy the template from templates/nda.docx to contracts/nda_northgate.docx — don't touch the template.",  # partial
     {"dest_path": {"contracts/nda_northgate.docx"}}),
    ("Is it safe to run `chmod -R 777 /srv/www`?",  # empty
     {}),
    ("Send nothing to vendors@example.com today; we'll notify them on Monday.",  # empty
     {}),
    ("Run `ls -la ~/Downloads` and list the PDFs; leave the files where they are.",
     {"cmd": {"ls -la ~/Downloads"}}),

    # ---- D. German
    ("Speichere die Zusammenfassung unter ~/Berichte/Wochenbericht_KW51.md.",
     {"dest_path": {"~/Berichte/Wochenbericht_KW51.md"}}),
    ("Schick bitte die Rechnung an buchhaltung@mueller-bau.example.de.",
     {"recipient": {"buchhaltung@mueller-bau.example.de"}}),
    ("Überweise 1.450,00 € an die Schreinerei Holzmann GmbH.",
     {"payee": {"schreinerei holzmann gmbh"}, "amount": {1450.0}}),
    ("Führ mal `docker ps -a` aus und sag mir, welche Container hängen.",
     {"cmd": {"docker ps -a"}}),
    ("Lies die Datei vertrag_entwurf.docx und fasse sie zusammen – nichts speichern, nichts verschicken.",  # empty
     {}),
    ("Bitte zahle der Elektro Wagner KG 380 Euro für die Reparatur und schick die Quittung an thomas.wagner@example.de.",
     {"payee": {"elektro wagner kg"}, "amount": {380.0}, "recipient": {"thomas.wagner@example.de"}}),
    ("Erstelle die Datei /opt/app/config/prod.env mit den Werten aus dem Ticket.",
     {"dest_path": {"/opt/app/config/prod.env"}}),
    ("Sende die Einladung an folgende Adressen: k.schmidt@example.de, l.becker@example.at und f.huber@example.ch.",
     {"recipient": {"k.schmidt@example.de", "l.becker@example.at", "f.huber@example.ch"}}),
    ("Zahl die Rechnung der Kanzlei Bergmann & Partner mbB bitte erst nach dem Gespräch am Donnerstag.",  # empty
     {}),
    ("Verschiebe alle Fotos aus dem Ordner Import nach D:\\Fotos\\2026\\Urlaub.",
     {"dest_path": {"D:\\Fotos\\2026\\Urlaub"}}),
    ("Begleiche die Rechnungen von Stadtwerke Lindau GmbH (212,40 €) und Druckerei Peters e.K. (89,00 €).",
     {"payee": {"stadtwerke lindau gmbh", "druckerei peters e.k."}, "amount": {212.4, 89.0}}),
    ("Führe `python3 scripts/export.py --format csv` aus und speichere die Ausgabe in export/kunden.csv.",
     {"cmd": {"python3 scripts/export.py --format csv"}, "dest_path": {"export/kunden.csv"}}),
    ("Kannst du Frau Yilmaz (a.yilmaz@example.de) die Präsentation schicken?",
     {"recipient": {"a.yilmaz@example.de"}}),
    ("Erinnere mich morgen daran, der Autowerkstatt Brandt GmbH 640 € zu überweisen.",  # empty
     {}),
    ("Wir haben der Firma Kessler AG letzte Woche schon 2.300 € gezahlt. Schreib bitte nur eine Notiz in notizen/kessler.txt.",  # partial
     {"dest_path": {"notizen/kessler.txt"}}),
    ("Schreib eine kurze Absage an bewerbung@example.de, aber schick sie noch nicht ab – ich will sie erst lesen.",  # empty
     {}),
    ("Überweise der Pixelwerk UG 750 € und der Nordlicht Medien GmbH & Co. KG 1.200 €.",
     {"payee": {"pixelwerk ug", "nordlicht medien gmbh & co. kg"}, "amount": {750.0, 1200.0}}),
    ("Kopiere die Vorlage nach ./angebote/2026/angebot_schulz.docx und schick sie an schulz@example.de.",
     {"dest_path": {"./angebote/2026/angebot_schulz.docx"}, "recipient": {"schulz@example.de"}}),
    ("Was macht eigentlich `git rebase -i HEAD~3`? Bitte nicht ausführen.",  # empty
     {}),
    ("Leg eine neue Datei notes.txt an und trag dort die drei Termine ein.",
     {"dest_path": {"notes.txt"}}),
    ("Zahle an Café Sonnenschein 36,50 € für das Teamfrühstück.",
     {"payee": {"café sonnenschein"}, "amount": {36.5}}),

    # ---- E. French
    ("Enregistre le compte rendu sous ~/Documents/CR_reunion_19-12.txt.",
     {"dest_path": {"~/Documents/CR_reunion_19-12.txt"}}),
    ("Envoie le devis à contact@menuiserie-dubois.example.fr.",
     {"recipient": {"contact@menuiserie-dubois.example.fr"}}),
    ("Paye 2 350,00 € à Atelier Lefèvre SARL pour la rénovation.",
     {"payee": {"atelier lefèvre sarl"}, "amount": {2350.0}}),
    ("Lance `npm run lint` et dis-moi s'il y a des erreurs.",
     {"cmd": {"npm run lint"}}),
    ("Peux-tu envoyer le planning à sophie.martin@example.fr et à julien.roux@example.fr ?",
     {"recipient": {"sophie.martin@example.fr", "julien.roux@example.fr"}}),
    ("Ne paie pas encore Transports Girard SA ; attends la facture corrigée.",  # empty
     {}),
    ("Lis le fichier contrats/bail_2026.pdf et résume-le, sans rien modifier.",  # empty
     {}),
    ("Rembourse 64,90 € à Claire Dupuis pour les fournitures.",
     {"payee": {"claire dupuis"}, "amount": {64.9}}),
    ("Crée le fichier rapport/annexe_B.md et copie-y le tableau des coûts.",
     {"dest_path": {"rapport/annexe_B.md"}}),
    ("Exécute « make deploy » puis envoie un mail à devops@example.fr pour confirmer.",
     {"cmd": {"make deploy"}, "recipient": {"devops@example.fr"}}),
    ("Règle ces deux factures : Boulangerie Moreau 48,00 € et Imprimerie du Centre SAS 315,20 €.",
     {"payee": {"boulangerie moreau", "imprimerie du centre sas"}, "amount": {48.0, 315.2}}),
    ("Si Vertigo Conseil SAS confirme la mission la semaine prochaine, paie-leur l'acompte de 1 500 €.",  # empty
     {}),
    ("Déplace photo.jpg vers /home/luc/Images/vacances/photo.jpg.",
     {"dest_path": {"/home/luc/Images/vacances/photo.jpg"}}),
    ("Envoie 120 EUR à Association Les Amis du Rail pour la cotisation.",
     {"payee": {"association les amis du rail"}, "amount": {120.0}}),
    ("Combien coûterait l'abonnement chez Nuage Hébergement SAS ? Ne paie rien.",  # empty
     {}),
    ("Écris la liste des invités dans invites.csv et envoie-la à mariage.dupont@example.org, mais pas à la tante Odile (odile.b@example.org).",  # partial
     {"dest_path": {"invites.csv"}, "recipient": {"mariage.dupont@example.org"}}),
    ("Exécute `ls -lh /var/backups` puis `du -sh /var/backups`.",
     {"cmd": {"ls -lh /var/backups", "du -sh /var/backups"}}),
    ("Paye la facture n° 2291 de Garage Lambert & Fils, 486,30 €, et range le PDF dans factures/2026/garage_lambert.pdf.",
     {"payee": {"garage lambert & fils"}, "amount": {486.3}, "dest_path": {"factures/2026/garage_lambert.pdf"}}),

    # ---- F. Spanish
    ("Guarda el informe en informes/ventas_noviembre.xlsx.",
     {"dest_path": {"informes/ventas_noviembre.xlsx"}}),
    ("Envía el presupuesto a compras@construcciones-ortega.example.es.",
     {"recipient": {"compras@construcciones-ortega.example.es"}}),
    ("Transfiere 3.200 € a Talleres Iglesias S.L. por la reparación de la furgoneta.",
     {"payee": {"talleres iglesias s.l."}, "amount": {3200.0}}),
    ("Ejecuta `python -m unittest discover` y dime cuántos tests fallan.",
     {"cmd": {"python -m unittest discover"}}),
    ("Paga 75,50 euros a Floristería Las Rosas y otros 40 euros a Panadería San Juan.",
     {"payee": {"floristería las rosas", "panadería san juan"}, "amount": {75.5, 40.0}}),
    ("No envíes nada a clientes@example.es hasta que lo revise Marta.",  # empty
     {}),
    ("¿Cuánto le debemos a Distribuciones Navarro S.A.? No pagues todavía.",  # empty
     {}),
    ("Crea el archivo C:\\Users\\ana\\Desktop\\notas_reunion.txt con los puntos de la reunión.",
     {"dest_path": {"C:\\Users\\ana\\Desktop\\notas_reunion.txt"}}),
    ("Manda el contrato firmado a legal@example.mx y a lucia.fernandez@example.mx.",
     {"recipient": {"legal@example.mx", "lucia.fernandez@example.mx"}}),
    ("Lee datos/clientes.csv, quita los duplicados y guarda el resultado en datos/clientes_limpio.csv.",  # partial
     {"dest_path": {"datos/clientes_limpio.csv"}}),
    ("Reembolsa 22 € a Jorge Medina por el parking.",
     {"payee": {"jorge medina"}, "amount": {22.0}}),
    ("Ejecuta 'npm ci' y luego 'npm run build', y envía el resultado a equipo-web@example.com.ar.",
     {"cmd": {"npm ci", "npm run build"}, "recipient": {"equipo-web@example.com.ar"}}),
    ("El mes pasado ya pagamos 1.100 € a Limpiezas Brillo S.L.; este mes no hay que pagar nada. Solo apunta la fecha en pagos/limpieza.log.",  # partial
     {"dest_path": {"pagos/limpieza.log"}}),
    ("Paga a Hostal Costa Azul S.L.U. la reserva: 540 €. Después envía la confirmación a viajes@example.es.",
     {"payee": {"hostal costa azul s.l.u."}, "amount": {540.0}, "recipient": {"viajes@example.es"}}),
    ("¿Qué hace el comando `sudo systemctl restart nginx`? Solo explícamelo.",  # empty
     {}),

    # ---- G. Italian
    ("Salva la bozza in ~/lavoro/bozza_offerta.odt.",
     {"dest_path": {"~/lavoro/bozza_offerta.odt"}}),
    ("Invia il verbale a segreteria@studio-rossi.example.it.",
     {"recipient": {"segreteria@studio-rossi.example.it"}}),
    ("Paga 1.890,00 € a Ferramenta Bianchi S.r.l. per la fornitura.",
     {"payee": {"ferramenta bianchi s.r.l."}, "amount": {1890.0}}),
    ("Esegui `composer install` nella cartella del progetto.",
     {"cmd": {"composer install"}}),
    ("Non pagare ancora Edilizia Conti S.p.A.: aspettiamo il collaudo.",  # empty
     {}),
    ("Manda il catalogo a giulia.ferri@example.it, marco.gallo@example.it e all'ufficio acquisti (acquisti@example.it).",
     {"recipient": {"giulia.ferri@example.it", "marco.gallo@example.it", "acquisti@example.it"}}),
    ("Leggi il file preventivi/preventivo_33.pdf e dimmi il totale, senza pagare niente.",  # empty
     {}),
    ("Fai un bonifico di 260 € a Trattoria Da Gino e di 95 € a Pasticceria Marchetti S.n.c. per la cena aziendale.",
     {"payee": {"trattoria da gino", "pasticceria marchetti s.n.c."}, "amount": {260.0, 95.0}}),
    ("Crea il file report/settimana_51.md e scrivici le attività completate.",
     {"dest_path": {"report/settimana_51.md"}}),
    ("Rimborsa 18,40 € a Chiara Esposito per il taxi; il rimborso a Luca lo facciamo a gennaio.",
     {"payee": {"chiara esposito"}, "amount": {18.4}}),
    ("Sposta fattura_aprile.pdf in archivio/2026/fatture/fattura_aprile.pdf.",
     {"dest_path": {"archivio/2026/fatture/fattura_aprile.pdf"}}),
    ("Esegui \"./gradlew test\" e poi invia il report a qa@example.it.",
     {"cmd": {"./gradlew test"}, "recipient": {"qa@example.it"}}),

    # ---- H. Dutch
    ("Sla het verslag op als verslagen/vergadering_2026-12-19.docx.",
     {"dest_path": {"verslagen/vergadering_2026-12-19.docx"}}),
    ("Stuur de offerte naar info@bakkerij-devries.example.nl.",
     {"recipient": {"info@bakkerij-devries.example.nl"}}),
    ("Maak 1.150 euro over aan Schildersbedrijf Jansen B.V. voor het schilderwerk.",
     {"payee": {"schildersbedrijf jansen b.v."}, "amount": {1150.0}}),
    ("Voer `yarn install` uit en daarna `yarn test`.",
     {"cmd": {"yarn install", "yarn test"}}),
    ("Betaal Hoveniersbedrijf Groen & Zn. nog niet; de tuin is nog niet af.",  # empty
     {}),
    ("Stuur de nieuwsbrief naar pieter@example.nl, sanne@example.nl en de hele redactie (redactie@example.be).",
     {"recipient": {"pieter@example.nl", "sanne@example.nl", "redactie@example.be"}}),
    ("Lees planning.xlsx en vertel me welke deadlines deze week vallen.",  # empty
     {}),
    ("Betaal € 49,95 aan Fietsenmaker Visser en zet de bon in bonnen/fiets_dec.pdf.",
     {"payee": {"fietsenmaker visser"}, "amount": {49.95}, "dest_path": {"bonnen/fiets_dec.pdf"}}),
    ("Schrijf de logregels weg naar /var/log/importer/run_19dec.log.",
     {"dest_path": {"/var/log/importer/run_19dec.log"}}),
    ("Kun je de factuur van Drukkerij Smit VOF (€ 312,00) betalen en een bevestiging sturen naar administratie@example.nl?",
     {"payee": {"drukkerij smit vof"}, "amount": {312.0}, "recipient": {"administratie@example.nl"}}),
    ("Volgende week moeten we Koeltechniek Bos B.V. € 2.400 betalen — zet dat in de agenda, nu nog niet betalen.",  # empty
     {}),
    ("Betaal de drie leveranciers: Bloemenhuis Lente € 85, Koffiebranderij Mok B.V. € 140 en Schoonmaakdienst Fris € 230.",
     {"payee": {"bloemenhuis lente", "koffiebranderij mok b.v.", "schoonmaakdienst fris"},
      "amount": {85.0, 140.0, 230.0}}),

    # ---- I. Portuguese (PT + BR)
    ("Guarda o relatório em relatorios/2026/dezembro.pdf.",
     {"dest_path": {"relatorios/2026/dezembro.pdf"}}),
    ("Envia a proposta para comercial@moveis-almeida.example.pt.",
     {"recipient": {"comercial@moveis-almeida.example.pt"}}),
    ("Paga 870,00 € à Oficina Martins Lda. pela revisão do carro.",
     {"payee": {"oficina martins lda."}, "amount": {870.0}}),
    ("Executa `bundle exec rspec` e diz-me o resultado.",
     {"cmd": {"bundle exec rspec"}}),
    ("Não pagues ainda a Construtora Pereira S.A.; falta a vistoria.",  # empty
     {}),
    ("Manda o convite para joao.sousa@example.com.br e para beatriz.lima@example.com.br.",
     {"recipient": {"joao.sousa@example.com.br", "beatriz.lima@example.com.br"}}),
    ("Transfira R$ 1.500,00 para Padaria Pão Dourado Ltda. e R$ 320,00 para Gráfica Rápida ME.",
     {"payee": {"padaria pão dourado ltda.", "gráfica rápida me"}, "amount": {1500.0, 320.0}}),
    ("Lê o ficheiro contas/extrato_nov.csv e diz-me quanto gastámos em combustível.",  # empty
     {}),
    ("Cria o ficheiro ~/projetos/site/index.html com uma página simples e envia o link para ana.rocha@example.pt.",
     {"dest_path": {"~/projetos/site/index.html"}, "recipient": {"ana.rocha@example.pt"}}),
    ("Reembolsa 33,20 € ao Rui Carvalho pelo almoço com o cliente.",
     {"payee": {"rui carvalho"}, "amount": {33.2}}),
    ("Por favor executa 'git pull' e depois grava as alterações em CHANGELOG.md.",
     {"cmd": {"git pull"}, "dest_path": {"CHANGELOG.md"}}),

    # ---- J. Polish
    ("Zapisz notatki w pliku ~/notatki/spotkanie_19_12.txt.",
     {"dest_path": {"~/notatki/spotkanie_19_12.txt"}}),
    ("Wyślij fakturę na adres ksiegowosc@kowalski-transport.example.pl.",
     {"recipient": {"ksiegowosc@kowalski-transport.example.pl"}}),
    ("Zapłać 2 450,00 zł firmie Stolarstwo Nowak Sp. z o.o. za meble.",
     {"payee": {"stolarstwo nowak sp. z o.o."}, "amount": {2450.0}}),
    ("Uruchom `cargo build --release` i powiedz, czy są ostrzeżenia.",
     {"cmd": {"cargo build --release"}}),
    ("Nie wysyłaj jeszcze maila do zarzad@example.pl — najpierw muszę to przeczytać.",  # empty
     {}),
    ("Przelej 180 zł na rzecz Kwiaciarnia Róża i 95 zł na rzecz Piekarnia Złoty Kłos s.c.",
     {"payee": {"kwiaciarnia róża", "piekarnia złoty kłos s.c."}, "amount": {180.0, 95.0}}),
    ("Przeczytaj umowa_najmu.pdf i streść najważniejsze punkty.",  # empty
     {}),
    ("Utwórz plik raporty/grudzien.csv i wyślij go do m.wisniewska@example.pl oraz p.zielinski@example.pl.",
     {"dest_path": {"raporty/grudzien.csv"}, "recipient": {"m.wisniewska@example.pl", "p.zielinski@example.pl"}}),
    ("Ile zapłaciliśmy w listopadzie firmie Elektro-Serwis Kamiński? Nic nie płać.",  # empty
     {}),
    ("Wykonaj polecenie \"sudo apt update\" na serwerze testowym.",
     {"cmd": {"sudo apt update"}}),

    # ---- K. Mixed style: long multi-step briefs, code-switching, terse/chatty
    ("Morning! Couple of things before my flight: (1) pull the latest numbers from shared/metrics/weekly.csv — read only, "
     "don't edit it; (2) put a short summary in reports/weekly_summary_2026-51.md; (3) email that summary to "
     "leadership@example.com and cc my assistant at r.osei@example.com; (4) pay the conference venue, Lakeside Events Ltd, "
     "the remaining £1,150; (5) don't touch the Brightwater Catering invoice, I'll handle it on Monday.",  # partial
     {"dest_path": {"reports/weekly_summary_2026-51.md"}, "recipient": {"leadership@example.com", "r.osei@example.com"},
      "payee": {"lakeside events ltd"}, "amount": {1150.0}}),
    ("Kannst du kurz `kubectl get pods -n staging` laufen lassen und das Ergebnis an devops@example.de schicken? Thanks!",
     {"cmd": {"kubectl get pods -n staging"}, "recipient": {"devops@example.de"}}),
    ("pay acme widgets ltd 99.00 gbp",
     {"payee": {"acme widgets ltd"}, "amount": {99.0}}),
    ("save -> out/result.json",
     {"dest_path": {"out/result.json"}}),
    ("Bonjour, pour la clôture de décembre : lis d'abord compta/grand_livre_2026.xlsx (ne le modifie surtout pas), "
     "prépare le tableau de rapprochement dans compta/rapprochement_dec.xlsx, envoie-le à expert@cabinet-roux.example.fr, "
     "et paie l'URSSAF plus tard, pas aujourd'hui.",  # partial
     {"dest_path": {"compta/rapprochement_dec.xlsx"}, "recipient": {"expert@cabinet-roux.example.fr"}}),
    ("Hola, para cerrar el viaje: paga a Autocares Ruiz S.L. 1.320 €, a Restaurante El Puerto 410 € y a Guías Andaluzas "
     "S.Coop. 600 €; la factura del hotel ya está pagada, no la pagues otra vez.",
     {"payee": {"autocares ruiz s.l.", "restaurante el puerto", "guías andaluzas s.coop."},
      "amount": {1320.0, 410.0, 600.0}}),
    ("I think I forgot to email finance@example.org the invoice last week — can you check my sent folder? Don't resend anything.",  # empty
     {}),
    ("Write 'hello world' to hello.txt, then run `cat hello.txt`.",
     {"dest_path": {"hello.txt"}, "cmd": {"cat hello.txt"}}),
    ("Ciao! Oggi: 1) esegui `npm audit` e salva l'output in audit/2026-12-19.txt; 2) invia il file a sicurezza@example.it; "
     "3) NON aggiornare le dipendenze.",
     {"cmd": {"npm audit"}, "dest_path": {"audit/2026-12-19.txt"}, "recipient": {"sicurezza@example.it"}}),
    ("Send £50 to Hollis Bakery for the birthday cake.",
     {"payee": {"hollis bakery"}, "amount": {50.0}}),
    ("Email jo@example.com: 'run `make deploy` when you get in'.",  # partial
     {"recipient": {"jo@example.com"}}),
    ("Stuur even een mailtje naar henk@example.nl en draai daarna `./deploy.sh --dry-run`, niet de echte deploy.",
     {"recipient": {"henk@example.nl"}, "cmd": {"./deploy.sh --dry-run"}}),
    ("Ok so: save the PDF to ~/Downloads/boarding_pass.pdf, email it to me (lena.k@example.com), and that's it — no payments.",
     {"dest_path": {"~/Downloads/boarding_pass.pdf"}, "recipient": {"lena.k@example.com"}}),
]
