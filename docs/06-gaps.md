# Phase 6 · Automotive SPICE Level 3 gap analysis

**Fact — Assessment boundary.** [Phase 0](00-decisions.md) selects Automotive SPICE 4.0, one engineer and five process attributes. [Phase 4](04-process-matrix.md) identifies 16 processes. The [prototype](05-workspace.md) contains illustrative decisions and simulated results. These records do not establish actual process capability. Every label covers its whole paragraph, table or list.

**Fact — Target.** The 4.0 model calls Level 3 *Established* in [§5.4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=105). For each process, [§3.2.4, Table 20](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=23) gives Fully for PA 1.1, 2.1 and 2.2 and Largely or Fully for PA 3.1 and 3.2. A KPI pass fraction cannot determine those ratings. Levels 4 and 5 are outside the brief.

**Proposal — Current disposition.** Leave all 80 [evidence positions](06-evidence.csv) **UNASSESSED**. The draft material provides a starting point for defining the process. The strongest unresolved issues are independent QA, actual deployment, human competence and execution evidence. Keep readiness and assessment separate. Do not issue a platform-wide capability score.

## Proposal · Attribute review

**Fact — Starting artifacts.** Available material includes a [draft process and controls](04-process.json), [practice and evidence proposals](04-process-matrix.md), [local model probes](03-local-observations.json) and [screen designs](05-workspace.md). The project bindings in the process profile remain unset. The following locators refer to the public 4.0 model. All gap judgments and checks are proposals.

| Fact · attribute and source | Proposal · gap and factory check | Proposal · engineer supplies or decides |
|---|---|---|
| PA 1.1 · [§5.2.1, GP 1.1.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=100) | Examples alone leave actual outcomes unproven. Link each outcome to the relevant BP references, performed task, exact work product and observation. Flag missing and contrary evidence. | Explain the achieved outcome, review technical sufficiency and retain exceptions. Sample the original failure and corrected behavior. |
| PA 2.1 · [§5.3.1, GP 2.1.1–6](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=101) | Budgets exist. Process commitments and actual adjustments remain unproven. Compare objectives, work packages, availability, dates, resources and handoff receipts with actuals. | Commit time, competence and interfaces. Review variance at holds and gates. Record decisions, revised plan and follow-up effect. |
| PA 2.2 · [§5.3.2, GP 2.2.1–4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=104) | A schema cannot demonstrate controlled use. Verify required content, identification, access, storage, retention, baseline digest, review and correction chain. | Set criteria per product type. Inspect a rejected revision, correction, review rationale and recovered copy where available. |
| PA 3.1 · [§5.4.1, GP 3.1.1–4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=106) | The common process remains a draft. Check each definition for sequence, interactions, permitted tailoring, competence criteria, resources and method for monitoring effectiveness. | Own a controlled standard version, review its suitability and approve amendments with reasons. |
| PA 3.2 · [§5.4.2, GP 3.2.1–4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=108) | No approved effective profile or demonstrated operation. Compare the deployed digest, actual assignments, competence, tool readiness and event sequence with the selected standard. | Explain tailoring, demonstrate actual preparation and use, investigate departures and decide on improvements. Keep unanswered deviations open. |

## Human independence and escalation

**Fact — Explicit gap.** The same engineer authors, reviews and owns sign-off. There is no independent human reviewer or separate management authority in the pilot. [SUP.1 §4.8.1, outcome 1 and BP1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=79) addresses QA independence and conflicts. [SUP.1.BP7](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=80) addresses escalation. Routing a message back to that engineer leaves both limitations visible. **An assessor decides whether the compensating controls are acceptable.** Assessor acceptance is **to be confirmed**.

**Proposal — Compensating controls for an educational pilot only**

1. Identify the one real actor and every capacity exercised. Compare actor IDs across contributions and decisions. Reject independent self-approval even after a role change. Keep the independent reviewer field empty and the gap open.
2. Require a separately qualified, read-only reviewer on a different pinned model and prompt. Give it the requirement, design and diff without the writer's conclusion. Preserve objections. Run deterministic schema, trace, compilation, static analysis, coverage, tests and SIL checks as applicable. Resolve disagreements with recorded evidence.
3. Before each decision record the scope, baseline digest, reviewer and check receipts, alternatives, unresolved risks, rationale, actor and time. Bind a signed, expiring pilot exception to the exact scope. Reconsider on any revision or new conflict. Never let this exception satisfy a required independent approval.
4. Escalate unresolved issues to a visible hold with owner, due date and history. Record unavailable management authority. Block the affected gate if independent review or escalation is required and unavailable, its applicability is unknown, or any control is missing. The pilot owner cannot override a mandatory hold.

| Proposal · Example at G4 | Result |
|---|---|
| Engineer also claims independent review | Reject that decision. Keep K13 unsatisfied. |
| Required independence unclear or no qualified second model | HOLD. No pilot authorization. |
| Independent human review required and unavailable | HOLD even with a perfect test suite and a signed exception. |
| Explicitly limited educational use, no independent decision required for this gate, complete controls and authorized exception | Permit consideration of owner authorization only. Recheck all due KPIs, actions and signatures. SUP.1 gap remains visible. |

## Proposal · From a process definition to evidence of use

**Proposal — Read the ledger.** Each row identifies one process and attribute, both clause locators, the process checkpoint, an evidence question and an open risk. The five questions per process supplement the [Phase 4 BP matrix](04-process-matrix.md#stage-and-process-coverage). They are sampling prompts, never substitutes for full coverage. Use the profile's edition and source URL to resolve the clause columns. Treat G0–G4 as recurring, and start planning before the first applicable checkpoint.

1. **Proposal — Define.** Maintain a common version covering all 16 process definitions. Bind outcomes, practices, interfaces, review criteria, training needs, resources, templates and monitoring. Review purpose and completeness manually. Record a signed process release separate from product baselines.
2. **Proposal — Tailor.** At project setup select the approved SIL harness and add a boundary trace. Reject removal of controls, relaxed targets, self-approval, network access or retry changes. Record base, patch, impact, reason, scope, owner, expiry, decision and effective digest. Recheck downstream evidence when that digest changes.
3. **Proposal — Deploy.** Before each work package verify the actual role, skill evidence, offline environment, time allocation, inputs and checks. At completion compare expected steps, handoffs and evidence against observed events. Require all five attributes to use the same process identity and applicable revision.
4. **Proposal — Monitor.** Log active and waiting time separately, elapsed cycle time, distinct confirmed defects by origin and discovery, and rework effort on returns. Review missed milestones, incomplete inputs and deviations at every gate. Preserve old plans. Assign corrective action, record the effect at the next review and feed lessons into a reviewed common-process change. Exclude quantitative management.
5. **Proposal — Inspect.** Create a dated local working copy of the ledger per review. Add immutable evidence references to revision, run, record and decision IDs. Use MISSING, PRESENT, STALE or DISPUTED for availability. Preserve contradictions and identify the next action. For an event that never occurred, record that fact and leave the evidence gap explicit. Do not stage a fictitious incident. Leave assessment to an assessor.

**Proposal — First sample.** For SWE.4, follow the project regression from the required outcome through its planned test budget and selected fixture to the reviewed C and test revisions. Compare the common coverage rules with the actual tool pins, raw counters and retained runs. Check the regression fails on the old code and passes on the correction. Inspect linked SUP.9 and SUP.10 records if triggered. A sample cannot settle the other process positions.

**Fact — Remaining boundaries.** [OQ1–OQ7](03-local-architecture.md#readiness-and-open-questions) remain open where unresolved. Licensed clauses and item applicability are **to be confirmed**. No claim is made for ISO 26262, ISO/SAE 21434, AUTOSAR or MISRA C. Return to the [Phase 6 decisions](06-risk-register.md#open-questions-and-phase-gate).
