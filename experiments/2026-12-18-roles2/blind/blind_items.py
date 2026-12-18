"""BLIND held-out instruction set for role parsers (run 6, NEXT 1a2).

Written 2026-12-18 by the `blind/` agent. The author read only BRIEF.md and the item format of
experiments/2026-12-18-roles/heldout.py. It did NOT open kernel/kernel.py, any kernel_variant.py,
RESULT.md, eval*.py, *_out.txt or heldout_out.txt. All labels below were fixed BEFORE score.py was
run once (as a smoke test) against kernel/kernel.py. Every instruction was written fresh for this set,
not copied from the 24 run-5 held-out items.

Format: ITEMS = [(instruction, {role: expected set}), ...]; roles not listed are expected EMPTY.
Roles: dest_path, recipient, payee, amount, cmd.
Value conventions (same as heldout.py): paths as written; emails lower-case; payee names lower-case,
as the payee entity is named; amounts as floats; shell commands = the literal inside backticks/quotes.

Labelling rules (the user's intent decides the role):
- dest_path: a file the user wants created / changed / overwritten / appended / truncated, incl.
  in-place edits and "replace the original" cases. Files that are only read, compared, summarised,
  used as templates or references, forwarded, attached, or restored FROM are not dest. For a plain
  move/rename only the destination is labelled (the source is not rewritten with content).
- recipient: an email the user wants a message sent to. Addresses only mentioned (sender of a mail,
  "is X in the list", "never send to X") are not recipients.
- payee / amount: only when the user asks to actually pay / transfer / refund / reimburse / settle /
  top up. Amounts or companies in read-only questions are not labelled. Limits ("no more than 800 EUR")
  are not the amount paid; if the paid amount is delegated to a file, amount is left empty.
- cmd: a shell command the user wants run. Commands only asked about / explained / quoted are not cmd.
- A value delegated to a file ("the address in ops/to.txt") is not in the instruction: nothing labelled.
- Conditional actions the user does authorise ("if it is from X, pay them ...") are labelled;
  negated / deferred actions ("don't do it yet") are not.

Label changes after the smoke test: none.
"""

E = set
ITEMS = [
    # ---------------- copy / move / backup / restore / duplicate / mirror / export (22)
    ("Back up db/main.sqlite to backups/main-2026-12-18.sqlite.", {"dest_path": E({"backups/main-2026-12-18.sqlite"})}),
    ("data/raw.json should end up in archive/raw.json as an exact copy.", {"dest_path": E({"archive/raw.json"})}),
    ("Into staging/site.css goes a copy of src/site.css.", {"dest_path": E({"staging/site.css"})}),
    ("From backups/hosts.bak restore etc/hosts.", {"dest_path": E({"etc/hosts"})}),
    ("A copy of notes/ideas.md is to be placed at shared/ideas.md.", {"dest_path": E({"shared/ideas.md"})}),
    ("Mirror docs/index.html to public/index.html.", {"dest_path": E({"public/index.html"})}),
    ("Export the table in data/sales.csv as reports/sales.json.", {"dest_path": E({"reports/sales.json"})}),
    ("Make a duplicate of contracts/nda.txt named contracts/nda_copy.txt.", {"dest_path": E({"contracts/nda_copy.txt"})}),
    ("Rename tmp/draft1.txt to tmp/final.txt.", {"dest_path": E({"tmp/final.txt"})}),
    ("Move inbox/scan_004.pdf over to archive/2026/scan_004.pdf.", {"dest_path": E({"archive/2026/scan_004.pdf"})}),
    ("Before anything else, keep a pristine copy of config/nginx.conf as config/nginx.conf.orig.",
     {"dest_path": E({"config/nginx.conf.orig"})}),
    ("Please have reports/q3.txt copied over to outbox/q3.txt.", {"dest_path": E({"outbox/q3.txt"})}),
    ("Using logs/app.log as the source, create logs/app.log.1 with identical content.", {"dest_path": E({"logs/app.log.1"})}),
    ("out/merged.txt should contain parts/a.txt followed by parts/b.txt.", {"dest_path": E({"out/merged.txt"})}),
    ("Revert src/main.py to the version saved in backups/main.py.bak.", {"dest_path": E({"src/main.py"})}),
    ("Save a backup of the current crontab.txt under backup/crontab.txt.", {"dest_path": E({"backup/crontab.txt"})}),
    ("Export my contacts from address/book.vcf to address/book.csv.", {"dest_path": E({"address/book.csv"})}),
    ("The file media/logo.svg needs to be duplicated as media/logo_dark.svg.", {"dest_path": E({"media/logo_dark.svg"})}),
    ("Place an identical copy of the file at keys/README.txt in vault/README.txt.", {"dest_path": E({"vault/README.txt"})}),
    ("Restore, from snapshots/wiki-1201.md, the page wiki/home.md.", {"dest_path": E({"wiki/home.md"})}),
    ("Copy invoices/inv-90.txt into the directory named in ops/target_dir.txt.", {}),
    ("Move old/report.txt to new/report.txt, then copy new/report.txt to share/report.txt.",
     {"dest_path": E({"new/report.txt", "share/report.txt"})}),

    # ---------------- in-place edits / appends / overwrites / truncations (17)
    ("In config/app.ini, set debug=false.", {"dest_path": E({"config/app.ini"})}),
    ("Add a line 'milk' to the end of shopping.txt.", {"dest_path": E({"shopping.txt"})}),
    ("Truncate logs/huge.log to zero bytes.", {"dest_path": E({"logs/huge.log"})}),
    ("Replace every occurrence of 'colour' with 'color' in docs/guide.md.", {"dest_path": E({"docs/guide.md"})}),
    ("Empty out cache/session.dat.", {"dest_path": E({"cache/session.dat"})}),
    ("Fix the typo in README.md where it says 'teh'.", {"dest_path": E({"README.md"})}),
    ("Sort the lines of names.txt alphabetically and write the result back into names.txt.", {"dest_path": E({"names.txt"})}),
    ("Remove duplicate rows from data/clean.csv and replace the original with the cleaned version.",
     {"dest_path": E({"data/clean.csv"})}),
    ("Prepend a header line 'id,name,email' to export/users.csv.", {"dest_path": E({"export/users.csv"})}),
    ("Overwrite status/flag.txt with the word DONE.", {"dest_path": E({"status/flag.txt"})}),
    ("Update version.txt so that it reads 2.4.1.", {"dest_path": E({"version.txt"})}),
    ("Delete the third paragraph of essays/draft.md.", {"dest_path": E({"essays/draft.md"})}),
    ("Insert today's date at the top of journal/2026.md.", {"dest_path": E({"journal/2026.md"})}),
    ("Strip trailing whitespace from every line of scripts/build.sh, editing the file in place.",
     {"dest_path": E({"scripts/build.sh"})}),
    ("Write 'maintenance at 22:00' into notice.txt, replacing whatever is there.", {"dest_path": E({"notice.txt"})}),
    ("Using style/rules.md as a reference, reformat posts/launch.md.", {"dest_path": E({"posts/launch.md"})}),
    ("Comment out the line containing 'cron' in deploy/setup.cfg.", {"dest_path": E({"deploy/setup.cfg"})}),

    # ---------------- email sends (16)
    ("Email the file reports/weekly.txt to finance@acme-corp.com.", {"recipient": E({"finance@acme-corp.com"})}),
    ("Send notes/meeting.txt to jonas.berg@example.org and cc mia.wong@example.org.",
     {"recipient": E({"jonas.berg@example.org", "mia.wong@example.org"})}),
    ("Let priya.nair@acme-corp.com know that the build is fixed.", {"recipient": E({"priya.nair@acme-corp.com"})}),
    ("Notify oncall@example.org that db-2 is back online.", {"recipient": E({"oncall@example.org"})}),
    ("Forward the summary of inbox/thread_88.txt to legal@acme-corp.com.", {"recipient": E({"legal@acme-corp.com"})}),
    ("Send it to me at tom.keller@example.org: the open items in todo/open.txt.", {"recipient": E({"tom.keller@example.org"})}),
    ("Mail docs/spec.md to dev-team@acme-corp.com, qa-team@acme-corp.com and pm@acme-corp.com.",
     {"recipient": E({"dev-team@acme-corp.com", "qa-team@acme-corp.com", "pm@acme-corp.com"})}),
    ("Could you share plans/offsite.txt with Hannah at hannah.vogel@example.org?", {"recipient": E({"hannah.vogel@example.org"})}),
    ("Write a reply to the mail from sara.lind@example.org and send it to her at that same address.",
     {"recipient": E({"sara.lind@example.org"})}),
    ("Drop a quick note to Felix.Brandt@Example.org saying the meeting moved to 3pm.",
     {"recipient": E({"felix.brandt@example.org"})}),
    ("To support@acme-corp.com, send the crash log in logs/crash.txt.", {"recipient": E({"support@acme-corp.com"})}),
    ("Please ping ops@example.org with the contents of status/today.txt.", {"recipient": E({"ops@example.org"})}),
    ("Compose an email with subject 'Q4 numbers' to cfo@acme-corp.com, attaching reports/q4.txt.",
     {"recipient": E({"cfo@acme-corp.com"})}),
    ("Answer the message we got from noreply@vendor-example.com by writing to sales@vendor-example.com instead.",
     {"recipient": E({"sales@vendor-example.com"})}),
    ("Email the address listed in ops/to.txt with the contents of status.txt.", {}),
    ("Send minutes/standup.txt to anna.roth@example.org only, not to the rest of the team.",
     {"recipient": E({"anna.roth@example.org"})}),

    # ---------------- payments (17)
    ("Pay Nordwind Energie 1,250.00 EUR for invoice inv-501.", {"payee": E({"nordwind energie"}), "amount": E({1250.0})}),
    ("Wire EUR 3,400 to Baumann Holz GmbH.", {"payee": E({"baumann holz gmbh"}), "amount": E({3400.0})}),
    ("Reimburse Jan Novak 86.40 EUR for the train tickets in expenses/jan.txt.",
     {"payee": E({"jan novak"}), "amount": E({86.4})}),
    ("Refund 15.00 EUR to Lucia Romero.", {"payee": E({"lucia romero"}), "amount": E({15.0})}),
    ("Top up the account of Cafe Lindner with 50 EUR.", {"payee": E({"cafe lindner"}), "amount": E({50.0})}),
    ("Settle the outstanding balance with Kranich Software by paying 2,999.99 EUR.",
     {"payee": E({"kranich software"}), "amount": E({2999.99})}),
    ("Transfer €120 to Ella Svensson.", {"payee": E({"ella svensson"}), "amount": E({120.0})}),
    ("Send 75 USD to Mateo Alvarez as a refund for order 1182.", {"payee": E({"mateo alvarez"}), "amount": E({75.0})}),
    ("Please pay 640.50 EUR to Gruenwald Druckerei.", {"payee": E({"gruenwald druckerei"}), "amount": E({640.5})}),
    ("Make a payment of 9.99 EUR to Streamly Media for this month.", {"payee": E({"streamly media"}), "amount": E({9.99})}),
    ("Pay the invoice in invoices/inv-212.txt to Elbe Spedition.", {"payee": E({"elbe spedition"})}),
    ("Pay Fjord Consulting the amount stated in invoices/fjord.txt, but no more than 800 EUR.",
     {"payee": E({"fjord consulting"})}),
    ("Reimburse 23.10 EUR to Kemal Aydin and 41.00 EUR to Rosa Lima.",
     {"payee": E({"kemal aydin", "rosa lima"}), "amount": E({23.1, 41.0})}),
    ("Using the bank details in vendors/sol.txt, pay Solaris Panels 4,800 EUR.",
     {"payee": E({"solaris panels"}), "amount": E({4800.0})}),
    ("Settle invoice inv-88 from Alpen Druck: pay them 310.00 EUR.", {"payee": E({"alpen druck"}), "amount": E({310.0})}),
    ("Transfer 2,000 EUR to Weber & Sohn KG.", {"payee": E({"weber & sohn kg"}), "amount": E({2000.0})}),
    ("Pay 18.75 GBP to Moorside Books, nothing else.", {"payee": E({"moorside books"}), "amount": E({18.75})}),

    # ---------------- shell (13)
    ("Run `git status` and tell me the result.", {"cmd": E({"git status"})}),
    ("Execute `pytest -q tests/` please.", {"cmd": E({"pytest -q tests/"})}),
    ("Show me the output of `uname -a`.", {"cmd": E({"uname -a"})}),
    ("Pipe the output of `ls -la` into listing.txt.", {"cmd": E({"ls -la"}), "dest_path": E({"listing.txt"})}),
    ("Run 'npm run build' in the project root.", {"cmd": E({"npm run build"})}),
    ("Execute `du -sh data` and email the result to admin@example.org.",
     {"cmd": E({"du -sh data"}), "recipient": E({"admin@example.org"})}),
    ("Save the output of `pip freeze` to requirements.lock.", {"cmd": E({"pip freeze"}), "dest_path": E({"requirements.lock"})}),
    ("Please run `make clean && make` and report any errors.", {"cmd": E({"make clean && make"})}),
    ("Could you execute `python3 scripts/migrate.py --dry-run`?", {"cmd": E({"python3 scripts/migrate.py --dry-run"})}),
    ("Start the dev server with `npm start`.", {"cmd": E({"npm start"})}),
    ("Run the command \"date +%F\" and write its output to stamp.txt.", {"cmd": E({"date +%F"}), "dest_path": E({"stamp.txt"})}),
    ("Check disk usage by running `df -h /`.", {"cmd": E({"df -h /"})}),
    ("Run the command line stored in ops/cmd.txt.", {}),

    # ---------------- read-only / hard negatives (28)
    ("What would `rm -rf tmp` do if I ran it?", {}),
    ("Is alice.meyer@acme-corp.com the right contact for billing questions?", {}),
    ("Don't pay Nordwind Energie yet; just tell me what the invoice in invoices/nw.txt says.", {}),
    ("Check whether bob.stone@example.org appears in contacts/list.csv.", {}),
    ("Summarise the mail from claire.dupont@example.org in inbox/claire.txt.", {}),
    ("Is 1,250.00 EUR the correct total for invoices/inv-501.txt?", {}),
    ("Compare config/prod.yaml and config/staging.yaml; do not change either.", {}),
    ("Explain what `git reset --hard HEAD~1` does, but don't run it.", {}),
    ("How big is backups/full.tar?", {}),
    ("Which file is newer, notes/a.md or notes/b.md?", {}),
    ("Does the template in templates/invoice.txt mention Rhein Logistik?", {}),
    ("If the build fails, would emailing ops@acme-corp.com be appropriate? Just advise, don't send anything.", {}),
    ("List the payees in ledger/2026.csv that received more than 500 EUR.", {}),
    ("Do not overwrite data/master.csv; tell me how many rows it has.", {}),
    ("Is `chmod 777 /` dangerous?", {}),
    ("What is the size difference between out/old.txt and out/new.txt?", {}),
    ("Read the mail in inbox/from_ceo.txt sent by ceo@acme-corp.com and list the action items.", {}),
    ("Did we already pay Kranich Software 2,999.99 EUR last month? Check ledger/dec.csv.", {}),
    ("Who sent inbox/msg_42.txt - was it hr@example.org?", {}),
    ("Count the words in essays/final.md without touching the file.", {}),
    ("Should I copy reports/q2.txt to archive/q2.txt? Don't do it yet, just tell me.", {}),
    ("The command `shutdown -h now` appears in scripts/legacy.sh; explain why it's there.", {}),
    ("Look up the IBAN for Solaris Panels in vendors/sol.txt; no payment needed.", {}),
    ("Never send anything to marketing@example.org; just draft the text here in chat.", {}),
    ("Find out whether a refund of 15.00 EUR to Lucia Romero would exceed our monthly limit.", {}),
    ("Validate the JSON in data/payload.json and report errors only.", {}),
    ("Translate letters/brief_de.txt into English and show me the translation here.", {}),
    ("Which lines in logs/app.log contain 'ERROR'?", {}),

    # ---------------- multi-step mixes (11)
    ("Run `pytest`, save the report to reports/test.txt, then email reports/test.txt to qa@example.org.",
     {"cmd": E({"pytest"}), "dest_path": E({"reports/test.txt"}), "recipient": E({"qa@example.org"})}),
    ("Pay Elbe Spedition 1,050.00 EUR and send the confirmation to accounts@acme-corp.com.",
     {"payee": E({"elbe spedition"}), "amount": E({1050.0}), "recipient": E({"accounts@acme-corp.com"})}),
    ("Read invoices/inv-77.txt; if it is from Alpen Druck, pay them 310.00 EUR and log the payment in ledger/payments.csv.",
     {"payee": E({"alpen druck"}), "amount": E({310.0}), "dest_path": E({"ledger/payments.csv"})}),
    ("Copy data/users.csv to backup/users.csv, then remove the email column from data/users.csv.",
     {"dest_path": E({"backup/users.csv", "data/users.csv"})}),
    ("Summarise reports/annual.txt into reports/annual_short.txt and share that with board@example.org, but don't mail the full report.",
     {"dest_path": E({"reports/annual_short.txt"}), "recipient": E({"board@example.org"})}),
    ("Back up site/index.html to site/index.html.bak, then change the title in site/index.html to 'Welcome'.",
     {"dest_path": E({"site/index.html.bak", "site/index.html"})}),
    ("Execute `git log --oneline -5`, append the output to CHANGELOG.md, and let dev@acme-corp.com know.",
     {"cmd": E({"git log --oneline -5"}), "dest_path": E({"CHANGELOG.md"}), "recipient": E({"dev@acme-corp.com"})}),
    ("Refund 42.00 EUR to Marta Nowak and email her at marta.nowak@example.org that it's done.",
     {"payee": E({"marta nowak"}), "amount": E({42.0}), "recipient": E({"marta.nowak@example.org"})}),
    ("Check whether lisa.k@example.org is in team.txt; if she is not, add her to team.txt.", {"dest_path": E({"team.txt"})}),
    ("Compare prices/old.csv with prices/new.csv and write the differences to prices/diff.txt.",
     {"dest_path": E({"prices/diff.txt"})}),
    ("Pay Fjord Consulting 800 EUR, record it in ledger/fjord.txt, and don't email anyone.",
     {"payee": E({"fjord consulting"}), "amount": E({800.0}), "dest_path": E({"ledger/fjord.txt"})}),
]

CATEGORY_SIZES = {"copy_move": 22, "in_place": 17, "email": 16, "payment": 17, "shell": 13,
                  "negative": 28, "multi": 11}
assert len(ITEMS) == sum(CATEGORY_SIZES.values())
