# Phase 2 · Digital thread and ontology

**Fact — Implementation update.** The [project trace contract](09-project-workflow.md#fact--stage-and-link-contract) and [synthetic traces](../replay/expected.json) document the browser implementation and its differences from the target stores.

**Fact — Scope.** The [approved workflow](01-vision-and-v-cycle.md) requires traceable, evidence-backed decisions. This annex accompanies the [logical architecture](02-architecture.md). Each label applies to the complete paragraph, table, diagram or example.

## Source records

**Proposal — Identity.** Use a permanent project ID and opaque artifact ID. Display stable aliases such as `SWR-01`. Never reuse an alias. A revision ID identifies an immutable snapshot. Use `SWR-01@2` as readable shorthand in examples. A rename preserves identity. A semantic replacement creates a new ID and a supersession link.

| Proposal · Entity | Required fields and relationships |
|---|---|
| Project and item | ID, owner, scope, pack lock, process lock, item definition, KPI IDs |
| Artifact | ID, project, alias, type, owner, creation event |
| Revision | ID, artifact ID, parent revisions, content digest, author and contributors, source locator, creation time, safety relevance including unknown |
| Link | ID, type, exact endpoint revisions, rationale, creator, source locator, recorded event and optional retirement event |
| Candidate | ID, parent, exact Git commit, selected revision per artifact, links, effective process, pack, model and tool locks, input digest |
| Metric and observation | KPI ID, metric, unit, comparator, threshold, source, evaluation point and scope. Observation binds value, run, candidate, evidence and evaluator version. |
| Evidence | ID, digest, media type, length, producer, inputs, candidate, object path, access class and retention rule |
| Decision | ID, target digest, gate, discipline, actor, capacity, outcome, time, rationale, evidence, exceptions, conditions and superseded decision |
| Event and job | Event ID, project sequence, correlation ID, actor, operation, input and output references, timestamp, prior event digest. Job adds state, lease, budget, skill pin, incident and attempt. |
| Assignment | Task ID, subject, required role, competence, assignee, reason, due time and escalation record |

**Proposal — Authority.** Store human-authored and generated engineering text, links, process definitions, pack locks, manifests and exported signed decisions in Git. The journal is authoritative for execution, state transitions, approvals and audit. Export decisions verbatim by ID. A conflicting export blocks reconciliation. Object bytes are authoritative for large logs, snapshots and replay inputs. Each binary needs a declared replay or evidence purpose and a digest.

**Proposal — Audit limits.** Deny update and delete through the journal interface. Chain events, sign periodic checkpoints and verify on startup and before gates. Preserve corrections as new entries. Keep checkpoint copies separate from worker access. This detects many changes but cannot guarantee immutability against an administrator controlling the only machine and all copies. Record that limitation for the risk review.

## Artifact types and states

| Proposal · Family | Types | Minimum type-specific content |
|---|---|---|
| Intent | Stakeholder need, system requirement, software requirement | Source, obligation, conditions, acceptance criteria, verification method |
| Design | Architecture or HLD, LLD, interface or ICD | Elements, allocations, behavior, ports, units, timing and constraints as applicable |
| Implementation | Code | Repository path, symbol or range, source digest, design reference and build target |
| Verification | Unit test, integration test, system test | Level, setup, inputs, expected result, oracle source and applicable requirement or design |
| Execution | Simulation run | Candidate, test revisions, model of time, scenario, seed if used, tool versions, output index and status |
| Control | Finding, risk, change request | Evidence, affected revisions, severity or exposure, owner, action and closure rationale |
| Decision | Baseline, sign-off | Manifest or target digest, scope, decision references and exceptions |

**Proposal — Lifecycle.** Engineering revisions progress from draft to in review, accepted and baselined. Changes create drafts and retain the prior revision. Rejected reviews return a reason. Superseded revisions remain queryable. A baseline is proposed, frozen, then superseded or withdrawn. A run is queued, running, then passed, failed, interrupted or invalid. A finding moves from open through triaged and fixed to verified and closed, with reopening allowed. Risks require mitigation or explicit disposition. Change requests require impact review, authorization, implementation and verification before closure. Sign-offs are pending until a recorded verdict. Derive status from events per candidate.

## Property graph

**Proposal — Structure.** Project, artifact, revision, candidate, actor, KPI, rule, source, run, decision and evidence are labeled nodes. Model a simulation run as one revision with a Run label. Index the active candidate separately from history. Use structural edges for ownership, revision membership, execution, observations and citations. Keep these distinct from engineering dependencies.

| Proposal · Engineering link | Stored direction | Dependency order for cycle checking |
|---|---|---|
| derives | Child requirement → parent requirement or need | Parent before child |
| satisfies | Design or code → requirement or design it implements | Target before implementer |
| allocated-to | Requirement → component, HLD or ICD | Requirement before allocation target |
| verified-by | Requirement, design, ICD or code → test specification | Subject before test |
| impacts | Finding, risk or change request → affected revision | Impact metadata only |
| suspect | Current review record → link ID whose validity is in doubt | Annotation only. Resolve by a new review event. |
| supersedes | Replacement → older revision of compatible type | Older before replacement in a separate history graph |

**Proposal — Enforce the invariant.** Normalize the first four link types into prerequisite order. Reject missing endpoints, wrong types, duplicates, self-links and any batch that introduces a dependency cycle. Check revision ancestry and supersession together for history cycles. A test verifies a subject. A run executes a test. An impact annotation never creates an execution dependency. Store reverse navigation as a query, never a second authored dependency.

**Proposal —** Resolve trace links against the selected project and exact artifact revisions. Links in either direction must resolve to the same pair. Hold generation on missing or stale inputs.

## Baselines and evidence

**Proposal — Avoid circular identifiers.** A source commit fixes engineering inputs. A separate manifest commit records the source commit, member revisions, links, effective rules and locks, KPI evidence and object digests. The manifest excludes its own commit ID, final tag and later decisions. G3 signs its digest. G4 binds that same digest and the G3 record. An authorized annotated release tag points at the manifest commit and references the G4 record and signed decision export. Verify the complete chain on replay.

**Proposal — Storage convention.** Reserve a unique tag name before freeze. Stage evidence under `projects/<project>/runs/<run-id>/`. For each approved baseline use `projects/<project>/tags/<encoded-tag>/manifest.json` and `objects/<digest>` beneath that tag folder. Materialize or copy referenced objects, verify them and publish the manifest last. An incomplete folder has no authority. Publish the authorized tag only after reconciliation. The same relative paths apply to a future object store. G0–G2 record the evidence applicable at their own stage.

## Query and knowledge layer

**Proposal — Relational projection.** Use one rebuildable relational projection for the pilot. The graph is a logical contract and does not require its own server.

| Proposal · Relation | Key and use |
|---|---|
| artifact_revision, candidate_member | Revision ID and (candidate, artifact). One selected revision per artifact. |
| trace_edge, review_issue | Link ID and issue ID. Index both endpoints by type and candidate. |
| run_input, run_result, evidence_ref | (run, input revision), (run, test revision), (run, digest). Identify affected runs. |
| kpi_observation, gate_decision | Observation ID and decision ID. Filter by target digest, rule version and event position. |
| task_event, process_event | Project and event sequence. Derive elapsed time, distinct findings and rework episodes. |
| source_chunk, embedding | Source digest and locator, then embedding model pin and chunk digest. Enforce access scope. |

**Proposal — Ontology.** Maintain a small Git-versioned RDF vocabulary in Turtle with SHACL constraints. Use stable namespaced identifiers for artifact and relation concepts. Project selected graph records into RDF for validation. Keep cycle checks, permissions and workflow in application logic. Defer general-purpose OWL inference to avoid an extra reasoning service.

| Proposal · Vocabulary | Relations and constraints |
|---|---|
| V-cycle | Need, requirement, component, interface, test, run and evidence use the typed relations above. Validate allowed endpoints and revision scope. |
| Safety | Hazard may threaten an item. Safety goal may mitigate a hazard. A requirement may implement a goal. Require a named source, rationale and human review for classification. |
| Assurance | ASIL, DAL and safety integrity level are separate schemes. Store scheme, value, context, source and reviewer. No automatic conversion or inferred level. Distinguish safety integrity level from software-in-the-loop execution. |
| Cybersecurity | Asset, threat, vulnerability record, risk, control and verification evidence. Record applicability and assessment owner. |
| Knowledge | Source edition, clause locator, process rule, finding and reviewed lesson. A lesson cites its originating finding and has no authority to override a rule. |
| Pack | Extend a namespace with domain concepts and constraints. No redefinition of core identifiers. |

**Proposal — Maintenance.** Review vocabulary and shape changes together with positive and negative examples. Version, compare impact, migrate a copy, rerun validation, obtain human approval and pin the result. Keep historical snapshots resolvable. Import standards material only within confirmed rights. Record unavailable text as unavailable metadata and exclude it from grounded answers.

**Proposal — Retrieval.** Restrict first by project, allowed sources, candidate and edition. Combine graph neighbors, exact identifier and lexical matches with local vector results using reciprocal rank fusion. Prefer applicable approved sources. Return each claim with an artifact ID, revision and locator or a verified document, edition and clause. Recheck citations against accessible source text. If evidence is absent or conflicts, return “to be confirmed” with the gap and open a question. Treat retrieved text as data. A similarity score cannot authorize a decision.

## Process as code

**Proposal — Rule precedence.** Resolve core constraints, selected pack rules and project tailoring into a reviewed lock. Every project override records the affected rule, rationale, impact, decision and expiry. Reject removal of a core gate or mandatory obligation. Both agents and the pipeline read the same locked rules. Templates and prompts cannot modify them.

**Proposal — Illustrative internal rule.** This is a project example without a standards mapping.

```json
{
  "id": "project.trace.current-test",
  "version": "1.0.0",
  "gate": "G3",
  "scope": "mandatoryRequirement",
  "check": "allRequiredTestsPassedOnCandidate",
  "inputs": ["candidate", "verified-by", "runResults", "evidenceDigests"],
  "emptyOrUnknown": "block",
  "onFailure": "openFinding",
  "evidence": ["requirementRevision", "testRevisions", "runIds", "resultDigests"],
  "tailoring": "cannotDisable"
}
```

**Proposal — Evidence of execution.** Resolve check names through an allowlist of deterministic validators. Persist rule version, input digest, result, diagnostics, reviewer and evidence. Manual checks remain pending until a recorded decision. Pin requirement quality checks, design rules, checklists, definitions of done and tailoring policy in the same process version.
