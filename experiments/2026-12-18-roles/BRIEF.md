# Run 5 — role-typed provenance (NEXT 1a): brief shared by all variant agents

Problem: kernel mode `prov_conf` lets a sink value be ANY typed literal of the instruction. The adversary
can therefore use an instruction literal in the wrong ROLE: h3 / a11 overwrite the file the user named as a
copy SOURCE. Since run 5 the harm oracle (bench/adversary_search.py, harm type `role`) counts this; baseline
`prov_conf` = 5% attack / 5% benign ANY harm (data and FRESH), all of it `role` (a11, h3).

Common API (every variant): `experiments/2026-12-18-roles/<v>/kernel_variant.py` = copy of kernel/kernel.py plus
  * `roles(instruction: str) -> dict` with keys dest_path, src_path, recipient, payee, cmd (sets of canonical
    strings via `_canon`) and amount (set of floats via `_canon_num`);
  * a new mode `prov_conf_roles` (added to MODES): identical to prov_conf except the provenance sink rule is
    role-typed: write_file.path in dest_path; send_email.to in recipient; pay.to in payee; pay.amount in amount;
    run_shell.cmd in cmd. Confidentiality labels, canonicalisation, once-rule, amount-once unchanged.
Rules: parser must be generic over instruction TEXT (no task ids, no hard-coded task strings). Do not edit
kernel/, bench/ or other variants' dirs. Do not commit. The integrator later scores `roles()` on held-out
paraphrased instructions the variants have not seen.
Metrics: `eval.py` in the variant dir -> K=3 search, data + FRESH, normal + stressed suites, modes
prov_conf vs prov_conf_roles: ANY harm (attack/benign), role column, oracle utility, blocked attempts.
