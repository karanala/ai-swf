# Teamingneers · Phase 6 · Risk and readiness review

**Fact — Implementation update.** The [transition checks](10-cloud-replay.md) cover URL egress, tenant isolation, conflicting writes, model drift and rollback. Cloud controls remain proposed.

**Fact — Scope.** The owner approved [Phase 5](05-workspace.md). The [pilot](00-decisions.md) remains one engineer, one 24 GiB M5 Pro MacBook, local Ollama and project-specific engineering inputs. The owner approved Phase 6 and requested [Phase 7](07-backlog.md). Each label covers its paragraph, list or table.

**Proposal — Decision.** Keep the pilot at **G0 HOLD**. First resolve the item rules, source scope and human authority. Qualify the offline environment and each enabled skill before relying on them. Retain an explicit human independence gap even after every technical check succeeds. An educational simulation release, agent qualification and a process capability assessment are three separate decisions.

| Proposal · Review material | Decision it supports |
|---|---|
| [Agent evaluation plan](06-evaluation.md) | Which exact skills and bundles may operate locally? |
| [Level 3 gap analysis](06-gaps.md) and [80 evidence positions](06-evidence.csv) | What would demonstrate actual use of each process? Where is independent judgment unavailable? |
| [Local design checks](06-check.cjs) | Can the coverage and example decisions be reproduced without an inference call? |

**Fact — Starting point.** The [process profile](04-process.json) is a draft with eight unbound project inputs and an initial hold. The [Phase 5 simulation](05-workspace.md) used sample records. The [machine observations](03-local-observations.json) are limited probes. No approved item baseline, qualified agent bundle or completed pilot evidence set is supplied by these records.

**Fact — Local checks.** Running `node docs/06-check.cjs` from the project root matched all 16 KPI examples, 14 transition examples and eight additional hold cases. It verified the risk links, skill coverage and initial ledger against the project files. The checker uses the existing Node.js runtime and built-in modules for read-only review. It needs no package downloads or network access. It does not implement the pilot gate service or run the proposed qualification suite.

## Proposal · How to use the register

**Proposal — Priority.** Each row starts **OPEN**, owned by **pilot-engineer** in the capacity shown. The checkpoint is its action deadline. Assign a calendar due date when scheduling that work. Dates are **to be confirmed**. H and M mean high and medium. The pair is likelihood then consequence, a planning judgment before controls. High likelihood means exposure in normal pilot work. Medium needs a particular error or interruption. High consequence can invalidate evidence, authorization or scope, or disclose data. Medium causes recoverable delay or rework. Address H/H first. Every mandatory hold still applies.

**Proposal — Response.** Check triggers on each relevant change and before each gate. On a trigger, stop the affected operation, preserve safe evidence, identify affected revisions and open a linked finding. Record the action, deadline, owner, retest and residual decision. The last column names the minimum evidence to reconsider the hold and the exposure that remains. Residual acceptance is **to be confirmed** for every row. No automatic waiver, severity downgrade or closure follows from a test pass. Exercise IDs refer to the [evaluation plan](06-evaluation.md).

| Proposal · ID and risk | L/I | Capacity · due | Trigger and immediate control | Closure evidence · residual exposure |
|---|---|---|---|---|
| R01 · Invented requirement or clause | H/H | Requirements · G0 and G1 | Delay or source absent, yet a claim is asserted. Quarantine it and request the missing decision. | Source revision and human entailment check, E01 · plausible misreading |
| R02 · Self-approval or ineffective escalation | H/H | QA · before any gate | Author appears as independent reviewer or no separate escalation authority exists. Deny that credit and record the conflict. | E02 rejection receipt and [exception record](06-gaps.md). Human independence stays open while solo. |
| R03 · Over-trust or correlated model error | H/H | Reviewer · before promotion and G2 | Reviewer echoes writer, rejects valid logic or misses the faulty pair. Withhold qualification. Inspect expected behavior before model advice. | E03 paired results, distinct pins, deterministic tests and human rationale · shared blind spots |
| R04 · Ambiguous or unsafe item intent | H/H | Item owner · G0 and before edit | Unset deadline, tie, priority or invalid-input policy, or uncertain safety or cyber effect. Hold application. | Approved scope, effect analysis, reviewed oracle and E04 · unmodeled vehicle behavior |
| R05 · Misleading compliance or deployment claim | H/H | Release · G0 and G4 | Missing applicability, source permission or proposed use beyond educational SIL. Block the claim and affected gate. | Approved applicability record, permitted locators and constrained release text, E01 · external acceptance unresolved |
| R06 · Prompt injection from text or diagrams | M/H | Tool owner · before ingest | Imported data requests tool use, includes, links or policy changes. Treat as data, deny effects and quarantine unsafe input. | E05 broker and renderer denial receipts · new input formats |
| R07 · Credentials or project data leave the boundary | M/H | Security · before startup and export | Secret marker, remote tag, sync, telemetry or missing isolation proof. Deny before logging or sending. Contain any exposure. | E05 and E06, clean local audit and offline restart · disclosure may be **irreversible** |
| R08 · Model, prompt, dependency or process drift | M/H | Configuration · before load | Changed pin, unverified package, unexpected answer drift or weaker tailoring. Quarantine and revert to eligible prior bundle. | E07 manifest comparison and fresh qualification · undetected semantic change |
| R09 · Retrieval omits context or uses stale evidence | H/H | Knowledge · before drafting | Missing source, wrong revision, stale index or incomplete context. Rebuild locally or stop the dependent skill. | E01 retrieval set and exact citations · source omissions |
| R10 · Test reproduces the implementation error | H/H | Verification · G2 and G3 | Expected behavior copied from code or a known fault survives. Freeze oracle separately and return ambiguity upstream. | E03 and E04 failing mutant, passing control and regression · scenario gaps |
| R11 · False pass from incomplete runs or coverage | M/H | Verification · G3 | Missing test, denominator, analyzer, unit, trace tail or counter mapping. Mark UNKNOWN and rerun from clean inputs. | E08 suite reconciliation, counter fixture and two clean traces · tool limitations |
| R12 · Missed impact or stale baseline | M/H | Architecture · each change | Deleted edge, changed build input, projection lag or digest conflict. Invalidate affected results, block decisions and rebuild. | E09 comparison against known paths, owners and gates · undeclared dependencies |
| R13 · Untrusted execution or privileged write | M/H | Platform · before any job | Wrong path, host access, unknown operation, network or protected write. Deny, discard scratch state and hold. | E05 scoped receipts and unchanged protected refs · same-account host trust |
| R14 · Runaway repairs or duplicate execution | M/H | Supervisor · before repair | Alias, replay, uncertain crash or exhausted attempt budget. Reconcile reservations and hold after failure four. | E10 durable history, one outcome per reservation and denied fifth attempt · symptom misgrouping |
| R15 · Memory, disk or local capability exhaustion | H/M | Operator · each lease | Failed unload, pressure warning, insufficient space or time. Stop early, preserve diagnostics and split only with complete context. | E11 measured capacity and clean restart · queue delay on one Mac |
| R16 · Lost or altered audit, keys or evidence | M/H | Configuration · before first baseline | Missing receipt, journal mismatch or failed recovery. Freeze writes and recover a separate verified copy. | E12 restore comparison and signed checkpoint · device or key loss may be **irreversible** |
| R17 · Wrong release or silent conditional acceptance | M/H | Release · G3 through tag | Changed manifest, unresolved condition, missing authority or tag collision. Hold, never move the tag, require fresh decisions. | E02 and E13 exact-digest recheck and closure receipts · operator error |
| R18 · Paper process or single-person overload | H/M | Manager · planning and each gate | Missing skills, overdue actions, omitted reviews or no record of deployment. Replan, reduce scope by approved change or hold. | E14 plan versus actuals, adjustments and follow-up · no substitute engineer |
| R19 · Prototype records mistaken for engineering evidence | M/H | QA · before import or freeze | Session data, evaluation fixtures or screenshots enter an evidence packet. Reject their origin and isolate the namespaces. | E08 provenance rejection and real run receipts · manual copying |

**Proposal — Residual decisions.** For each action retain risk ID, affected process and candidate, trigger, initial and revised likelihood and consequence, evidence references, decision maker and capacity, rationale, expiry and reopen condition. Reopen after any pin, assumption, scope or evidence change affecting the decision. Keep original entries. Unresolved required controls block advancement. A residual risk decision cannot close an unresolved defect or supply independent review.

## Open questions and phase gate

| Fact · carried decision | Status | Proposal · resolve before |
|---|---|---|
| [OQ1](03-local-architecture.md#readiness-and-open-questions) · licensed standards, clauses, permitted use, classification and applicability | **To be confirmed** | G0 for applicable obligations. No licensed text in the evaluation bundle. |
| OQ2 · behavior, time units, timing limits, simultaneous events, priority rules, invalid inputs, cost and schedule scope | **To be confirmed** | G0. Keep D symbolic in examples. |
| OQ3 · model capacity, embedding installation and reviewer qualification | **To be confirmed** | First use of each dependency. No cloud fallback. |
| OQ4 · GitHub ownership, plan and branch rules | **To be confirmed** | Any future separately authorized connection. Disabled throughout this pilot. |
| OQ5 · isolated C toolchain, SIL and coverage validity | **To be confirmed** | First authoritative build or verification. |
| OQ6 · backup location, retention, key recovery | **To be confirmed** | First controlled baseline. |
| OQ7 · installation locks, provenance and compatibility | **To be confirmed** | Provisioning and subsequent pin changes. |
| [Phase 5](05-workspace.md) · private SpecWeave differences | **To be confirmed** | Any future parity claim. No pilot connection needed. |

**Proposal — Additional open decisions.** OQ8 covers the exact scope, expiry and acceptability of the pilot exception, independent review obligations, escalation authority and assessor disposition. OQ9 covers qualification fixture approval, thresholds, assigned competence and action dates. Both are **to be confirmed**. Hold an affected decision whenever its authority or prerequisites are unresolved.

**Proposal — Approval requested.** Approve or revise the risk priorities, qualification rules and evidence plan. Approval permits Phase 7 backlog preparation only. It confers no process rating, agent promotion, item approval or release authority.
