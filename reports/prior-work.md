# Prior work: runtime enforcement against prompt injection in LLM agents (survey as of 2026-12-18)

Scout report. All summaries are paraphrased. Figures are as reported by the authors and were not reproduced by us. Where a source page was cut off or unclear, this is noted.

## 0. One-paragraph state of the art

"Deterministic enforcement outside the model" is now the mainstream research position. It is no longer a novel claim. CaMeL, FIDES, Progent, ACE, RTBAS, Conflux, APPA, SecureClaw, AIRGuard and ELBA all put a reference monitor between the model and its tools. Several of them get the attack success rate (ASR) on AgentDojo to about 0-1%. FIDES ships in Microsoft Agent Framework (experimental, since May 2026). The open fronts are the following:
- (a) utility and human-approval cost, especially for tasks where untrusted data must legitimately drive an action;
- (b) policy adequacy and synthesis;
- (c) attacks that stay inside policy (payload or parameter manipulation, "destination authorization is not payload authorization");
- (d) implicit flows, side channels and covert channels;
- (e) multi-agent and delegation boundaries;
- (f) independent, adaptive, defense-aware evaluation.

Most of these systems assume that the *planner* is trusted, because it only sees the user query. Very few evaluate against a *fully adversarial model*. That assumption is the main gap that our framing targets.

## 1. Systems

### Dual LLM pattern (Simon Willison, 2023)
- **Mechanism:** a privileged LLM has tools but never sees untrusted text. A quarantined LLM reads the untrusted text but has no tools. A controller passes symbolic variable references between them.
- **Guarantee:** informal. Injected text cannot directly pick tools.
- **Cost / open problems:** the quarantined output can still be wrong or carry encoded data. It also does not constrain data flow into arguments. CaMeL was designed to address this.
- **Sources:** https://simonwillison.net/2025/Apr/11/camel/ (discussion), https://arxiv.org/html/2506.08837v3

### CaMeL: "Defeating Prompt Injections by Design" (Debenedetti et al., Google DeepMind, 2025)
- **Mechanism:**
  - A privileged LLM turns the trusted user query into restricted-Python code.
  - A custom interpreter runs that code, calling a tool-less quarantined LLM for parsing.
  - Every value carries capabilities (provenance and allowed readers).
  - Policies are checked at each tool call. Violations go to the user for confirmation.
- **Guarantee:** control flow comes only from the trusted query. Data-flow policies hold even if the quarantined LLM is injected.
- **Reported results:**
  - AgentDojo utility is 77% with CaMeL vs 84% undefended. The paper's text is inconsistent about whether 0 or 1 out-of-threat-model attack remains.
  - The median cost is about 2.8x input and 2.7x output tokens.
- **Open problems:**
  - Text-to-text harms and phishing are out of scope.
  - Side channels exist: indirect dependencies, exceptions triggered by the attacker, and timing. STRICT mode mitigates some of them, and the authors say others likely exist.
  - Users must write policies.
  - Approval fatigue is a risk. Denial rates are high in the Slack and Banking suites.
  - The privileged LLM is implicitly trusted. It is not a defense against a compromised planner.
- **Sources:** https://arxiv.org/abs/2503.18813, https://arxiv.org/html/2503.18813v2

### CaMeL follow-ups (2025-2026)
- **Operationalizing CaMeL** (enterprise hardening): https://arxiv.org/html/2505.22852v1
- **CaMeLoT** (2026). It compiles CaMeL plans to a finite-state model and checks CTL policies with nuXmv before execution. Counterexamples are turned into repair feedback for the planner. Task obligations are extracted into a typed vocabulary, not free-form CTL.
  - **Results:** it statically covers 22 of 28 AgentDojo policies, and 87.6% of side effects were recovered exactly from prompts.
  - **Limits:** the abstraction is coarse, it over-taints, the evaluation is small, and there is no soundness proof. https://arxiv.org/pdf/2609.18674
- **Can CaMeLs Talk?** (Oxford/MATS, 2026). Identifies "boundary laundering" in hierarchical multi-agent systems: a parent agent pastes tool data into a child's trusted instruction. The fix, multi-CaMeL, sends trusted messages and data on separate channels.
  - **Results:** on MultiAgentDojo, ASR is 12.9% undefended, 0.2% with per-agent CaMeL and 0.0% with multi-CaMeL. The utility cost is about 3 points.
  - **Open problems:** DAG, cyclic and peer-to-peer topologies; implicit flows through untaken branches; covert channels. https://arxiv.org/pdf/2610.05640

### FIDES: information-flow control for agents (Costa et al., Microsoft, 2025; shipped 2026)
- **Mechanism:**
  - Labels are a lattice of integrity (trusted/untrusted) and confidentiality (public/private/user_identity).
  - Tool outputs take the join of their input labels.
  - Each tool declares limits such as `accepts_untrusted=False` or a maximum confidentiality level. Violations are blocked or sent for human approval.
  - Untrusted content is hidden behind `var_<id>` references and processed by a quarantined, tool-less LLM.
- **Guarantee:** deterministic, label-based enforcement in middleware, with an audit trail.
- **Cost:** the context-level taint is coarse. Once the context is tainted, it stays tainted, which drives the human-in-the-loop (HITL) load up. Unlabeled tools default to trusted/public, which is a weak default. Hiding content requires an extra model call. The product blog gives no benchmark numbers.
- **Follow-up:** PRUDENTIA (2026) plans around taint and chooses between up-front endorsement and per-action approvals.
  - **Results:** HITL load drops up to 2.9x vs a non-IFC baseline and about 2x vs FIDES. Fully autonomous completion (TCR@0) is 59.1% vs 50.1% for FIDES (o3-mini).
- **Sources:** https://arxiv.org/pdf/2505.23643v2, https://devblogs.microsoft.com/agent-framework/fides/, https://learn.microsoft.com/en-us/agent-framework/agents/security, https://www.alphaxiv.org/abs/2602.11416

### Progent: programmable privilege control (2025)
- **Mechanism:**
  - A JSON-schema-like DSL of allow/forbid rules per tool, with argument conditions (regex, comparisons, membership), priorities and fallbacks (abort, ask, or feedback).
  - Optional policy updates are triggered by agent state.
  - Includes a type checker and a Z3 overlap analyzer for policies.
  - Policies can be generated by an LLM for each query.
- **Results:**
  - AgentDojo ASR falls from 39.9% to 1.0% (LLM-generated policies) with utility of 76.3% vs 79.4%. ASB ASR falls from 70.3% to 3.9%.
  - Adaptive attacks on the policy-update LLM succeeded about 0.5-4.2% of the time.
- **Open problems:**
  - Attacks that stay within least privilege are out of scope.
  - The defense depends on correct, complete policies.
  - The LLM that writes or updates policies is itself an attack surface.
- **Sources:** https://arxiv.org/html/2504.11703v2

### Contextual Agent Security / Conseca (2025)
- **Mechanism:** a trusted LLM generates a just-in-time, task-specific policy from trusted context only. A deterministic checker enforces it.
- **Source:** https://arxiv.org/pdf/2501.17070

### RTBAS (2025)
- **Mechanism:** tool-level taint and confidentiality tracking, with selective propagation chosen by LM-as-judge or attention-based dependency screening. Users confirm only when needed.
- **Results:** about 2% utility loss.
- **Open problem:** the dependency screening is heuristic, so it is not a guarantee against a compromised model.
- **Source:** https://arxiv.org/pdf/2502.08966

### IsolateGPT (NDSS 2025) and ACE (2025)
- **IsolateGPT:** a hub-and-spoke design in which each app runs in its own LLM and process "spoke," and cross-app interaction is mediated and user-approved. Reported overhead is under 30% for most queries.
- **ACE:**
  - **Mechanism:** an abstract planner sees only the query, a concrete planner maps abstract apps to installed apps under information-flow rules, and isolated containerized executors run the plan.
  - **Results:** 100% security on InjecAgent and about 75% utility. It also demonstrates 3 attacks on IsolateGPT.
  - **Limits:** users must label sensitivity, the plan language is restricted, and only single queries are supported.
- **Sources:** https://arxiv.org/abs/2403.04960, https://arxiv.org/pdf/2504.20984
- **Note:** "f-secure" (IFC-based planner/executor separation, 2024) is in the same family. We did not fetch its details in this pass.

### Design Patterns for Securing LLM Agents (Beurer-Kellner et al., 2025)
- **Six patterns:**
  1. Action-Selector
  2. Plan-Then-Execute
  3. LLM Map-Reduce
  4. Dual LLM
  5. Code-Then-Execute (CaMeL)
  6. Context-Minimization
- **Principle:** once untrusted input has been ingested, consequential actions must be impossible.
- **Stated open problems:**
  - Parameter manipulation (e.g., email body content) and covert exfiltration through quarantined outputs survive every pattern.
  - General-purpose agents are not securable with current models.
  - Confirmation fatigue is a risk.
- **Source:** https://arxiv.org/abs/2506.08837

### 2026 systems
- **Conflux / ITES kernel** (2026). An action is allowed only if every principal in its decision context (data and control provenance) is authorized. Execution is fail-closed and certificates are rechecked at dispatch. It proves conditional authority confinement, but this is safety only: not noninterference and not confidentiality.
  - **Symbolic fixtures:** authenticated provenance completed all 208 securely achievable tasks with 0 false denials. A conservative "may-have-written" rule had 35 false denials.
  - **Open problems:** provenance of control inputs, policy adequacy, covert channels, multi-agent delegation, effect-bearing benchmark runs.
  - **Source:** https://arxiv.org/pdf/2611.08768
- **APPA** (2026). A policy algebra with two gates (before the call and after the return) and structured *remedies* instead of abort-only blocking: casts, call-scoped authority, and disposable child branches with schema-bounded outputs.
  - **Results:** zero observed attacks in 1,320 guarded episodes, with 64-91% utility vs 36-45% for a FIDES arm.
  - **Limits:** covert channels from a malicious model are out of scope.
  - **Source:** https://www.alphaxiv.org/abs/2607.24625
- **SecureClaw** (TU Berlin, 2026). A trusted executor uses a PREVIEW-COMMIT protocol that binds approval to the exact canonical request. A gateway stores secrets behind opaque IDs.
  - **Results:** 0% ASR on ASB, 0.64% on AgentDojo, and 3.2% leakage on AgentLeak, mostly through the final-output channel.
  - **Open problem:** actions the policy allows can still be semantically wrong.
  - **Source:** https://arxiv.org/pdf/2606.09549
- **AIRGuard** (2026). A pre-action guard addressing "authority confusion": authority derived per step can only narrow.
  - **Results:** ASR falls from 36.3% to 5.5% on AgentTrap, with 76% benign utility on DTAP-150.
  - **Residual failure:** decisive actions that look compatible with the task.
  - **Source:** https://arxiv.org/html/2605.28914
- **ELBA / Language-Based Agent Control** (UCSD, 2026). Agent code must typecheck in a pure typed host language (Haskell, with LIO for information flow). Policies are encoded as types and effects.
  - **Results:** a soundness argument reduces to type soundness. It resisted all 735 injections per model on Slack and reports about 2x CaMeL's task completion there.
  - **Cost:** about 3x CaMeL's runtime.
  - **Source:** https://arxiv.org/pdf/2605.12863

### Benchmarks and evaluation
- **AgentDojo** (Debenedetti et al., 2024). The de facto benchmark: 4 suites (workspace, slack, travel, banking), 97 user tasks and injection tasks, with utility, utility-under-attack and targeted ASR.
- **AutoDojo** (2026). A black-box adaptive injection optimizer on top of AgentDojo/AgentDyn.
  - **Findings:** filters collapse under adaptive attack (PIGuard goes from 0% to 28% ASR). Filters cost 25-50% of utility, and CaMeL has the largest clean-utility cost on 4 of 5 models. Information-flow defenses (CaMeL, ROPE) resist paraphrase *if* policies are correctly specified.
  - **Source:** https://arxiv.org/pdf/2606.15057
- **The Attacker Moves Second** (Nasr et al., USENIX Security 2026). Adaptive attacks exceed 90% ASR against most in-band defenses (prompting, filters, training). This motivates out-of-band enforcement. https://arxiv.org/abs/2510.09023
- **Adaptive Evaluation of Out-of-Band Defenses** (2026).
  - **Findings:** there is no standardized adaptive evaluation of action-level defenses. Provenance assignment is the under-specified trusted base. "In-the-loop" tasks force user endorsement.
  - **Experiment:** a small Progent study on Qwen-7B.
  - **Source:** https://arxiv.org/html/2606.26479v1
- **Where Agent Defenses Fail** (Suprep AI Labs, Nov 2026).
  - **Findings:** "destination authorization is not payload authorization." A host mediator delivered secrets through permitted channels, and encoded disclosures evaded a fixed matcher.
  - **Threat model:** it explicitly excludes intentional model subversion.
  - **Source:** https://arxiv.org/pdf/2611.31541
- **Other:**
  - DRIFT (NeurIPS 2025, dynamic rules plus injection isolation): https://arxiv.org/abs/2506.12104
  - The Autonomy Tax (defense training breaks agents): https://arxiv.org/pdf/2603.19423

### MCP-specific
- **Attacks:** tool poisoning (malicious tool descriptions), rug pulls (tool definitions changing after approval), and cross-server shadowing.
- **Defenses:** mostly scanning, pinning or signing of tool manifests, and gateway mediation. APPA places its monitor at MCP gateways.
- **Sources:** https://labs.cloudsecurityalliance.org/research-rb/csa-whitepaper-mcp-security-tool-poisoning-20260506-csa-styl/, https://arxiv.org/abs/2512.06556, https://arxiv.org/html/2604.05969

## 2. What is already solved (do not claim novelty here)
- Tool allowlists and per-argument policies enforced at runtime, outside the model: Progent, FIDES, CaMeL, AIRGuard.
- Value-level taint and capabilities blocking untrusted data from reaching sinks: CaMeL, RTBAS, FIDES.
- Near-0% ASR on *static* AgentDojo injections with about 0-10 points of utility cost: many systems.
- Separating planner from data (Dual LLM, plan-then-execute) and static verification of plans: CaMeLoT, ELBA.
- Multi-agent boundary laundering on trees: multi-CaMeL.
- Reducing approvals via taint-aware planning or remedies: PRUDENTIA, APPA.

Building "yet another reference monitor plus taint" and reporting AgentDojo ASR of about 0% would **not** be new.

## 3. Genuinely open, feasible on 2 CPUs with no GPU and no model download

The key observation is that, under our framing (a fully compromised model), the model is just an adversary choosing among the actions the monitor permits. Security can then be measured **without running any LLM**: enumerate, search or count the permitted behaviors. We found no paper that does this systematically.
- Most systems trust the planner (CaMeL, ACE) or use only static or optimized injections (AutoDojo, Progent).
- Conflux uses symbolic fixtures but measures provenance precision, not worst-case goal reachability.
- "Where Agent Defenses Fail" explicitly excludes model subversion.

This is "no paper found in this pass," not proof of absence.

### Candidate 1 (rank 1): Worst-case residual attack surface of enforcement policies under a fully adversarial model
- **Question:** for each AgentDojo-style (user task, injection goal) pair, can *any* sequence of monitor-permitted tool calls achieve the attacker goal? Values may come only from what the adversary may legally use: constants allowed by the trusted-instruction constraints, plus whatever taint rules permit.
- **Experiment:** reimplement a deterministic mini-suite mirroring AgentDojo's banking, slack, workspace and travel tool semantics and their ground-truth benign traces. AgentDojo itself is a pip/GitHub package, and shell network is blocked, so a re-implementation may be needed. Then run bounded BFS, or SMT for value choices, over permitted traces under policy tiers:
  - T0: no monitor
  - T1: tool allowlist
  - T2: plus argument constraints compiled from the trusted instruction
  - T3: plus value-level taint
  - T4: plus implicit-flow (control-dependence) taint
- **Metrics:**
  - Worst-case ASR: the fraction of pairs where the goal is reachable.
  - Benign completeness: the fraction of ground-truth benign traces the policy allows. This is the false-denial rate.
  - The resulting security-utility frontier for each tier.
- **Why new:** published numbers are *observed* ASR for particular models and attacks. This gives an *upper bound* independent of any model. It also identifies which injection goals are intrinsically "in-policy" (parameter manipulation). It runs fully reproducibly on CPU.

### Candidate 2 (rank 2): Covert-channel capacity left by a taint monitor against a compromised model
- **Question:** a compromised model that has read a secret (e.g., a balance or a 2FA code) cannot put it in a sink argument. How many bits can it still leak through *legal choices*: which permitted calls, their order, their count, their timing, choices among allowed recipients, or triggering errors?
- **Experiment:** for each task, compute log2 of the number of distinguishable permitted traces observable by an external party. That gives an upper bound on channel capacity in bits per task. Then demonstrate concrete encoders and decoders. Then measure how mitigations reduce bits: canonical ordering, a fixed trace shape or padding, batching, CaMeL-style STRICT control-dependence tainting, and PREVIEW-COMMIT. Report the utility cost of each mitigation.
- **Metrics:** bits per task leaked (bound and achieved), and benign task success under each mitigation.
- **Why new:** CaMeL, Conflux, APPA and multi-CaMeL all list covert or side channels as open or out of scope. Only anecdotal one-bit demonstrations exist. A quantitative capacity measurement for agent monitors appears absent.

### Candidate 3 (rank 3): Taint granularity vs false denials (the precision frontier)
- **Question:** how much benign utility is lost purely to *conservative* taint? Compare:
  - context-level taint (FIDES)
  - value-level taint (CaMeL)
  - field- or substring-level taint
  - authenticated-provenance or schema-bounded declassification (APPA, Conflux)

  Measure this on the same tasks with the same policies.
- **Experiment:** replay ground-truth benign traces and generated "in-the-loop" tasks, where untrusted data must legitimately drive an action (e.g., pay the IBAN in this bill), through each granularity.
- **Metrics:** false-denial rate; the number of human endorsements needed (PRUDENTIA's HITL load); and worst-case ASR from Candidate 1, to show that the finer granularity does not reopen attacks.
- **Caveat:** partially done. Conflux reports 0 vs 35 false denials on its own fixtures, and PRUDENTIA reports HITL load. The novelty is a controlled cross-design comparison plus the worst-case ASR pairing. That is a smaller claim than Candidates 1 or 2.

**Recommended path:** Candidate 1 first. It produces the harness, the policy tiers and the trace enumerator that Candidates 2 and 3 reuse. Candidate 2 is the most likely to be a striking, citable result.
