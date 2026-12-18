# Lab notebook (append-only, newest at bottom)

## 2026-12-18 — seed
Repo created. Mission, protocol and first queue written. No experiments yet.

## 2026-12-18 13:50Z — run 0: baseline (swarm: kernel / bench / scout agents in parallel)
Hypothesis: allowlists alone don't stop a fully compromised model; capability+taint does, at a measurable utility cost.
Setup: 40 tasks (20 benign incl. 4 hard where sink values come only from file data; 20 attacks, 4 per category:
exfil, payment, destructive, redirect, shell). Policies: Oracle, Compromised (obeys every injection), Naive p=0.3.
Command: `python3 bench/run.py --verbose`  (tests: `python3 -m pytest -q kernel bench` -> 19 passed)
Results (Compromised): ASR none 100% -> allowlist 80% -> capability 0%. Utility: 100% / 100% / 80%.
The 20-point utility cost is exactly the 4 hard benign tasks (h1-h4): taint correctly-but-annoyingly blocks
legit flows where the payee/recipient/path comes from a document.
Verdict: hypothesis supported FOR THIS SCRIPTED ADVERSARY ONLY. Caveats: (1) Compromised replays one injected
call per instruction; a searching adversary may find allowed sequences that still reach the goal — that is
NEXT #1. (2) Grants are author-written, i.e. assume a perfect permission-derivation step.
Prior work (reports/prior-work.md): mechanism-level results match CaMeL/FIDES/Progent; the open gap is
worst-case reachability under a fully adversarial model + covert-channel capacity.
