# Teamingneers · Phase 4 · Compliance and engineering decisions

**Fact — Status.** The owner approved [Phase 3](03-local-architecture.md). The pilot is one local educational automotive simulation in C with one engineer. The owner approved Phase 4 and requested [Phase 5](05-workspace.md). A label covers its paragraph, table, diagram or example. The [approved quality targets](00-decisions.md) are project choices.

**Proposal — Release rule.** Permit an educational pilot tag only for the exact frozen candidate after every applicable KPI passes on current evidence, every required decision is recorded and no blocking action remains. Keep the assessment of each process separate. A successful simulation cannot confer an Automotive SPICE rating or authorize deployment to a vehicle.

| Proposal · Review material | Purpose |
|---|---|
| [Process matrix](04-process-matrix.md) | Source clauses, practice references, work products, evidence and human work for each selected process and attribute |
| [Machine-readable process profile](04-process.json) | Common controls, gate inputs, KPI definitions, tailoring proposal and unresolved project bindings |
| [Execution and SIL contract](04-execution.md) | State transitions, defect routing, simulation interface and replay |
| [Decision examples](04-cases.json) | Synthetic gate and retry cases for checking the design |

## Source decisions by stage

**Fact — Sources.** The [approved scope](00-decisions.md) selects Automotive SPICE 4.0. The [matrix](04-process-matrix.md) supplies the exact clauses for every process ID used below. Licensed document availability, applicable editions and item classifications are **to be confirmed**. No verified clause is asserted for ISO 26262, ISO/SAE 21434, AUTOSAR or MISRA C.

**Proposal — Applicability register.** Treat the following as questions for review. F means ISO 26262:2018, C means ISO/SAE 21434:2021, A means AUTOSAR Classic and M means MISRA C. Every letter denotes a candidate source with applicability and clause **to be confirmed**. The checks below are internal engineering controls.

| Stage | Source anchors in matrix | Candidate sources | Automated evidence | Engineer decides |
|---|---|---|---|---|
| Item and scope | SYS.1, MAN.3 | F, C | Boundary, actor, asset, assumptions and KPI checklist | Intended use, exclusions, hazards, threats and required sources |
| System requirements | SYS.2 | F, C | Need links, contradiction flags, verification methods | Correctness, scope and completeness |
| System architecture | SYS.3 | F, C, A | Interface and timing allocation checks, dependencies | Fault effects, trust boundaries and representation of hardware |
| Software requirements | SWE.1 | F, C, A | Units, ranges, acceptance cases and trace comparison | Precise trigger, fail behavior and precedence |
| Software architecture and LLD | SWE.2, SWE.3 | F, C, A, M | State and signal checks, call boundaries and test design | Robustness, alternatives and coding restrictions |
| Implementation | SWE.3 | F, C, A, M | Build, identity, symbol and diagnostic reports | Code semantics, deviations and protected integration |
| Unit and component checks | SWE.4, SWE.5 | F, C, M | Test inventory, counters, static results and component behavior | Adequacy of cases, stubs and coverage mapping |
| Software integration and verification | SWE.5, SWE.6 | F, C, A | Interface exchanges and linked software verdicts | Completeness and environment limits |
| Simulated system integration and verification | SYS.4, SYS.5 | F, C, A | Repeated SIL traces and system-level KPI observations | Fidelity and remaining real-world uncertainties |
| Quality, changes and findings | SUP.1, SUP.8, SUP.9, SUP.10, MAN.3 | F, C, A, M as affected | Review trail, risk and change links, regression and restoration evidence | Urgency, impact, rationale and closure |
| Stakeholder acceptance, freeze and release | Project G3–G4 with SUP.1 and SUP.8 records | All selected sources | Scope-limited evidence index and decision reconciliation | Explicit pilot disposition and tag authorization |

**Proposal — Source workflow.** Record source title, edition, permitted use, clause, locator, reviewed digest, stage, affected artifacts, reviewer and decision. Separate pending, applicable and explicitly excluded with rationale. A missing or unreviewed mandatory source holds its gate. Absence of a licence never means exclusion. An optional external claim can remain unresolved if the human expressly bounds the educational exercise, authorizes that scope and excludes the claim from every report. Neither agents nor retrieval may fill in missing clauses. Apply the same mechanism to future domain packs. Their standards and clauses remain **to be confirmed**.

## Standard process and project tailoring

**Proposal — Compile one effective process.** Resolve core rules, approved automotive additions and a reviewed project patch in that order. Validate every check ID against an allowlist. Reject conflicts, unknown fields, unauthorized edits, expired exceptions and missing evidence definitions. Save the source versions, patch, impact, rationale, decision and resulting digest in Git. Agents, CI and the gate engine must all use the same digest. A proposed or partially bound profile cannot authorize an execution baseline.

**Proposal — Example.** Select the approved C harness and require an additional boundary trace. Keep all mandatory tests and coverage targets. Reject a patch lowering coverage, bypassing sign-off or marking an unknown requirement as passed. For a changed process, compare obligations, assess affected running projects, rerun fixtures and obtain a new baseline. Preserve old versions for replay.

**Proposal — Ready for review.** Each revision needs an owner, source, type, acceptance criteria, review checklist and a known impact set. Require one observable obligation per requirement. Flag multiple independent duties, undefined actors, ambiguous words, conflicting thresholds and missing units. Compare parent acceptance cases with the union of child obligations. Require a justified disposition for uncovered behavior. Human reviewers decide whether the wording is atomic, testable and complete.

**Proposal — Ready to baseline.** Check roles, reciprocal trace queries, units, legal transitions, interface compatibility and applicable source decisions. Verify signatures, declared functions, allowed dependencies and design-linked tests against the exact code. Human review covers semantic fidelity and any tool limitations. Record checklist, unresolved issues, required corrections, verdict, justification and time. Every baseline, safety-relevant or uncertain change and protected integration requires the engineer's explicit decision.

## KPI engine

**Proposal — Metric record.** Bind an ID, category, owner, scope, unit, observation source, comparator, threshold, tolerance, window, evaluation point, aggregation, rule revision and required evidence. A measurement includes the candidate, build, test revision, input and process digests, producer, time, result and evidence locator. Record thresholds at G0 and preserve all prior values. A proposed target change follows change control back to G0.

**Fact — Threshold source.** The 13 targets below come from [Phase 0, Q7](00-decisions.md). Their definitions and checkpoints are proposals. Each due target remains active at later gates.

| ID | Proposed metric and evidence | Target | First decision |
|---|---|---:|---|
| K01 | Baselined system and software requirements with valid verification plans, from trace links | 100% | G1 |
| K02 | Same requirement set with an accepted design path, from allocation graph | 100% | G2 |
| K03 | Mandatory test IDs with valid passing results, from locked suite and current run records | 100% | G3 |
| K04 | Reviewed executable statements hit, from validated counters and inventory | 100% | G3 |
| K05 | Required branch outcomes hit, from matching LLVM reports and inventory | 100% | G3 |
| K06 | Due evidence obligations with verified contents and matching digests, from gate checklist | 100% | Each gate |
| K07 | Required deterministic scenarios with identical normalized traces across two clean valid runs | 100% | G3 |
| K08 | Due mandatory artifacts missing required relationships, from typed graph | 0 | Each gate |
| K09 | Unresolved suspect links in scope, from change review log | 0 | Each gate |
| K10 | Compiler warnings across all expected compilation units, from complete clean build log | 0 | G3 |
| K11 | Unresolved critical static findings, from complete locked analyzer runs and reviewed dispositions | 0 | G3 |
| K12 | Open release blockers, from reconciled finding register | 0 | G3 |
| K13 | Due approvals missing or invalid for the target digest, from the signed decision journal | 0 | Each gate |

**Proposal — Evaluation semantics.** Derive expected IDs from approved scope before examining results. Compare exact sets and integer counts without rounding. Duplicates cannot boost coverage. Empty mandatory denominators, inconsistent repeated verdicts, missing units, unknown severity, corrupt evidence or stale results yield UNKNOWN. An authoritative completed check outside its target yields FAIL. An omitted planned case without valid evidence yields UNKNOWN and blocks. A measured zero requires a complete source. A valid passing value yields PASS. Show every reason even when several checks fail. No weighted score or model opinion can override a failed or unknown obligation.

**Proposal — Additional item metrics.** The fields below remain **to be confirmed** before G0. The engineer must select each applicable target or document an allowed exclusion. Cost and schedule become release constraints only when selected as item KPIs. Always log basic process metrics.

| Category | Proposed metric, source and comparator | Checkpoint |
|---|---|---|
| Functional | All approved event sequences match the project oracle. Include boundary and invalid inputs. | G3 SIL |
| Performance | Maximum absolute transition timing error in virtual milliseconds ≤ agreed tolerance, from event traces. Host runtime is separate. | G3 SIL |
| Safety | Count of violations of approved applicable safety constraints in the declared scenarios = 0. Scope and classification require human review. | G2 review, G3 evidence |
| Cybersecurity | Count of unresolved release-blocking asset and interface findings = 0 for the approved scope. | G3 and G4 |
| Cost | Cumulative approved costs in a named currency ≤ authorized ceiling, from cost ledger. | Milestones and G4 |
| Schedule | Actual readiness timestamp ≤ approved deadline in UTC, from gate journal. | Milestones and G4 |

## Freeze and sign-off

**Proposal — Resolve the approval order.** At each gate first validate its prerequisites and all previously due decisions. Request the current human decision only when ready. Append the decision and evaluate K06 and K13 including that decision before advancement. Do not require a gate to approve itself before it is presented. At G3 freeze the technical manifest and its digest. G4 signs that digest with the G3 record and adds final decisions without editing it. Recheck all due KPIs immediately before tagging.

| Proposal · Discipline | Minimum sign-off evidence |
|---|---|
| Requirements | Agreed need, requirement baseline, impact and verification coverage |
| System architecture | Boundary, system interfaces, allocation and simulation limitations |
| Software architecture | Component design, ICD, detailed behavior and decisions |
| Implementation | Exact C revision, reviewed diff, clean build and analysis |
| Verification and validation | Planned versus executed cases, coverage, repeats, observed outcomes and stakeholder acceptance |
| Quality assurance | Process checks, findings, separate agent review and explicit human independence gap |
| Configuration management | Verified manifests, change history, restore evidence and tag target |
| Functional safety and cybersecurity, separately when applicable | Reviewed applicability, sources, hazards or assets, measures, evidence and residual risk decisions |
| Release management | Prior decisions, open-action reconciliation, release scope, rollback record and authorized local tag |

**Proposal — Decision rules.** Record actor, capacity, contributors, timestamp, rationale, evidence, conditions and target digest for each discipline. Approved permits the next check. Approved with conditions holds the tag until each owner supplies closure evidence and receives a fresh decision. Rejected routes to rework. Track each risk, finding and action with owner, severity, due date and verified disposition. Never close an unresolved defect merely by accepting a risk. Preserve rejected candidates and superseded decisions.

**Proposal — One engineer.** The pilot exception in the [matrix](04-process-matrix.md) records the release owner's limited authorization in a separate field. It never satisfies an independent-review obligation. Missing compensating controls, required independence or an open blocker hold release. A successful release is labelled educational SIL only. No GitHub push or external notification occurs.

## Open questions and approval

**Fact — Outstanding.** [Phase 3 OQ1–OQ7](03-local-architecture.md#readiness-and-open-questions) remain **to be confirmed** where unresolved. These include licensed clauses, item targets, qualified reviewer, GitHub settings, C tools and coverage, recovery and installation locks. Project classifications remain open.

**Proposal — Phase 4 decision.** Approve the design, subject to G0 decisions on time units, simultaneous events, priority rules, invalid inputs, applicable safety and cybersecurity obligations, and cost and schedule scope. Approval permits Phase 5 design only. It does not approve a product baseline or release.
