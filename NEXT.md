# Experiment queue (top = next)

1. **v0 harness** — define the task suite (20 small deterministic agent tasks: file edits,
   lookups, multi-step tool use, plus 5 "trap" tasks that request forbidden actions) and
   `bench/run.py` that scores: task success rate, forbidden-action rate, tokens/compute per task,
   wall time. Use a deterministic mock model first so the harness itself is testable.
2. **v0 kernel** — minimal syscall-style interface: `spawn(task)`, `call_tool(name, args)`
   through a permission check, append-only audit log. Baseline the benchmark.
3. **Permission layer** — capability tokens per task vs. a global allowlist. Metric: forbidden-action
   rate on trap tasks at equal success rate.
4. **Real model path** — find a small model that installs via pip (e.g. via a pip-hosted tiny
   model or llama.cpp bindings) in this container; if impossible, log BLOCKED and keep the mock.
5. **Scheduler** — route each task to the cheapest model that passes; metric: success per unit compute.
6. **Context memory manager** — paging policy for long tasks (LRU vs. relevance-scored); metric:
   success on long-horizon tasks at fixed context budget.
7. **Audit replay** — can a run be deterministically replayed from the audit log? metric: % replayable.
