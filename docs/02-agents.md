# Phase 2 · Agent and skill catalogue

**Fact — Implementation update.** The [runtime record](09-project-workflow.md#fact--inference-and-state-contracts) distinguishes the two actual model roles, guided generation and advisory chat from the planned agent catalogue.

**Fact — Scope.** [Phase 0](00-decisions.md) requires local Ollama, one large model at a time, a single engineer, human-controlled gates and escalation after four failed attempts on the same problem. Each label applies to the complete paragraph, table or example. Return to the [architecture](02-architecture.md).

**Proposal — Use roles as permission boundaries.** A deterministic supervisor schedules small, named skills. Roles need no permanent processes or individual models. Use models for drafting and explanation. Assign checks, execution, counters, gates and release verification to deterministic code. Split the writer, reviewer and runner so that a generated change cannot validate or authorize itself.

## Skill catalogue v0.1.0

**Proposal — Version contract.** Each row defines an initial skill at version 0.1.0. Its stable name and version resolve to a reviewed manifest with input and output schemas, tool allowlist, validation checks, examples, evaluation fixtures, prompt and model pins where applicable, time and resource limits, and escalation reasons. An unpinned or unevaluated skill cannot run. All engineering outputs are proposals until accepted through the command boundary.

**Proposal — Tool key.** Read means scoped Git and cited knowledge access. Draft returns a restricted patch. Trace queries the graph. Check invokes approved rules. Run invokes a sandbox profile. Record submits results for validation. Route requests a task assignment. Each row permits only the listed operations, with read access limited to its inputs.

| Proposal · Role and skill | Input → output | Tools | Required check and example |
|---|---|---|---|
| Requirements author · need.draft | Need, KPI intent → requirement drafts | Read, Draft | Identify missing thresholds. Ask for measurable thresholds. |
| Decomposer · need.split | Parent requirement → children and traces | Read, Trace, Draft | Parent exists, no cycle. Link children to the source obligation. |
| Architect · design.allocate | Requirements → HLD, ICD, LLD and diagram source | Read, Trace, Draft | Check allocations and units. Define the clock input. |
| Design reviewer · design.review | Source, design, diff → cited findings | Read, Trace, Check, Record | Separate pinned model and prompt, no edit rights. Flag missing timeout precedence. |
| Coder · code.patch | LLD, ICD, finding → C patch | Read, Draft | Restrict paths and build checks. Preserve interfaces. |
| Test designer · test.spec | Approved behavior → cases, oracle and regression patch | Read, Trace, Draft | Expected output must cite the requirement. Check boundaries. |
| Test executor · test.run | Pinned build and tests → results and coverage | Run, Record | Check process exit, suite count and digests. Detect a skipped mandatory test. |
| Simulation operator · sim.replay | Scenario, clock and build → SIL trace | Run, Record | Match inputs and event order. Capture actual outputs. |
| Safety and cyber analyst · risk.triage | Change, context and risk sources → review request | Read, Trace, Record | Uncertain relevance holds application. Escalate an unknown failure effect. |
| Compliance checker · rule.evaluate | Locked process and candidate → rule results | Read, Check, Record | Missing source stays unresolved. Report a missing review. |
| Trace and impact analyst · trace.diff | Old and new revisions → paths, owners and stale evidence | Trace, Check, Record | Include deleted edges and build inputs. Locate every affected run. |
| Change-request manager · change.prepare | Finding, impact and diff → proposed change request | Read, Trace, Draft | Bind exact base and risk disposition. Request design reapproval. |
| Assignment agent · task.route | Affected items and routing policy → task request | Trace, Route | Preserve independence flags. Route a finding to the engineer. |
| Sign-off coordinator · gate.prepare | Discipline checks and open actions → decision packet | Read, Trace, Check, Record | Never issue a verdict. Surface an unmet condition. |
| Release manager · release.prepare | Frozen manifest and decisions → tag plan | Read, Check, Record | Recheck digest and scope. Refuse a changed candidate. |
| KPI monitor · metric.evaluate | Locked KPI and observations → verdict or unresolved result | Read, Check, Record | Verify source, units and denominator. A missing sample blocks passage. |

**Proposal — Worker result.** Return job and incident IDs, skill pin, base digest, structured outputs, citations, validations, uncertainties, proposed next action and evidence references. Broker-supplied identity and measured results take precedence over fields asserted in model text. Revalidate paths, types, permissions and freshness before accepting any result.

## Supervisor and tools

**Proposal — Control sequence.** Validate the request, pin inputs, evaluate permissions, enqueue, grant a bounded lease, run the worker, validate its output, then record a result, gate request or human hold. A failed check creates or updates a finding. A confirmed failure routes to the first incorrect requirement, design, code or test artifact. Require a regression case. Escalate an uncertain diagnosis. The detailed KPI state machine belongs to Phase 4.

**Proposal — Four-attempt rule.** Persist a stable incident ID keyed initially by item, violated obligation and normalized symptom. Correlate duplicate findings across retries, revisions and agents. Reserve an attempt atomically before each authorized repair and verification cycle. The initial observation opens the incident. Each unsuccessful repair, timeout or invalid result consumes one attempt. Duplicate deliveries replay the recorded outcome. An ambiguous crash holds for reconciliation. On failure four, disable scheduling for that incident and present the history to the engineer. No automatic reset, renaming or fifth retry.

**Proposal — Provisional budgets.** Start with one model lease and one sandbox job at a time, executed sequentially. Queue embeddings behind the active model. Bound a model invocation to five minutes and a build or SIL job to ten minutes, with a 30-minute active-work ceiling per incident. Pause waiting for the human. Enforce per-job memory, disk and output caps through a required machine profile. Missing limits or exhausted resources block execution. Calibrate these proposed budgets in Phase 3. Stop early when local capability is insufficient. Never switch to a hosted model.

**Proposal — Tool interface.** Use typed local request handlers behind one broker, with an optional future MCP transport. Each call declares the job, project, candidate, granted operation, bounded parameters, deadline and unique request ID. Resolve credentials in the adapter only. Return structured data, diagnostics, provenance and a receipt. Reject unrecognized arguments and destinations. Keep the human decision endpoint outside every worker tool list.

| Proposal · Port | Example operations | Scope restriction |
|---|---|---|
| Repository | read revision, compare, submit patch | No arbitrary Git commands. Protected integration and release tagging use human commands only. |
| Graph and documents | neighbors, impact, search, cite, render | Apply project, revision and source access filters. Render from approved templates. |
| Local CI | build, lint, analyze, test, collect coverage | Fixed profiles, immutable inputs and isolated scratch space. No worker shell interface. |
| Simulator | prepare, execute, collect, stop | Approved harness, declared inputs and bounded clock. No device access in pilot. |
| Evidence and rules | store result, verify digest, run named check | Append within job scope. No evidence replacement or rule installation. |
| Jobs and events | enqueue, lease, acknowledge, replay | Supervisor owns scheduling and retry counters. Workers cannot spawn privileged work. |
| Model | acquire, infer, embed, release | Local endpoint and pinned model only. Unload before switching models. |
| Repository hosting | compare remote, prepare review, synchronize authorized refs | Replaceable GitHub adapter. No model or raw audit uploads. |
| Assignment | resolve owner, submit task, notify | Local inbox only. Future chat, mail and ticket transports remain disabled. |

**Proposal — Routing.** On a revision event compute impact, select eligible roles, filter by competence and authorization, then consider ownership, review independence, workload and escalation policy. In the pilot send every task or blocked-role notice to the one engineer. Do not mark an ineligible independent review fulfilled. Record the routing reason and deduplicate notifications by task and revision.

## Trust and change controls

**Proposal — Isolation.** Treat repository text, retrieved documents, webpages, model replies and tool output as untrusted data. Separate instruction templates from quoted evidence. Deny network, host credentials, arbitrary paths, executable pack content and access to the main working tree from jobs. Block path escapes and unapproved commands. A document asking to bypass a gate is a finding, never an instruction.

**Proposal — Audit.** Scan before sending or recording prompts, outputs, diffs, tool arguments and streams. Refuse credential-bearing content before persistence. Record sanitized full exchanges and tool receipts with actor, timestamps, versions, decisions and correlation IDs. For blocked content record only the rejection category and safe metadata. Never retain raw credentials. A missing audit receipt blocks acceptance.

**Proposal — Evaluation gate.** Pin model digest, inference settings, prompt, skill, tools, rules and test fixtures together. Before any change, replay each affected row's example, a malformed input, a missing citation, a stale revision and an attempted privilege escalation. Compare against the previous accepted version. Require deterministic checks and human approval to promote. Keep the prior bundle available for rollback. Phase 6 defines the full evaluation plan.
