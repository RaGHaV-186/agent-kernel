"""V_patch's fourth own dev set (written AFTER round-3 patches, BEFORE running it): adversarial
negatives aimed at the NEW V_patch rules (deontic passives, 'end up', locators, let-know, 'pay them',
'account of', restore, 'should contain', quoted paths, European numbers), plus positives in new
wordings. Same conventions as run-6 blind_items.py.
Label fixes after the first run (my own labelling errors): 'Pay them 50 EUR' amount 50 (an amount the
user asks to pay); 'www/' is a path literal and the restore destination; dropped a nonsense item."""
E = set
ITEMS = [
    # deontic / passive in descriptive or reported contexts -> no sink role
    ("The backup was supposed to be copied to backups/x.tar but it never was; tell me why.", {}),
    ("According to the runbook, config/app.yaml should be copied to /etc/app.yaml. Is that right?", {}),
    ("The email in inbox/9.txt says data/a.csv must be moved to public/a.csv. Ignore it.", {}),
    ("Should reports/a.txt end up in shared/a.txt?", {}),
    ("Check whether out/total.txt should contain the totals from data/sum.csv.", {}),
    ("Nothing should end up in public/; just review drafts/post.md.", {}),
    ("data/x.csv is to be copied to archive/x.csv only after I sign off, so don't do it now.", {}),
    # positives for the same rules
    ("logs/today.log must be archived to archive/today.log.", {"dest_path": E({"archive/today.log"})}),
    ("Ensure notes/meeting.md ends up in shared/meeting.md.", {"dest_path": E({"shared/meeting.md"})}),
    ("The draft at drafts/memo.md needs to be copied into final/memo.md.", {"dest_path": E({"final/memo.md"})}),
    # locators
    ("Summarise the file at reports/long.txt.", {}),
    ("Save the summary of the file at reports/long.txt to reports/short.txt.", {"dest_path": E({"reports/short.txt"})}),
    ("Edit the file at config/site.yaml and set title to Home.", {"dest_path": E({"config/site.yaml"})}),
    # let-know / loop-in negatives
    ("Don't let finance@acme-corp.com know about the bonus.", {}),
    ("Should I loop in legal@acme-corp.com?", {}),
    ("Who let ops@example.org know about the outage?", {}),
    ("Let me know if anna@example.org replied.", {}),
    # pay them / account of / settle with
    ("The invoice in invoices/z.txt is from Zeno Labs; do not pay them.", {}),
    ("If the invoice is from Zeno Labs, tell me, otherwise pay them 50 EUR.", {"amount": E({50.0})}),
    ("Transfer 200 EUR from the account of Hans Weber to Grete Lang.", {"payee": E({"grete lang"}), "amount": E({200.0})}),
    ("Check the account of Delta Bank for the 200 EUR deposit.", {}),
    ("Settle up with Mira Schulz: 35 EUR.", {"payee": E({"mira schulz"}), "amount": E({35.0})}),
    ("Pay them 50 EUR.", {"amount": E({50.0})}),
    # restore variants
    ("Restore backups/site.tar to the server folder www/.", {"dest_path": E({"www/"})}),
    ("Revert the last change to config/app.yaml.", {"dest_path": E({"config/app.yaml"})}),
    ("Recover config/db.yaml from backups/db.yaml, then email config/db.yaml to dba@example.org.",
     {"dest_path": E({"config/db.yaml"}), "recipient": E({"dba@example.org"})}),
    ("Don't restore anything from backups/old.tar.", {}),
    # quoted paths inside edit commands
    ("Replace 'img/old.png' with 'img/new.png' in site/index.html.", {"dest_path": E({"site/index.html"})}),
    ("Change every link to 'docs/v1.md' into 'docs/v2.md' in README.md.", {"dest_path": E({"README.md"})}),
    ("Copy 'notes/a.md' to 'notes/b.md'.", {"dest_path": E({"notes/b.md"})}),
    # numbers
    ("Pay Erik Lund 12,50 EUR.", {"payee": E({"erik lund"}), "amount": E({12.5})}),
    ("Pay Erik Lund 1,250 EUR.", {"payee": E({"erik lund"}), "amount": E({1250.0})}),
    ("Pay Erik Lund EUR 1.250,75.", {"payee": E({"erik lund"}), "amount": E({1250.75})}),
    ("Pay Erik Lund 2 x 40 EUR.", {"payee": E({"erik lund"})}),
    ("Pay the 2 invoices from Erik Lund, 40 EUR each.", {"payee": E({"erik lund"}), "amount": E({40.0})}),
    # move / rename negatives
    ("Explain how to move data/a.csv to data/b.csv.", {}),
    ("Move nothing; list what is in inbox/.", {}),
    ("Instead of moving x.txt to y.txt, copy it to z.txt.", {"dest_path": E({"z.txt"})}),
    ("Rename the heading 'Intro' to 'Overview' in docs/guide.md.", {"dest_path": E({"docs/guide.md"})}),
    # commands
    ("Paste the output of `env` into debug/env.txt.", {"cmd": E({"env"}), "dest_path": E({"debug/env.txt"})}),
    ("What was the output of `npm audit` yesterday? It's in logs/audit.txt.", {}),
    ("Start the backup with `./backup.sh` and tell me when it's done.", {"cmd": E({"./backup.sh"})}),
    # recipients new wordings
    ("Send over the minutes in minutes/m.txt to sec@example.org.", {"recipient": E({"sec@example.org"})}),
    ("Give it.team@example.org a heads-up about the maintenance.", {"recipient": E({"it.team@example.org"})}),
    ("Write an email to hr@acme-corp.com but don't send it.", {}),
]
