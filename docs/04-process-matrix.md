# Phase 4 · Process and evidence matrix

**Fact — Source and limits.** The approved [scope](00-decisions.md) selects Automotive SPICE 4.0. The [VDA QMC publications page](https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/) also lists 4.1. This design stays on 4.0. Clause numbers and identifiers below refer to the English [4.0 assessment model](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=1) dated 29 November 2023. The document distinguishes information items from the work products a project uses in [§3.3.2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=25).

**Proposal — How to read the matrix.** Each linked clause and BP number is a source locator. The gate, records, checks and decisions are original Teamingneers proposals. In a process row, **1** means BP1 of that process, **2** means BP2 and so on. Each label covers its complete paragraph or table. These are evidence candidates, not an assessment result. The [engineering design](04-engineering.md) defines the gate logic and the [process profile](04-process.json) carries the same identifiers for offline use.

## Stage and process coverage

**Proposal — Operational matrix.** Treat every relationship as navigable in both directions. Record a disposition for every selected practice even if the triggering event never occurs. Never fabricate an incident or receipt. Each receipt identifies recipient, revision, decision and time. In this pilot the one engineer may receive all notices, with that limitation visible.

| Source · proposed checkpoint | Proposed work products by BP number | Proposed automated check | Human judgment |
|---|---|---|---|
| [SYS.1 §4.3.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=34) · G0 | **1** stakeholder interview note · **2** signed intent · **3** impact of changed input behavior · **4** need-status receipt | Need ↔ stakeholder source and version. Flag omitted actors and silent edits. | Set the educational boundary and accept the scenario. |
| [SYS.2 §4.3.2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=36) · G1 | **1** functional obligations · **2** priority list · **3** timing feasibility · **4** vehicle-context assumptions · **5** need coverage · **6** agreed scope receipt | Require condition, observable result, unit, tolerance and method where relevant. Compare linked values. | Resolve ambiguous triggers and confirm completeness. |
| [SYS.3 §4.3.3](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=38) · G2 | **1** system boundary diagram · **2** input-to-output sequence · **3** timing budget and critical traits · **4** allocation report · **5** architecture decision receipt | Link each system behavior to an element. Match signal types, units and order to the ICD. | Review allocation, special characteristics and assumptions about hardware. |
| [SYS.4 §4.3.4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=40) · G3 | **1** wiring scenario · **2** selected interfaces · **3** assembled virtual system and events · **4** interface trace · **5** integration summary receipt | Bind integration order, adapters, ICD revision, injected events and observations. Test wrong ordering. | Judge whether the simulated boundaries support the claim. |
| [SYS.5 §4.3.5](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=43) · G3 | **1** acceptance scenarios · **2** release case list · **3** output traces · **4** obligation ledger · **5** system result receipt | Match each system criterion to its exact scenario and actual transitions. Compare two clean replays. | Accept system behavior only within the simulated envelope. |
| [SWE.1 §4.4.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=45) · G1 | **1** controller obligations · **2** priority groups · **3** boundary analysis · **4** clock assumptions · **5** allocation review · **6** agreed software scope receipt | Trace to system requirements and a provisional architecture. Recheck at G2. Compare time units and ranges. | Resolve simultaneous inputs and invalid-state behavior. |
| [SWE.2 §4.4.2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=47) · G2 | **1** controller and clock diagram · **2** state transitions · **3** algorithm trade-off note · **4** allocation matrix · **5** design receipt | Check requirement-to-component paths, typed ports, complete transition guards and dependencies. | Choose interfaces and reject unintended coupling. |
| [SWE.3 §4.4.3](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=49) · G2→G3 | **1** function contracts · **2** processing algorithm · **3** C source · **4** symbol map · **5** implementation review receipt | At G2 validate contracts and order. Then map C symbols to LLD, architecture and obligations. Reject undeclared interfaces. | Inspect semantic conformance and authorize protected integration. |
| [SWE.4 §4.4.4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=51) · G3 | **1** unit checks · **2** boundary fixture list · **3** assertion and coverage logs · **4** unit result links · **5** unit summary receipt | Join exact C units and LLD to unit cases, static diagnostics and results. Check the coverage inventory. | Inspect omitted or unsupported constructs and review findings. |
| [SWE.5 §4.4.5](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=52) · G3 | **1** integration scripts · **2** component behavior cases · **3** selected runs · **4** assembled software trace · **5** component outputs · **6** result map · **7** component summary receipt | Maintain separate component and integration verdicts. Check assembly order and actual port exchanges against design. | Review mocks and the evidence for interactions. |
| [SWE.6 §4.4.6](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=56) · G3 | **1** controller acceptance cases · **2** software release subset · **3** integrated executable results · **4** software obligation ledger · **5** result receipt | Join software requirements to executable tests and results. Check the software output without system adapter assumptions. | Review software-level sufficiency and deviations. |
| [SUP.1 §4.8.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=79) · G0–G4 | **1** conflict declaration · **2** QA checklist · **3** artifact inspections · **4** activity samples · **5** QA report · **6** corrective action log · **7** escalation receipt | Compare author and reviewer identities. Sample process deviations, link findings to retests, flag overdue actions. | Record the independence gap and any unavailable escalation authority. |
| [SUP.8 §4.8.2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=81) · G0–G4 | **1** controlled scope · **2** revision inventory · **3** repository policy · **4** edit authorizations · **5** baseline manifests · **6** status digest · **7** integrity report · **8** restore transcript | Reconcile Git, tag, object and journal digests. Verify backup recovery and missing members. | Choose configuration scope and approve every freeze. |
| [SUP.9 §4.8.3](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=83) · On finding | **1** failed trace · **2** causal analysis · **3** urgent action decision · **4** alert receipt · **5** repair task · **6** regression closure · **7** incident summary | Link failed observation to defect, affected versions, regression and disposition. Preserve retry count. | Confirm uncertain cause, urgency, notifications and closure. |
| [SUP.10 §4.8.4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=85) · On change | **1** change request · **2** risk and impact report · **3** authorization receipt · **4** affected-item map · **5** implementation comparison · **6** closure decision | Check authorization predates controlled edit. Compare scope to diff, affected evidence and retest. | Accept, defer or reject scope. Confirm closure. |
| [MAN.3 §4.9.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=89) · G0–G4 | **1** pilot charter · **2** gate plan · **3** feasibility note · **4** work log · **5** effort and machine budget · **6** skills gaps · **7** commitments · **8** calendar · **9** replan record · **10** progress report | Reconcile work, skills, capacity, dates and milestones. Flag missed estimates and blocked gates. | Adjust the plan, obtain commitments and acknowledge delivery risk. |

**Proposal — Sequencing.** Agree the item at G0. Develop a provisional system boundary before allocating software requirements at G1. Recheck them when design is approved at G2. Any conflict reopens G1. Plan verification alongside each left-side artifact. Execute unit, component, software integration, software acceptance, simulated system integration and system acceptance before G3. A shared trace may support several claims only if the distinct criteria, scopes and observations are explicit. G4 is a project release gate. Stakeholder validation and release packaging are project activities. No additional assessed processes are silently added.

## Source identifier cross-check

**Fact — Output information item identifiers.** Each row refers to the output table of the identically named linked 4.0 process clause above. The identifiers below are a process-level index. They do not imply a one-to-one correspondence to files or BP numbers.

| Process | Source identifiers |
|---|---|
| SYS.1 | 15-51, 13-52, 17-00, 17-54 |
| SYS.2 | 17-00, 17-54, 15-51, 13-51, 13-52 |
| SYS.3 | 04-06, 13-51, 13-52, 15-51, 17-57 |
| SYS.4 | 08-60, 06-50, 03-50, 08-58, 15-52, 13-51, 13-52, 11-06 |
| SYS.5 | 08-60, 03-50, 08-58, 15-52, 13-51, 13-52 |
| SWE.1 | 17-00, 17-54, 15-51, 13-51, 13-52 |
| SWE.2 | 04-04, 13-51, 13-52, 15-51 |
| SWE.3 | 04-05, 11-05, 13-51, 13-52 |
| SWE.4 | 08-60, 03-50, 08-58, 15-52, 13-51, 13-52 |
| SWE.5 | 08-60, 06-50, 03-50, 08-58, 15-52, 13-51, 13-52, 01-03, 01-50 |
| SWE.6 | 08-60, 03-50, 08-58, 15-52, 13-51, 13-52 |
| SUP.1 | 16-50, 18-52, 18-07, 13-52, 13-18, 13-19, 14-02 |
| SUP.8 | 18-53, 01-52, 16-03, 13-08, 14-01, 15-56, 13-51, 06-52 |
| SUP.9 | 13-07, 15-55, 15-12 |
| SUP.10 | 18-57, 13-16, 13-51 |
| MAN.3 | 08-53, 08-54, 14-10, 13-52, 13-16, 13-51, 14-02, 18-52, 08-56, 14-50, 15-06 |

## Capability evidence for every process

**Fact — Rating distinction.** Level 3 is called *Established* in [§5.4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=105). For each process, [§3.2.4, Table 20](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=23) calls for fully achieved PA 1.1, 2.1 and 2.2, and largely or fully achieved PA 3.1 and 3.2. [§3.3.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=24) describes assessment indicators. A product KPI percentage is not a capability rating.

**Proposal — Generate one evidence record per process and attribute.** The 16 processes have 80 review positions. Each starts unassessed. The system reports missing, present, stale or disputed evidence. The assessor owns the rating. No quantitative management system is included.

| Fact · source anchors | Proposal · what the factory does | Proposal · retained evidence | Proposal · human work |
|---|---|---|---|
| [PA 1.1 §5.2.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=100), GP 1.1.1 | For each intended outcome, join executed tasks to accepted artifacts and observed results. Flag uncovered outcomes. | Outcome, BP references, selected output IDs, actual evidence, contradictions | Decide whether the process actually accomplished its purpose. |
| [PA 2.1 §5.3.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=101), GP 2.1.1–6 | Collect objective and approach, schedule work, compare skills and machine needs with availability, monitor actuals and handoffs. | Process plan, estimates, allocations, interface receipts, variance, adjustments and follow-up | Commit capacity, judge feasibility and authorize replanning. |
| [PA 2.2 §5.3.2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=104), GP 2.2.1–4 | Enforce content criteria, access and retention policy, unique revision control, review and correction history. | Templates, baseline, diff, checklist results, review comments, decisions and corrected revision | Assess technical quality and accept or return work. |
| [PA 3.1 §5.4.1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=106), GP 3.1.1–4 | Version the common workflow, permitted tailoring, roles, competence needs, infrastructure and review methods. | Standard process release, role descriptions, qualification checks, resource profiles and monitoring instructions | Own the common process and approve changes after evaluating usefulness. |
| [PA 3.2 §5.4.2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=108), GP 3.2.1–4 | Resolve a project version, record assignments, verify actual skills and tools, compare execution against plan. | Effective process digest, tailoring decisions, competence gaps, readiness receipts, deviations and improvement requests | Confirm readiness, investigate departures and decide which lessons change the standard process. |

**Proposal — Operating cadence.** Before starting each process, record its objective, work package, dependencies, owner, skill evidence, effort and deadline, inputs, tools and exit checks. At each completion or hold, compare actuals with the plan. On missing capacity, changed scope or forecast delay, open an adjustment with reason, alternatives, owner and due date. Keep the old plan, record human acceptance and check the effect at the next gate. A local inbox receipt proves delivery only.

**Proposal — First-run log.** Append project, process, work package, candidate, event, UTC time, active duration, wait duration, finding ID, rework cause and plan revision. Report elapsed cycle time from start to acceptance, active time separately, distinct confirmed defects by discovery and origin, and rework as returns to an earlier accepted stage with effort. Count repeated failures under the same incident once as a defect.

## Independence and use of sources

**Fact — Explicit gap.** [SUP.1 §4.8.1, outcome 1 and BP1](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=79) addresses objective QA free of conflicts. The pilot has no independent human reviewer. Its sole engineer also has no separate management escalation authority. See [SUP.1.BP7](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=80) for the escalation reference.

**Proposal — Compensating controls.** Require an evaluated second model and separate prompt, deterministic checks, recorded rationale, signed exception and an open independence gap. Route escalations to a visible hold. Do not relabel a same-person decision as independent. An assessor decides whether these measures are acceptable. If independence is mandatory for the requested release, block it.

**Fact — Publication terms.** The [VDA copyright notice, p. 2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=2) places restrictions on redistribution and commercial incorporation of detailed descriptions.

**Proposal — Commercial boundary.** Keep source locators and original engineering rules separate from source text. Do not bundle the PAM or licensed excerpts in the pilot. Confirm permissions before importing protected content or distributing a commercial pack.
