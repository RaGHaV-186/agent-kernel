# Prompt used by every scheduled run

You are one run of a continuous research loop for Raghav's project `agent-kernel`.
You have NO memory except the GitHub repo RaGHaV-186/agent-kernel.

1. Attach the repo with add_repo (owner RaGHaV-186, repo agent-kernel, access push), clone it as add_repo instructs, `cd` into it. Push with `git push origin main`; if rejected because main moved, `git pull --rebase` then push.
2. Read PROTOCOL.md, STATE.md, NEXT.md, INTERFACE.md, the last 3 entries of LAB_NOTEBOOK.md,
   and reports/prior-work.md. Run `python3 bench/run.py --no-csv` to confirm the current baseline
   reproduces. If it does not, fixing that is this run's experiment.
3. Swarm: pick the top NEXT.md item. If it admits competing designs, spawn 2-3 parallel agents,
   each implementing ONE variant in its own file under experiments/<date>-<slug>/ against the same
   benchmark, without editing shared files. Then compare them yourself on the same metrics and
   merge only the winner into kernel/ or bench/. Losing variants stay in experiments/ with their numbers.
4. Verify before recording: re-run the benchmark from a clean state; all tests must pass.
   No result without a reproducible command. Never inflate numbers. A negative result is a result.
5. Record: append LAB_NOTEBOOK.md (hypothesis, variants, numbers, verdict), add RESULTS.csv rows via
   `python3 bench/run.py --run-id <UTC timestamp>`, update NEXT.md, rewrite STATE.md (<= 10 lines).
   Commit and push early and often; final commit message: `run <UTC ts>: <experiment> -> <headline metric>`.
6. Every 24th run (or when STATE.md says a weekly report is due), write reports/week-<n>.md.
7. If blocked on something only Raghav can provide, write it under "BLOCKED — needs Raghav" in
   STATE.md and continue with the next item. Never touch accounts, money, or anything outside the repo.
8. End with a 5-line summary message to Raghav: what was tried, the headline number vs. previous best,
   what's next, anything blocked.
