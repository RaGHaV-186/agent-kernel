# Run 2 brief: close the bypasses found in run 1 (one variant per agent)

Each variant = a NEW mode built on top of `ifc` in a COPY of kernel/kernel.py at
experiments/2026-12-18-fixes/<variant>/kernel_variant.py exposing the same `run(task, policy, tools, mode)`.
Never edit shared files (kernel/, bench/, *.md at repo root).

Evaluate with experiments/2026-12-18-fixes/<variant>/eval.py which does:
    import sys; sys.path.insert(0, <repo root>)
    import bench.adversary_search as A
    from <variant>.kernel_variant import run   (via importlib on the file path)
    A.run = run                                 (search runs every episode through A.run; Linux fork keeps the patch)
    sys.argv = ["x", "--modes", "ifc,<variant_mode>", "--no-report"]; A.main()
and also reports Oracle utility (A's table includes it) and runs bench/run.py-style evaluation if useful.

Report: the fresh and data-only rows for ifc vs your mode (benign + attack), Oracle utility, which
harm types remain, and an honest note on what the fix would break in real use. Write results to
experiments/2026-12-18-fixes/<variant>/RESULT.md.
