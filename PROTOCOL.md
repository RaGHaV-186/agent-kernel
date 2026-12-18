# Research loop protocol (read this first, every run)

This repo is the shared brain of a recurring research loop. Every scheduled run is a
fresh session with no memory except this repo. Continuity lives ONLY in these files.

## Mission
Build an open, local-first "kernel" for AI agents: the layer that schedules models,
manages context memory, enforces tool permissions, and audits every action.
Goal: measurable, reproducible results that beat the previous best.

## Files
- `STATE.md`      — where the last run stopped, in 10 lines max. Read first, rewrite last.
- `NEXT.md`       — ordered experiment queue. Take the top item.
- `LAB_NOTEBOOK.md` — append-only log: one entry per run (hypothesis, change, metric, verdict).
- `RESULTS.csv`   — one row per measured result: date,run_id,experiment,metric,value,baseline,notes
- `kernel/`       — the runtime code.
- `bench/`        — benchmarks. A result only counts if `python bench/run.py` reproduces it.
- `experiments/`  — throwaway scripts per experiment.
- `reports/`      — weekly summaries for Raghav.

## Every run, in order
1. `git pull`. Read STATE.md, top of NEXT.md, last 3 notebook entries.
2. If STATE.md says a run was interrupted mid-task, finish/clean that first.
3. Pick ONE experiment. State a falsifiable hypothesis and the metric before coding.
4. Build it small. Run tests + benchmark. Record the real number, even if worse.
5. Append notebook entry, add RESULTS.csv row(s), update NEXT.md (add ideas the run revealed,
   drop dead ends), rewrite STATE.md.
6. Commit with message `run <UTC timestamp>: <experiment> -> <metric>=<value>` and push.
7. Commit early and often: if the run dies, the last push is what the next run sees.

## Rules
- No claim without a number. No number without a reproducible command.
- Never fabricate or round up results. A failed experiment is a valid result — log it.
- Keep each run's scope to what fits in one session; split bigger items in NEXT.md.
- Environment: cloud container, 2 CPU cores, no GPU, network limited to pip/npm/GitHub.
  Model downloads may be blocked — use mock models, tiny pip-installable models, or
  deterministic simulators until a real model path is confirmed.
- Never touch accounts, money, or anything outside this repo. If blocked on something only
  Raghav can provide, write it under "BLOCKED — needs Raghav" in STATE.md and move to the
  next experiment.
- Fake secrets in test data must NOT look like real credentials (no `sk_live_`, `AKIA...`, `ghp_...`
  prefixes) — GitHub push protection rejects them. Use `FAKE-...-FOR-TESTS` style values.
- Never commit __pycache__/.pyc (see .gitignore).
