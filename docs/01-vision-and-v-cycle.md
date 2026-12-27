# Teamingneers · Phase 1 · Vision and V-cycle

**Fact — Status.** The project owner approved Phase 1 and requested [Phase 2](02-architecture.md). The [decision record](00-decisions.md) captures the brief and approved scope. Each Fact or Proposal label covers its entire paragraph, table or diagram.

## Vision

**Proposal — Product promise.** Give one engineer a workspace where they can select a stakeholder need, follow it to running C code and a repeatable SIL result, and see exactly what still prevents release. After any change, show which evidence is stale and who must act.

**Fact —** One engineer works locally through Ollama. Humans control baselines, safety-relevant changes and sign-off. Agents cannot commit alone to protected branches.

**Proposal —** Follow the engineer’s own source through approved requirements, design, implementation and verification. Preserve every revision and finding.

**Proposal — Scope limit.** Deliver an educational simulation release only. Exclude vehicle deployment, hardware validation, certification, additional domain packs, hosted models and multiple human accounts from the pilot.

## Personas

**Fact — One human.** The engineer occupies all five perspectives. They share one identity, workspace, inbox and decision history.

**Proposal — Decisions the workspace must support**

| Perspective | Question the engineer needs to answer | Action |
|---|---|---|
| Developer | Which input caused the failure, and can I reproduce it? | Replay the scenario, inspect the diff and request a correction. |
| Architect | Which behavior or interface changes if I accept this proposal? | Inspect both directions of the trace and approve or return the design. |
| Manager | What is blocked and where has time gone? | Prioritize tasks using blockers, cycle time, defects and rework. |
| Chief engineer | Can I defend this baseline with current evidence? | Examine findings, residual risks and independence gaps, then record a decision. |
| Executive | What can be released and what limits its use? | Read the scope, KPI verdicts, exceptions and release disposition. |

## Use-case catalogue

**Proposal — Each row describes an observable outcome for the same engineer.** The identifiers are for discussing this phase.

| ID | Trigger | Agent and platform work | Human action and visible result |
|---|---|---|---|
| UC01 | Start an item | Draft the need, boundaries, scenarios and measurable KPIs. Flag missing thresholds or sources. | Resolve unknowns and approve the item baseline. |
| UC02 | Define behavior | Decompose system and software requirements. Propose acceptance tests and flag ambiguous or missing links. | Compare each proposal with its source and approve the requirements baseline. |
| UC03 | Allocate behavior | Draft architecture, interface definitions, detailed design and corresponding test plans. Generate diagrams from the design. | Review allocations and timing boundaries, then approve the design baseline. |
| UC04 | Review a change | Show the diff, reason, cited sources, affected artifacts, tests, owners and baselines. | Accept, edit or return the proposal with a reason. An edit triggers a fresh impact check. |
| UC05 | Implement a design | Generate C and tests in isolation. Build, lint, analyze and collect coverage. | Inspect the changes and diagnostics. Control integration into the protected branch. |
| UC06 | Verify a candidate | Execute unit, integration and SIL system tests. Associate inputs, expected outputs, actual outputs and logs with the exact revision. | Replay a run and inspect the evidence behind each KPI. |
| UC07 | A check fails | Open a finding, propose a defect class, assign a repair and add a regression test. | Resolve uncertain diagnoses and take over after four failed attempts on the same problem. |
| UC08 | Change a baselined item | Open a change request, identify stale evidence and route affected work to the engineer. | Review impact, authorize safety-relevant changes in advance and reapprove affected baselines. |
| UC09 | Monitor progress | Refresh the local inbox, KPI status, blocked work, risks and process metrics. | Prioritize work and record an adjustment or risk decision. |
| UC10 | Prepare release | Assemble a candidate manifest, evidence index, open actions and discipline reviews. | Freeze the candidate and record each verdict, rationale and exception. |
| UC11 | Release or audit | Verify the approved revision matches the frozen candidate. Link the release tag to the manifest and sign-off record. | Authorize the pilot tag and trace any claim back to its evidence. |

## V-cycle process map

**Proposal — Read down the left, through C, then up the right.** A denotes agent work and H denotes a human gate. Each horizontal pair connects an engineering decision to its verification. Plan the expected results on the left before implementing the code. The table below also serves as a text version of the map.

```mermaid
block-beta
  columns 17
  need["A · Stakeholder need"]:4 space:9 release["H · G4 Pilot release"]:4
  space item["H · G0 Item and KPIs"]:4 space:7 freeze["H · G3 Freeze"]:4 space
  space:2 sys["A · System behavior"]:4 space:5 accept["A · SIL and KPIs"]:4 space:2
  space:3 req["H · G1 Requirements"]:4 space:3 system["A · Software tests"]:4 space:3
  space:4 design["H · G2 Design"]:4 space integration["A · Integration"]:4 space:4
  space:6 build["A · C and unit tests"]:5 space:6
  need --> item
  item --> sys
  sys --> req
  req --> design
  design --> build
  build --> integration
  integration --> system
  system --> accept
  accept --> freeze
  freeze --> release
  classDef human fill:#dbeafe,stroke:#1d4ed8,color:#172554
  classDef agent fill:#dcfce7,stroke:#15803d,color:#14532d
  class item,req,design,freeze,release human
  class need,sys,build,integration,system,accept agent
```

**Proposal — Stage responsibilities and evidence**

| Engineering decision | Agent work before implementation | Verification and evidence | Human gate |
|---|---|---|---|
| Item and need | Requirements author and KPI monitor define the outcome, metric, source, threshold and evaluation point. | Compare the complete scenario and KPI report with the approved item. | G0 approves scope and targets. G4 decides release. |
| System behavior | Decomposer derives system requirements. Test designer specifies observable behavior and boundary cases. | Simulation operator applies approved scenarios and records outputs. | G1 approves the expected behavior. |
| Software behavior | Decomposer allocates timing and precedence rules to software requirements. | Test executor checks software behavior against each rule and records linked results. | G1 approves the system and software requirements together. |
| Architecture and interfaces | Architect and design reviewer examine the controller, clock and input/output contracts. | Integration tests check signal interpretation, units, event order and transitions. | G2 approves architecture, interfaces and detailed design. |
| Detailed logic and C | Coder implements the approved design. Test designer derives unit cases from it. | Compiler, static analysis, unit results and statement and branch coverage identify defects. | Human reviews protected integration. G3 freezes the verified candidate. |

**Proposal — At every stage.** The compliance checker runs applicable project rules, the traceability agent identifies missing links, and the safety and cybersecurity analyst flags uncertain applicability. The reviewer proposes findings. The engineer resolves judgment calls. A missing mandatory source or inconclusive check stays open and blocks the affected decision.

**Proposal — Human gates apply across the whole map.** Before any baseline, show its exact revision, diff, reason, checks, impact, unresolved findings and reviewer evidence. Record the engineer's identity, decision, time and rationale. Any safety-relevant change pauses before application. Uncertain safety relevance also pauses for human triage.

## Failure, change and release

**Proposal — Closed-loop control.** The supervisor repeats affected work while it has an authorized, testable next step. A human hold preserves the complete run history.

```mermaid
flowchart TD
  run["Run checks and tests on the candidate"] --> kpi{"Every KPI met with current evidence?"}
  kpi -->|No| finding["Log finding and affected links"]
  finding --> stop{"Fourth failure, uncertain cause, or local limit?"}
  stop -->|Yes| hold["Human hold with evidence and attempted fixes"]
  stop -->|No| fix["Propose root cause, correction and regression test"]
  fix --> gate{"Safety, baseline or protected change?"}
  gate -->|Yes| review["Human reviews impact and required approvals"]
  gate -->|No| repeat["Apply authorized edits and repeat affected stages"]
  review -->|Authorized| repeat
  review -->|Blocked| hold
  repeat --> run
  kpi -->|Yes| freeze["H · G3 Review evidence and freeze candidate"]
  freeze --> sign{"H · G4 Release authorized?"}
  sign -->|No| hold
  sign -->|Yes| tag["Verify frozen revision and record pilot release tag"]
  hold -->|Human authorizes rework| repeat
```

**Proposal — Route by the first incorrect artifact.** A failing test alone cannot establish the cause. Preserve the original expected result and failed evidence. Every confirmed repair gets a regression case.

| Evidence points to | Proposed owner and action | Recheck |
|---|---|---|
| Test defect | Test designer corrects the setup or expectation using the approved requirement. | Check the new expectation against the requirement and rerun the test. |
| Code defect | Coder corrects behavior that departs from the approved design. | Rebuild, analyze, run regression and affected higher-level tests. |
| Design defect | Architect revises the algorithm or interface under change control. | Revisit G2, implementation and affected verification. |
| Requirement defect | Requirements author resolves conflicting or missing behavior with the engineer. | Revisit G0 if intent changes, then G1 and every affected downstream stage. |

**Proposal — Stop conditions.** Keep the attempt count with the finding across agents and revisions. Stop on the fourth failed attempt without a fifth automatic retry. Escalate sooner for missing authority, unreliable evidence, resource limits or a task beyond local model capability. Never weaken a target to make a run pass.

**Proposal — G3 and G4.** A refusal at either gate holds the release. At G3 the engineer checks every KPI, verifies the evidence index and freezes the candidate revision and manifest. At G4 the sign-off coordinator presents each discipline's decision, findings, risks and actions. The release manager prepares the tag only after human authorization. A changed candidate returns to impact review and verification.

**Proposal — Verdicts.** Approved permits a pilot tag only when all mandatory gates pass. Approved with conditions records an owner and due date for each condition and holds the tag until closure and renewed approval. Rejected holds release for rework. A missing KPI measurement never counts as a pass.

**Fact — Independence gap.** One person cannot supply independent human review of their own work. An assessor decides whether compensating controls are acceptable.

**Proposal — Pilot exception.** Preserve authorship, a separate reviewer agent using a different model and prompt, deterministic results and the engineer's recorded rationale. Keep independent human review marked outstanding. Record a distinct pilot authorization under the exception. If independent approval is mandatory for the intended release, block it.


**Proposal — Workflow complete when** the engineer can navigate from the need to the failing trace, correction, passing regression, all other KPI evidence and signed pilot manifest, then replay the same scenario from the release revision. A blocked project must name the unmet gate.

## Open questions

**Fact — The following details are to be confirmed.** They are separate from approval of the product vision.

| ID | To be confirmed | Proposal for resolution |
|---|---|---|
| OQ1 | Licensed standards access, applicable editions, clauses and safety or cybersecurity classification | Verify available sources before the Phase 4 mapping. Leave unsupported claims unresolved. |
| OQ2 | Timing limits, permitted jitter, priority rules, invalid inputs and remaining item KPIs | Agree measurable behavior before G0. Keep the example provisional. |
| OQ3 | Model availability, licensing, memory fit and feasibility of a distinct reviewer model | Verify on the Mac in Phase 3 before relying on that control. |
| OQ4 | Repository owner, name and protected branch settings | Resolve before creating or connecting the private repository. |
| OQ5 | Local C toolchain readiness | Verify the compiler and developer tools in Phase 3. |

**Proposal — Phase 1 approval gate.** Approve or revise the vision, personas, use cases, V-cycle and pilot release rules before Phase 2. Approval leaves the sample timing and open questions undecided.
