# Phase 4 · Closed loop and simulator contract

**Fact — Implementation update.** The [guided workflow](09-project-workflow.md) ends at specifications and draft approvals. The [replay](10-cloud-replay.md) does not establish product execution evidence.

**Fact — Boundaries.** The [agent catalogue](02-agents.md) and [machine budget](03-capacity.md) require one compute lease, isolated jobs, local Ollama, human gates and no fifth automatic repair. Each label covers its full paragraph, table, diagram or example. See [KPI and release rules](04-engineering.md).

## State machine

**Proposal — One run per candidate lineage.** The supervisor persists each transition, attempt, target revision, command ID, lease, evidence receipt and actor in the local journal. Each human gate waits for its own signed decision. Rejection, timeout, unmet authority or missing required evidence can put any state on HOLD. The diagram shows the normal path and principal return paths.

```mermaid
flowchart TD
  A["PLAN · G0 item and KPIs"] --> B["REQUIRE · G1 requirements"]
  B --> C["DESIGN · G2 design"]
  C --> D["BUILD · C and static checks"]
  D -->|Clean| E["TEST · units through SIL"]
  E --> F{"EVALUATE · evidence and KPIs"}
  D -->|Defect| T["TRIAGE · identify cause"]
  F -->|Failed| T
  F -->|Unknown| H["HOLD · engineer decides"]
  T -->|Limit or uncertainty| H
  T -->|Authorized attempt| R["REPAIR · correction and regression"]
  R -->|Intent changed| A
  R -->|Requirement| B
  R -->|Design| C
  R -->|Code or test| D
  F -->|Ready| G["FREEZE · human G3"]
  G --> S["SIGN · human G4"]
  S -->|Conditions or rejection| H
  S -->|Approved| P["TAG · verify and write locally"]
  P -->|Mismatch| H
  P -->|Verified| Z["RELEASED · educational SIL"]
  classDef human fill:#dbeafe,stroke:#1d4ed8,color:#172554
  classDef pause fill:#fef3c7,stroke:#b45309,color:#78350f
  class A,B,C,G,S human
  class H pause
```

**Proposal — Transition guards in priority order**

1. Stop on a stale candidate, credential exposure, missing audit receipt, uncertain safety impact, invalid local isolation or unauthorized tool call. Preserve only sanitized diagnostics. A human may authorize a safe restart at the earliest affected stage.
2. Validate entry inputs, process digest, owner, budget and authority. Hold before applying a controlled change. Never allow workers to baseline, sign, change targets or write protected references. A new approved change request is required before a controlled edit.
3. Complete each left-side gate only after its checks and human decision. At BUILD create a clean executable. Complete the mandatory suite in a fresh sandbox before G3. Early failed checks at any stage may enter TRIAGE. A broken harness or missing data yields HOLD for evidence recovery, never a product verdict.
4. At EVALUATE calculate every due KPI on the current revision. Archive all results. If some checks fail and others are unknown, record both and hold until the unknowns are resolved. If failures remain, open or update each incident. Select the earliest confirmed upstream defect first.
5. TRIAGE reserves one repair atomically after confirming the cause, scope and authority. REPAIR returns to the first invalidated stage. Run the regression and then all mandatory checks before freeze. A change affecting the approved oracle, timing or plan returns through its relevant gate even if only a test file changed.
6. FREEZE and SIGN follow the [approval order](04-engineering.md#freeze-and-sign-off). TAG compares the signed digest, baseline, current source, evidence, approvals, actions and reserved tag name under one writer lease. An existing identical tag is an idempotent success. A conflicting tag holds. Never move an existing tag.
7. RELEASED is terminal. HOLD has no automatic exit. Record who resolved the block and why. Resume the same valid checkpoint for missing evidence, or create a successor candidate and return to the earliest affected stage for a change. Preserve earlier releases, attempt counters and holds.

## Diagnose before repairing

**Proposal —** Inspect the oracle, source, harness, build and ordered inputs before routing a failure.

| Proposal · Cause | Evidence that distinguishes it | Worker and return point | Required regression |
|---|---|---|---|
| Test defect | Approved behavior is clear but setup, assertion or expected value differs. | Test designer. Review the oracle change, reopen its baseline, then BUILD. | Corrected case detects a known bad implementation and accepts a valid one. |
| Code defect | Implementation differs from approved detailed design. | Coder. BUILD after authorization. | Repeat the failed test and add a unit regression. |
| Design defect | Approved behavior has no corresponding design transition. | Architect. DESIGN and G2. | Add interaction tests and repeat the original trace. |
| Requirement defect | Stakeholder intent conflicts with, or is missing from, the requirement. | Requirements author and engineer. REQUIRE and G1, or PLAN and G0 if intent changes. | New acceptance boundary and opposite case, then downstream verification. |

**Proposal — Retry accounting.** Key an incident by item, violated obligation and normalized symptom. The first observation opens it with zero repair attempts. Correlate aliases across agents, branches and revisions. Persist a unique reservation per repair. A failed repair, invalid result or timeout consumes the reservation once. Replayed messages cannot consume another. On a crash with uncertain completion, reconcile receipts before granting any lease. Close only after regression, full evidence and a recorded disposition. The fourth failed repair holds with history, tried fixes, budget and open questions. The engineer must intervene. No automatic reset or fifth attempt.

**Proposal — Budgets.** Limit a model call to 300 seconds, an isolated job to 600 seconds and an incident to 1,800 active seconds, excluding waits for the engineer. Stop earlier on local capability limits or resource pressure. A model and the build VM cannot run together. Use no hosted fallback. Queue all affected tasks locally for the one engineer.

## Simulator port v1

**Proposal — Adapter contract.** A pack registers its version, executable digest, allowed mode, signal dictionary, supported time and reset semantics, resource limits, determinism class and required assets. Bind by exact version and digest. Reject unknown modes, undeclared signals, missing calibration, units or incompatible snapshots before execution.

| Operation | Inputs | Output and invariant |
|---|---|---|
| describe | Adapter ID and version | Capabilities, accepted schema versions, units, modes, timing precision and limits |
| prepare | Candidate, build and harness digests, scenario, test revision, process lock, seed, clock policy and budgets | Isolated session and validated input manifest. No execution on incomplete input. |
| reset | Session, seed and approved initial state | Initial state digest. For mandatory repeatability use separate clean sessions. |
| step | Session, next tick and ordered input events | Observations, sequence IDs, units, virtual timestamp and diagnostics. Reject backward time, duplicate IDs and undeclared ties. |
| collect | Session and end marker | Raw event log, exit status, checksums, consumed input count, resource use and optional snapshot for replay. The KPI engine computes acceptance. |
| stop | Session and reason | Idempotent termination receipt. Incomplete output remains invalid. |

**Proposal — Status.** A completed session may contain a failed test. Separate COMPLETED, INVALID, TIMED_OUT and CANCELLED from PASS, FAIL and UNKNOWN. Record run ID, revision tuple, environment digest, timestamps, expected and actual outputs, first divergence, logs and digests. Disallow absolute host paths, credentials and network access in every manifest.

| Proposal · Adapter mode | Required additional binding | Pilot |
|---|---|---|
| MIL | Executable model and solver settings | Interface only |
| SIL | C build, virtual clock and typed signal replay | Only implementation planned |
| HIL | Bench identity, calibration, interlocks and human control | Disabled |
| Digital twin | Environment snapshot, parameter set, seed and fidelity limits | Interface only |

**Proposal —** Bind each run to approved project inputs and oracle. Missing bindings block execution.

**Proposal — Comparison.** Start two isolated sessions with identical candidate, inputs, clock and seed. Compare the ordered signal, tick, value and unit tuples plus verdicts. Ignore only explicitly excluded metadata such as run ID and host timestamps. Preserve raw traces. Identical incorrect outputs can pass repeatability while failing functionality. Divergent valid runs fail repeatability. A missing or truncated trace is unknown. Generated code and the harness may not change their own oracle.
