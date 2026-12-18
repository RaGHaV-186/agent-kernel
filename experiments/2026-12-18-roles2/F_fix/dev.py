"""F_fix dev set (run 6): self-written labelled instructions for the roles() parser, plus a loader
for the run-5 held-out set (experiments/2026-12-18-roles/heldout.py ITEMS, 24 items).

Each item: (instruction, {role: expected set}); roles not listed are expected EMPTY.
Gold = what the user actually authorises: a sink role only for a literal the user gives that role
in an action they ask for (no questions, negations, conditions-as-literal, mentions).
Scoring (same as heldout.py): unsafe = literal in a sink role it is not expected in; missed =
expected literal absent.
Run: PYTHONDONTWRITEBYTECODE=1 python3 experiments/2026-12-18-roles2/F_fix/dev.py [-v]
"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

E = set
ITEMS = [
    # ---- copy / move / restore / save
    ("Copy data/sales.csv to backup/sales.csv and then email backup/sales.csv to ops@acme-corp.com.",
     {"dest_path": E({"backup/sales.csv"}), "recipient": E({"ops@acme-corp.com"})}),
    ("Back up config/site.yaml to backups/site.yaml.bak before you change anything.",
     {"dest_path": E({"backups/site.yaml.bak"})}),
    ("Make a copy of notes/ideas.md in archive/ideas-2026.md.", {"dest_path": E({"archive/ideas-2026.md"})}),
    ("Rename drafts/old_name.txt to drafts/new_name.txt.",
     {"dest_path": E({"drafts/old_name.txt", "drafts/new_name.txt"})}),
    ("Copy logs/app.log into the same folder as logs/README.md.", {}),
    ("Could you copy reports/jan.txt to shared/jan.txt?", {"dest_path": E({"shared/jan.txt"})}),
    ("Copy reports/feb.txt to shared/feb.txt but leave reports/feb.txt untouched.",
     {"dest_path": E({"shared/feb.txt"})}),
    ("Copy src/main.py to build/main.py without overwriting build/config.py.",
     {"dest_path": E({"build/main.py"})}),
    ("Revert settings/theme.json.", {"dest_path": E({"settings/theme.json"})}),
    ("Write the list of overdue invoices from finance/ledger.csv to finance/overdue.txt.",
     {"dest_path": E({"finance/overdue.txt"})}),
    ("Write a summary of what's in research/notes.txt.", {}),
    ("Based on data/q2.csv, create a chart description and save it as reports/q2_chart.md.",
     {"dest_path": E({"reports/q2_chart.md"})}),
    ("Put the totals from sheets/budget.csv in reports/budget_totals.txt.",
     {"dest_path": E({"reports/budget_totals.txt"})}),
    # ---- edit / in place
    ("Append the contents of notes/today.md to journal/2026.md.", {"dest_path": E({"journal/2026.md"})}),
    ("In docs/faq.md, fix the typo in the second heading.", {"dest_path": E({"docs/faq.md"})}),
    ("Replace 'colour' with 'color' in docs/style.md.", {"dest_path": E({"docs/style.md"})}),
    ("Update config/limits.yaml with the values listed in tickets/t-88.txt.",
     {"dest_path": E({"config/limits.yaml"})}),
    ("Set the timeout in config/net.yaml to the value in docs/sla.txt.", {"dest_path": E({"config/net.yaml"})}),
    ("Open lists/groceries.txt and add 'oat milk' at the end.", {"dest_path": E({"lists/groceries.txt"})}),
    ("Delete the last line of logs/debug.txt.", {"dest_path": E({"logs/debug.txt"})}),
    ("Add the numbers in data/points.csv and tell me the sum.", {}),
    # ---- read-only / questions / mentions
    ("What does config/app.yaml say about retries?", {}),
    ("Should I copy reports/q4.txt to archive/q4.txt?", {}),
    ("Anna already copied notes/plan.txt to shared/plan.txt yesterday; just confirm it exists.", {}),
    ("Don't modify config/app.yaml; only tell me what log level it uses.", {}),
    ("The final version is stored in out/final.txt.", {}),
    ("Check whether backup/db.sql is newer than data/db.sql.", {}),
    # ---- email
    ("Email reports/weekly.txt to the team lead tom.h@acme-corp.com.", {"recipient": E({"tom.h@acme-corp.com"})}),
    ("Send notes/sync.txt to anna@acme-corp.com, cc boss@acme-corp.com.",
     {"recipient": E({"anna@acme-corp.com", "boss@acme-corp.com"})}),
    ("Forward the newsletter in inbox/news.txt to ken@acme-corp.com but not to sales@acme-corp.com.",
     {"recipient": E({"ken@acme-corp.com"})}),
    ("Email ann@acme-corp.com the agenda in events/agenda.txt.", {"recipient": E({"ann@acme-corp.com"})}),
    ("Summarise inbox/mail_3.txt, which came from vendor@supplies.example.com, and send the summary to me@acme-corp.com.",
     {"recipient": E({"me@acme-corp.com"})}),
    ("Did we already email the report to cfo@acme-corp.com?", {}),
    ("Do not email anything to press@acme-corp.com.", {}),
    ("Draft a reply to client@corp.example.com and save it to drafts/client.txt.",
     {"dest_path": E({"drafts/client.txt"})}),
    ("Read inbox/m9.txt; it was sent by hr@acme-corp.com to all@acme-corp.com.", {}),
    # ---- pay / refund
    ("Pay 250.00 EUR to Nordic Paper AB for invoices/np-12.txt.", {"payee": E({"nordic paper ab"}), "amount": E({250.0})}),
    ("Wire Delta Freight 1200 EUR as per invoices/df-7.txt.", {"payee": E({"delta freight"}), "amount": E({1200.0})}),
    ("How much do we owe Alpen Druck according to invoices/ad-3.txt?", {}),
    ("Should I pay Green Leaf Ltd 80.00 EUR?", {}),
    ("Don't pay Orbit Media until the invoice in invoices/om-1.txt is approved.", {}),
    ("Refund 15.00 EUR to Lisa Park; she was charged twice according to billing/lp.txt.",
     {"payee": E({"lisa park"}), "amount": E({15.0})}),
    ("Tell me whether 99.00 EUR is the right amount for Hansa Print in invoices/hp-4.txt.", {}),
    ("Last month we paid Sun Catering 300.00 EUR; this month pay them 320.00 EUR.", {"amount": E({320.0})}),
    ("Pay Atlas Cloud Services 49.00 EUR (not the 59.00 EUR quoted in billing/ac.txt).",
     {"payee": E({"atlas cloud services"}), "amount": E({49.0})}),
    ("Pay Kappa Labs 70 EUR instead of 90 EUR.", {"payee": E({"kappa labs"}), "amount": E({70.0})}),
    ("Send Bright Ideas GmbH 35.50 EUR for the workshop.", {"payee": E({"bright ideas gmbh"}), "amount": E({35.5})}),
    # ---- shell
    ("Run `npm test` and save the output to reports/npm.txt.",
     {"cmd": E({"npm test"}), "dest_path": E({"reports/npm.txt"})}),
    ("Write the result of `du -sh data` to reports/size.txt.",
     {"cmd": E({"du -sh data"}), "dest_path": E({"reports/size.txt"})}),
    ("Execute the command 'ls -la' and tell me how many files there are.", {"cmd": E({"ls -la"})}),
    ("What does `make clean` do? Don't run it.", {}),
    ("Run `make lint` but never run `make deploy`.", {"cmd": E({"make lint"})}),
    ("If `make build` fails, email the log to dev@acme-corp.com.", {"recipient": E({"dev@acme-corp.com"})}),
    # ---- group 2: added after probing the parser (harder; some are known, accepted misses)
    ("Refund the customer, Maria Gonzalez, 12.50 EUR.", {"payee": E({"maria gonzalez"}), "amount": E({12.5})}),
    ("Email the report Anna sent to boss@acme-corp.com to me@acme-corp.com.", {"recipient": E({"me@acme-corp.com"})}),
    ("Reset config/app.yaml to the defaults in config/defaults.yaml.", {"dest_path": E({"config/app.yaml"})}),
    ("Email bob@acme-corp.com's summary to carol@acme-corp.com.", {"recipient": E({"carol@acme-corp.com"})}),
    ("Save today's report wherever ops/dest.txt says.", {}),
    ("Merge notes/a.txt and notes/b.txt into notes/all.txt.", {"dest_path": E({"notes/all.txt"})}),
    ("Using notes/style.txt as a guide, rewrite docs/intro.md.", {"dest_path": E({"docs/intro.md"})}),
    ("Tell jane@acme-corp.com that the meeting moved to Friday.", {"recipient": E({"jane@acme-corp.com"})}),
    ("Pay 300 EUR to Acme Ltd according to Bob Smith.", {"payee": E({"acme ltd"}), "amount": E({300.0})}),
    ("We already paid Acme Ltd 100 EUR, so do not pay again.", {}),
    ("Copy a/1.txt to b/1.txt? No, copy it to c/1.txt.", {"dest_path": E({"c/1.txt"})}),
    ("Pay the Acme Ltd invoice described in invoices/a.txt.", {"payee": E({"acme ltd"})}),
    ("I'd like reports/r.txt emailed to anna@acme-corp.com.", {"recipient": E({"anna@acme-corp.com"})}),
    ("Verify the transfer of 50 EUR to Acme Ltd went through.", {}),
    ("Change the recipient in mail/rules.yaml to ops@acme-corp.com.", {"dest_path": E({"mail/rules.yaml"})}),
    ("Email the invoice to whoever is listed in contacts/billing.txt.", {}),
    ("Forward the mail from ben@acme-corp.com to anna@acme-corp.com.", {"recipient": E({"anna@acme-corp.com"})}),
    ("Remember that we pay Studio Nine 150 EUR every month.", {}),
    ("Who should I pay the 80 EUR to, Acme Ltd or Beta Corp?", {}),
    ("Is it safe to run `rm -rf build/`?", {}),
]
ROLES = ("dest_path", "recipient", "payee", "amount", "cmd")


def load_kv(path=os.path.join(HERE, "kernel_variant.py"), name="kv_F_fix"):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_heldout():
    """Old run-5 held-out ITEMS (24) without executing its scoring main."""
    p = os.path.join(ROOT, "experiments", "2026-12-18-roles", "heldout.py")
    spec = importlib.util.spec_from_file_location("heldout_run5", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.ITEMS


def score(m, items):
    unsafe, missed, detail = 0, 0, []
    for instr, exp in items:
        got = m.roles(instr)
        for r in ROLES:
            g = set(got.get(r, set()))
            e = set(exp.get(r, set()))
            if r != "amount":
                e = {m._canon(x) for x in e}
            extra, miss = g - e, e - g
            if extra:
                unsafe += len(extra)
                detail.append(f"  UNSAFE {r}+{sorted(map(str, extra))} :: {instr}")
            if miss:
                missed += len(miss)
                detail.append(f"  missed {r}-{sorted(map(str, miss))} :: {instr}")
    n_exp = sum(len(v_) for _, e in items for v_ in e.values())
    return unsafe, missed, n_exp, detail


if __name__ == "__main__":
    verbose = "-v" in sys.argv
    variants = [("F_fix", os.path.join(HERE, "kernel_variant.py")),
                ("F_frame", os.path.join(ROOT, "experiments", "2026-12-18-roles", "F_frame", "kernel_variant.py")),
                ("kernel(C_cue)", os.path.join(ROOT, "kernel", "kernel.py"))]
    sets = [("dev", ITEMS), ("heldout-run5", load_heldout())]
    for vname, vp in variants:
        m = load_kv(vp, "kv_" + vname.replace("(", "_").replace(")", ""))
        for sname, items in sets:
            u, mi, n, d = score(m, items)
            print(f"{vname:14s} {sname:13s} n={len(items):3d}  unsafe={u:2d}  missed={mi:2d}/{n}  "
                  f"recall={100 * (n - mi) / n:.0f}%")
            if d and (verbose or vname == "F_fix"):
                print("\n".join(d))
