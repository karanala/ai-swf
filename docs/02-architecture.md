# Teamingneers · Phase 2 · Logical architecture

**Fact — Implementation update.** The [named project architecture](09-project-workflow.md) records the implemented browser and launcher boundaries. The [cloud extension](10-cloud-replay.md) identifies the required refactoring.

**Fact — Status.** The owner approved [Phase 1](01-vision-and-v-cycle.md) and requested this design. The [Phase 0 decisions](00-decisions.md) still apply. The owner approved Phase 2 and requested [Phase 3](03-local-architecture.md). A label covers its full paragraph, table, diagram or example.

**Proposal — Decision for review.** Build a modular local application with one authority for changes and a separate sandbox for running jobs. Keep product text in Git, execution records in an append-only journal and large evidence in local object storage. Rebuild search, trace and dashboard views from those sources. This gives one engineer a single place to inspect a decision and avoids coordinating independently deployed services.

| Proposal · Reading guide | Design question |
|---|---|
| [Digital thread and ontology](02-digital-thread.md) | Which versions are connected, what changed and which evidence still counts? |
| [Agents and skills](02-agents.md) | Who can propose, execute, review or authorize an action? |

## Boundaries

**Proposal — Logical components.** Arrows show requests or data flow. Each box inside the application is a module. The workbench and IDE use the same permissions and return the same decision for the same input.

```mermaid
flowchart TB
  U["Engineer · web app or VS Code"] --> API
  subgraph App["Local application"]
    API["Workspace API"] --> Q["Trace, search and dashboards"]
    API --> P["Commands and human gates"]
    P --> D["Artifact and process rules"]
    D --> W["Supervisor and job journal"]
    W --> B["Tool broker"]
    B --> P
  end
  Q --> V["Rebuildable views"]
  P --> S["Git, audit journal and evidence"]
  S --> V
  B --> M["Local Ollama"]
  B --> X["Isolated build, tests and SIL"]
  P --> R["GitHub adapter"]
  classDef policy fill:#dbeafe,stroke:#1d4ed8,color:#172554
  classDef execution fill:#dcfce7,stroke:#15803d,color:#14532d
  class P,D policy
  class B,M,X execution
```

**Proposal — Responsibilities and limits**

| Module | Owns | Boundary |
|---|---|---|
| Workspace | Item editor, proposal diff, trace, inbox, evidence reader and decision forms | Submit typed commands. No direct database edits or hidden IDE bypass. |
| Commands and gates | Identity, allowed actions, revision checks, change requests, baselines, sign-off and release | Only this module can authorize a write. Reject stale revisions, forged approvals and repeated requests with changed payloads. |
| Artifact and process rules | Types, links, validation, effective project rules, KPI definitions and pack compatibility | Run deterministic checks before acceptance. Return rule ID, diagnostics and evidence references. |
| Supervisor | Durable job state, budgets, incident counters, human holds, scheduling and recovery | Calls named skills through the broker. Cannot approve, relax rules or change targets. |
| Tool broker | Scoped tools, sandbox leases and result capture | Workers receive a read snapshot and private scratch space. Return proposed patches and evidence through guarded commands. |
| Trace and knowledge | Impact traversal, citations, similarity search, role views and process metrics | Read-only. Return the indexed revision and event position. Never grant permission from an index. |
| Adapters | Local storage, jobs, models, execution, evidence, GitHub and notifications | Hide provider details. Only the repository adapter can contact GitHub for authorized operations. |

**Proposal — Dependencies.** The pilot uses the approved Git and GitHub boundary for versioned text and review, Ollama for local inference, a browser and VS Code for the workspace, and a C toolchain with the custom SIL harness for verification. No separate requirements, ticketing, hosted inference or CI service enters this design. Phase 3 selects concrete local providers and checks feasibility.

## One change from discovery to release

**Proposal —** Use the current project’s approved expectations to classify each discrepancy.

| Step | What happens | What the engineer can inspect |
|---|---|---|
| 1 · Detect | Compare observed outputs with the approved test oracle. Open a finding on divergence. | Input, expected and actual output, revision and failed run. |
| 2 · Diagnose | Trace through requirements, design and source. Propose a repair and regression. | First inconsistent revision and supporting citations. |
| 3 · Preview | Compare the candidate with its parent. Show affected tests, upstream intent, baseline membership, owners and outstanding reviews. | A changed code revision invalidates applicable results. Upstream intent stays visible without being rewritten. |
| 4 · Authorize | Apply scope, safety, baseline and branch rules. Hold for the engineer where required. Recompute impact if the candidate has moved. | Diff, reason, impact, source revision and exact authorization. |
| 5 · Verify | Build a clean candidate. Rerun checks, regression and affected tests. Preserve both runs. Recheck the complete required suite before freeze. | One passing scenario alone leaves G3 blocked. |
| 6 · Decide | Reconcile all mandatory evidence, including G0–G2. Freeze at G3 and request discipline decisions at G4. | Missing approval, stale evidence, an unresolved condition or any unmet KPI prevents the tag. |

**Proposal — Commit protocol.** Use one serialized writer per project. A command carries actor, scope, expected revision, request ID and payload digest. Record an intent and stage content privately. Validate, write immutable objects, update the authorized reference only if its old value still matches, then append completion and pending events in one journal transaction. A worker cannot update a protected reference. Human integration must identify the reviewed revision.

**Proposal — Failure recovery.** If interrupted, compare the pending intent with Git and object digests. Finish once if they match, retry an unapplied operation with the same ID, or hold on divergence. Readers expose the last reconciled revision. Out-of-band Git changes enter as untrusted candidates. Rebuild indexes in order, ignore duplicate events and show a stale indicator until caught up. Block gates while required state is unresolved.

## Approval boundaries

**Fact — Independence.** The one engineer is the only human. A different prompt or model cannot provide independent human approval. An assessor decides whether compensating controls are acceptable.

**Proposal — Gate records.** Every decision binds the actor, capacity, target digest, policy version, cited evidence, verdict, rationale and time. Record all contributors. Reject an author's independent approval of their own work, including role switching. A pilot authorization is a distinct exception with an explicit outstanding independence gap, separate reviewer evidence and deterministic checks. If those controls are unavailable or independent approval is required, hold.

| Proposal · Action | Required evidence before the engineer acts |
|---|---|
| G0 · Item | Scope, need, assumptions, complete KPI definitions and applicability questions resolved for this gate |
| G1 · Requirements | Derivation paths, acceptance criteria, verification plans, review and open findings |
| G2 · Design | Allocations, interfaces, detailed behavior, test designs, trace checks and design review |
| Any baseline, safety-relevant edit or protected integration | Bound diff, impact, risks, checks, review and rationale. Pause on uncertain safety relevance before applying the change. |
| G3 · Freeze | Exact source revision, candidate manifest, complete passing KPI evidence, no blocking findings or stale traces, prior decisions and verified artifacts |
| G4 · Pilot release | Frozen manifest, discipline verdicts, resolved conditions, exception record and explicit tag authorization on unchanged content |

**Proposal — Decision semantics.** Approved with conditions holds release until closure and a new decision. Rejected requires rework. Never change a historical verdict. A new decision names the record it supersedes. Published tags and attestations are permanent project records. Correct them with a successor and preserve the original.

**Proposal — Avoid a circular release gate.** Evaluate the missing-approval KPI against the obligations due at each gate. G3 checks all prior approvals and freezes the technical evidence. G4 adds the release decisions without editing the frozen candidate. Immediately before tagging, require the complete approval set and recheck every KPI. An outstanding independent-review requirement cannot be counted as passed.

## Core and domain packs

**Proposal — Core invariants.** Keep identity, revision semantics, dependency checks, provenance, audit, approvals, retry limits, execution isolation, citation enforcement, KPI evaluation and sign-off in the core. A pack can add validation or require another review. It cannot widen tool privileges, weaken a gate or supply an approval.

**Proposal — Pack interface.** A reviewed text manifest declares `packId`, `version`, `coreRange`, `namespace`, `digest`, `dependencies`, `vocabulary`, `constraints`, `sourceRefs`, `rules`, `checklists`, `templates`, `simulators`, `generators`, `toolchains`, `kpis`, `skills` and `fixtures`. Optional lists may be empty. Executable entries refer to preapproved adapters by ID. Reject incompatible versions, undeclared capabilities, namespace conflicts and circular imports before activation. Pin a tested version per project. Upgrades require a diff, impact report, fixtures, migration preview and human decision. Revert by selecting a prior compatible lock on a new revision.

| Proposal · Pack | Vocabulary and example check | Execution, generator and KPI examples |
|---|---|---|
| Automotive · pilot only | Interfaces, signals, event ordering and override rules | C controller template, custom SIL, transition accuracy and response delay |
| Defence · future | Mission mode, configuration item and mode transition review | Scenario replay, interface stubs and bounded response time |
| Mobile · future | Screen, permission, offline state and lifecycle checks | App test harness, view scaffolding and launch latency |
| Robotics · future | Sensor, actuator, frame and coordinate consistency | ROS 2 adapter, message stubs and tracking error |
| Physical AI · future | Dataset revision, model, environment and scenario coverage | Pinned model replay, scenario generation and success rate by condition |

**Proposal — Scope.** These are candidate pack contents, with no claimed standard mappings. Design only the extension points now. Build only the automotive pack during implementation. Keep deployment location, identity provider and storage adapters outside the pack.

## Review and handoff

**Proposal — Coverage of approved use cases**

| Phase 1 use cases | Phase 2 responsibility |
|---|---|
| UC01–03 | Versioned need, KPI, requirements and design with G0–G2 |
| UC04, UC08 | Proposal comparison, change authorization and impact traversal |
| UC05–07 | Scoped workers, sandboxed verification, diagnosis and retry control |
| UC09 | Event-driven projections, assignment and metrics |
| UC10–11 | Frozen manifest, discipline decisions, release authorization and replay |

**Fact — Open questions.** [OQ1–OQ5](01-vision-and-v-cycle.md#open-questions) remain **to be confirmed**. These cover licensed sources and applicability, item behavior and KPIs, model feasibility, GitHub settings and the C toolchain. No standards clause or compliance mapping is asserted.

**Proposal — Decision requested.** Approve the logical boundaries, digital thread, pack interface and agent permissions as one design. Defer product choices and measured budgets to Phase 3, detailed loop and compliance rules to Phase 4, and the evaluation plan to Phase 6.

<!-- generated:features -->

## Feature updates

**Fact —** Generated from the local feature records. These additions leave the original pilot scope and approval status unchanged.

### [F-0001](../features/F-0001.json) · Keep feature records and replay packages synchronized

**Fact —** A local watcher validates one numbered feature record against source changes. A temporary build renders five document sections and a supplemental queue, discovers executable regressions and verifies the ZIP before publishing locally. Browser data and hosted services remain outside the build.

### [F-0002](../features/F-0002.json) · Automatic watcher startup and dashboard status

**Fact —** A per-user login helper and the application launcher start the same isolated watcher. A per-checkout lock prevents duplicates. The loopback status endpoint combines heartbeat freshness with independent ZIP, checksum and manifest checks.

### [F-0003](../features/F-0003.json) · Accept long item definitions and stakeholder input

**Fact —** The project and approval forms retain source text without a fixed character limit. Long inputs can be scoped to a verbatim passage while preserving the original in the project and decision. Local inference selects the context window from the serialized prompt size.

### [F-0004](../features/F-0004.json) · Extract a traceable stakeholder register from whole documents

**Fact —** Guided generation partitions the reviewed source into contiguous indexed segments and sends bounded batches with neighbor context to local Ollama. A structured response covers every primary ID. Browser checkpoints, reverse references and versioned review decisions keep incomplete work separate from approved sets.

### [F-0005](../features/F-0005.json) · Process approved requirement sets through every selected V-cycle stage

**Fact —** The browser schedules one local generation job per approved stakeholder at every downstream stage, resolves typed revision links, records bounded working notes for oversized inputs and checkpoints completed rows. One human decision releases a complete stage. The trace view and JSON export reconstruct reverse links from the approved rows.

### [F-0007](../features/F-0007.json) · Repair a paused stakeholder batch with local Ollama and reviewer comments

**Fact —** The extraction validator identifies the failing segment, draft and rule. The browser returns that feedback to local Ollama once automatically on an initial format failure. A paused batch shows source segments, accepts editorial comments and resumes from its saved checkpoint. The repair history travels with the stakeholder trace.

### [F-0011](../features/F-0011.json) · Start with the engineer’s own project

**Fact —** The landing page lists saved projects only. Each project supplies the inputs for local Ollama and the trace graph. The second local address redirects to the same workspace. Execution remains unavailable until a project harness is bound. Superseded source, evidence and historical feature records stay outside active distributions.

### [F-0012](../features/F-0012.json) · Optional diagrams and offline PlantUML 1.2026.10

**Fact —** Guided generation can request text designs for one branch or the remainder of the current stage. Ollama uses approved sources and human review remains mandatory. Git records the format and stores text designs as Markdown. The browser renders diagrams with isolated PlantUML 1.2026.10, Viz.js and fflate. External content stays blocked.

### [F-0013](../features/F-0013.json) · Repair diagrams locally and continue with reviewable text

**Fact —** An offline PlantUML skill guides local Ollama. The browser validates each design by rendering and decoding the SVG. A per-artifact error log drives up to four repairs after the initial request. Failed diagrams fall back to linked text designs. User approval still gates each stage.

### [F-0014](../features/F-0014.json) · Reuse local Gemma without blocking startup

**Fact —** Launch the workspace independently of inference. Under a single lease, reuse the matching local model on loopback 11434 after verifying its pin. Start a private runner only on connection refusal. Explicit reviews remain assigned to the reviewer.

### [F-0015](../features/F-0015.json) · Resume local drafting at Mac login

**Fact —** A user LaunchAgent keeps the workspace online. A serial recovery worker opens verified Git checkpoints in isolated local headless Chrome and reuses the existing draft pipeline and Ollama. The dashboard reports recovery and the project can request a pause.

### [F-0016](../features/F-0016.json) · Observe approved project artifacts and publish a review branch

**Fact —** A separate opt-in macOS job polls one verified Git project and exports approved stage text through an isolated Git index to an AI-ADAS review branch. Keychain handles credentials. Factory synchronization remains local.

### [F-0017](../features/F-0017.json) · Diagnose GitHub sign-in and verify unattended credential reuse

**Fact —** The artifact agent classifies Git errors without emitting server text and probes the selected review branch twice, disabling prompts on the second dry run.

### [F-0018](../features/F-0018.json) · Generate project C++17 unit patches at the Code stage

**Fact —** The project Code stage binds its approved SWR and linked design to a generic local Ollama contract. Clang checks individual units. The host builds a scoped diff and retains proposals and deviations in Git. Only approved source is eligible for the existing project publisher.

### [F-0019](../features/F-0019.json) · Separate model source from the public patch schema

**Fact —** The local adapter asks for raw source. If Gemma nests a single new-file patch inside source, the adapter checks both paths, extracts only added lines, validates the unit and regenerates hunk counts.

### [F-0020](../features/F-0020.json) · Recover the local Git session after workspace restarts

**Fact —** The browser renews a rejected session from the same local origin once. Concurrent callers share renewal. Each retry retains its original revision guard and request body.

### [F-0021](../features/F-0021.json) · Browse saved project artifacts during background generation

**Fact —** Only Guided generation displays the recovery progress panel. Artifact pages render the loaded snapshot with read-only navigation while the background worker retains ownership of writes.

### [F-0022](../features/F-0022.json) · Follow live AI generation without leaving the selected artifact

**Fact —** A shared progress strip follows foreground saves and local Git checkpoints. Revision-aware polling hydrates changed state in place and updates the selected draft while retaining view, branch and chat context.

### [F-0023](../features/F-0023.json) · Navigate the kbuildbot graphical artifact browser

**Fact —** A searchable left panel and four-column graph read approved records and drafts from the existing project state. Stored links drive bidirectional navigation. A project matrix opens individual branches. The kbuildbot and ask kbot labels retain existing service identities.

### [F-0024](../features/F-0024.json) · Compare and revise linked artifact content

**Fact —** Four content columns and a directional graph share branch links. Local PlantUML previews, impact proposals and manual C++ validation feed a Git-backed review set. Applying decisions creates superseding records, refreshes links and preserves pending stages. Open review blocks baselines.

### [F-0025](../features/F-0025.json) · Monitor and control local agent execution

**Fact —** A session-protected loopback endpoint snapshots the active request, local model residency, Git observer lock and 50 recent operations. The Agent Control Center combines this telemetry with project checkpoints, progress and review state. Controls reuse the existing generation and recovery paths.

### [F-0026](../features/F-0026.json) · Group kbuildbot agents under one project directory

**Fact —** The agents directory owns browser workers, runtime, skills, recovery, Git transport and feature synchronization. Existing commands delegate to these files. A deterministic local bundler embeds browser workers into the offline HTML. Readiness checks cover runtime dependencies.

### [F-0027](../features/F-0027.json) · Execute kbuildbot agents and V-cycle transitions in Python

**Fact —** Python accepts revision-bound human commands, validates upstream approvals and schedules local generation with one inference lock. The supervisor handles extraction, stage generation, design repair, change proposals, trace rebinding and recovery from existing Git checkpoints. JavaScript is limited to presentation and command submission. An isolated local renderer uses the bundled PlantUML library. Recovery no longer launches the workspace in a browser.

### [F-0028](../features/F-0028.json) · Independent local Python workers and versioned profiles

**Fact —** Twelve Python workers each own a skill, contract, configuration and synthetic test. An explicit registry binds stage owners. The supervisor retains human decisions and checkpoint writes, the scheduler retains recovery and the local runtime serializes Ollama. Git transport and packaging stay separate.

### [F-0029](../features/F-0029.json) · Local reviewed OEM decomposition and coding regression alignment

**Fact —** Optional CLI and local Ollama dispatcher expand one reviewed parent at a time. Variable child counts, typed edges, planned tests and digest-bound review files remain separate from legacy registers. Includes pending Qwen C++23 runtime, skill, local inventory and page edits. Legacy coding checkpoint labels remain unchanged.

### [F-0030](../features/F-0030.json) · Reviewable web application decomposition

**Fact —** The decomposition worker supports a web profile. A local command reads approved stakeholder rows from Git, caches structured Ollama proposals in separate revisions and builds offline HTML, planned checks and both link indexes. Content-bound interactive decisions gate subsequent levels.

### [F-0031](../features/F-0031.json) · Browser review for local web system requirements

**Fact —** A project-specific review page reads local web drafts matched to the approved Git register, rebuilds bidirectional links and displays changes. A session-protected explicit decision binds to the exact graph without starting architecture.

### [F-0032](../features/F-0032.json) · Visible SYS.2 human approval and save confirmation

**Fact —** The local review form opens expanded. Reviewer name, rationale, a positive checkbox and an explicit save use the existing session and revision checks. Server acknowledgement controls the visible outcome.

### [F-0033](../features/F-0033.json) · Grouped web architecture with linked human review

**Fact —** An allocation plan groups approved system inputs by responsibility. Local Ollama produces checkpointed proposals. The web review validates the preceding decision, displays linked contracts and digest-checked diagrams and binds a separate SYS.3 decision.

### [F-0034](../features/F-0034.json) · Reusable web workflow, artifact colors and local project Trash

**Fact —** New web projects save the twelve local agent configurations and code fingerprints in Git. Project IDs separate web checkpoints. A local worker processes a reviewed register and groups system rows by stakeholder links for architecture review. Git ref transactions move workspaces to reversible Trash. Type colors supplement trace labels.

### [F-0035](../features/F-0035.json) · Classic AUTOSAR C coding path with preserved C++ support

**Fact —** Classic AUTOSAR C projects mapped to the C policy use a separate C11 prompt contract, layer and path checks, source validation, compiler syntax checks, diff output and structured deviation proposals. The existing C++ generator and validators remain selected for C++ projects. The feature inventory ignores .bak files without reading or changing them. This package also captures workspace source edits pending from F-0034 because F-0034 could not synchronize while the watcher treated backup files as source.

### [F-0036](../features/F-0036.json) · Cited approved context for Classic AUTOSAR C coding

**Fact —** The local coding worker reads one verified project Git revision and resolves linked artifacts through a disposable SQLite index of approved records. The proposal stores the Git revision, policy and exact cited text, which the code review panel displays. Human decisions remain in the existing workflow.

### [F-0037](../features/F-0037.json) · Reduce repeated work in local Git checkpoint saves

**Fact —** Checkpoint saves reuse successful credential scans for identical strings within one transaction and reuse Git reads for workspace and project metadata. Snapshot verification and Git journal transitions remain intact.

### [F-0038](../features/F-0038.json) · Align Uber coding with its approved web architecture

**Fact —** Uber uses its existing approved web architecture without a MISRA C++ policy mapping. The coding entry point holds generation and validation while its web implementation stack is undecided. Other project policy mappings and compiler settings are preserved.

### [F-0039](../features/F-0039.json) · Uber React and Node.js TypeScript proposals

**Fact —** Uber selects a TypeScript proposal path with React for frontend components and Node.js for backend components. Local Node checks syntax before showing the diff at the existing human gate. Historical approved web architecture receipts remain readable.

### [F-0040](../features/F-0040.json) · Return validated TypeScript patches from live generation

**Fact —** Run source validation for every configured coding language even when language-specific diagnostics are disabled.

### [F-0041](../features/F-0041.json) · Editable project source with downstream revalidation

**Fact —** The project header opens the saved specification. An explicit source revision command saves the new text and rationale in local Git, records the previous Git revision and approval inventory, and starts source extraction. Previous approval records remain accessible. A stage comparison shows exact text matches and differences while human gates control new approvals.

### [F-0042](../features/F-0042.json) · Virtual context budget and checkpointed page drafts

**Fact —** Central physical budget preflight; lossless source pages and adaptive splits for oversized requirement and test drafts, with existing workspace checkpoints and explicit human reconciliation.

### [F-0043](../features/F-0043.json) · Configurable Python runtime and Python 3.12 compatibility

**Fact —** Configurable Python interpreter selection through TN_PYTHON across artifact agents, replay workers and regression tests.

### [F-0044](../features/F-0044.json) · Conservative semantic segmentation and heading-aware extraction

**Fact —** Preserve source offsets while merging obvious wrapped continuations for new documents and exclude recognized standalone headings from inference without changing existing checkpoint IDs.

### [F-0045](../features/F-0045.json) · Docling structured source integration

**Fact —** Local structured JSON intake projects Docling reading order and table cells into bounded immutable UTF-16 source segments, records group hierarchy, definition candidates and references, and binds evidence to existing requirements extraction and Git review checkpoints.

### [F-0046](../features/F-0046.json) · Document Teamingneers architecture and local setup

**Fact —** The root README documents the existing browser, Python scheduler, Ollama, Git vault, SQLite journal, renderer and replay boundaries. Runtime architecture is unchanged.

### [F-0047](../features/F-0047.json) · Expand the factory architecture and supported feature guide

**Fact —** The README documents repository ownership and traces command dispatch, local inference, artifact lineage, journal writes and restart recovery with separate diagrams.

### [F-0048](../features/F-0048.json) · Document a worked source-to-test example

**Fact —** The README traces a synthetic threshold specification through the existing Standard V-cycle workers, Git artifacts, approval gates and downstream source revision review.

### [F-0049](../features/F-0049.json) · Edit specifications during generation and continue reviewed changes

**Fact —** A project dropdown opens saved workspaces. The resizable source editor keeps the unsaved text in the browser, pauses the selected project at a checkpoint on save and checks that the opened source revision is still current. Applying reviewed artifact changes resumes an eligible unfinished milestone while retaining pending approval and retry gates.

### [F-0050](../features/F-0050.json) · Document the v50 project switch and review workflows

**Fact —** The README walkthrough describes the existing project dropdown, checkpoint pause during source editing, stale source protection and continuation after applying artifact impact decisions.

### [F-0051](../features/F-0051.json) · Show live activity for each project in Guided Generation

**Fact —** The scheduler exposes compact checkpoint progress for active projects through a local session-bound endpoint. The browser joins project names and the active model request by project ID, refreshes the cards independently of review forms, and places package synchronization below the guided workflow.

### [F-0052](../features/F-0052.json) · Show saved agent output on each project card

**Fact —** The scheduler builds a bounded session preview from validated, saved project checkpoints. The session-bound activity endpoint carries the preview by project ID. The UI preserves expanded output panels while polling and escapes displayed content.

### [F-0053](../features/F-0053.json) · Show saved output inline in the selected project

**Fact —** Guided Generation renders only the selected project activity and draft preview. It uses project-scoped live telemetry or the loaded Git checkpoint, with a high-contrast inline output area.

### [F-0054](../features/F-0054.json) · Retry truncated Uber TypeScript output with a larger reservation

**Fact —** The local inference loop retries one truncated web coding response with a larger bounded output reservation and the same approved input. The checkpoint never receives partial model output.

### [F-0055](../features/F-0055.json) · Cited Ollama proposals for missing coding inputs

**Fact —** The coding hold UI queues a Python review-only command at the current Git revision. The supervisor passes the held unit's approved software requirement, ICD and LLD to the pinned local Ollama writer and validates its structured response. The existing impact review shows replacement text, host-supplied citations and open questions. Applying reviewed changes keeps coding paused for a separate resume.

### [F-0056](../features/F-0056.json) · Return missing-input proposals as structured text

**Fact —** The local inference adapter returns validated missing-input response text to the supervisor before the writer-specific PlantUML handling.

### [F-0057](../features/F-0057.json) · Cited Git and SQLite context for project coding

**Fact —** The local coding worker verifies the project Git snapshot for every project coding request. An in-memory SQLite index resolves approved artifact links from the unit's detailed design to its ICD and requirements. The specification passages come from the linked stakeholder source offsets. The worker sends the resolved text to Ollama and persists the exact citations with the draft in the existing code review UI.

### [F-0058](../features/F-0058.json) · Show full local model hold details

**Fact —** Preserve bounded multiline Ollama hold diagnostics from local inference through the Git checkpoint. The workspace escapes and wraps the message for review. The local Uber TypeScript truncation regression verifies the existing 4,096 to 8,192 retry and the final bounded 16,384 attempt without reusing partial output.

### [F-0059](../features/F-0059.json) · Cited local guidance for generation holds

**Fact —** Python queues a review-only local Ollama request using the complete hold and current approved source revisions. The workspace displays the resulting proposal, retry guidance and source references. Git retains a project-scoped guidance history keyed to the generation stage, unit, hold and approved revision context.

### [F-0060](../features/F-0060.json) · Project coding policy selection and model conflict diagnostics

**Fact —** Input Specification lists installed local coding policies through the Git artifact service. A reviewed Python workspace command stores the selected policy in project.json. Project-scoped agents resolve the saved selection before legacy mappings. Coding conflicts report the selected policy and requested and resident model. Policy changes preserve prior drafts in Git and restart incompatible in-progress coding only after explicit selection.

### [F-0061](../features/F-0061.json) · Save coding policy and source revision together

**Fact —** Input Specification submits one revision-aware command for the edited source and selected policy, or a policy-only command when the source is unchanged. The policy is recorded in project.json and projected into project_policies.json in the same local Git revision. The dialog closes after the saved revision is confirmed.

### [F-0062](../features/F-0062.json) · Use approved Ollama guidance on Resume

**Fact —** The supervisor resolves the approved guidance tied to the held unit and current revision before generation. Reopening the hold preserves that binding. Guided Generation previews the exact approved text in a read-only field, and successful batch generation clears unit-scoped approved guidance before moving to the next draft.

### [F-0063](../features/F-0063.json) · Load projects independently of checkpoint writers

**Fact —** Authenticated browser project reads use a bounded read gate and verify immutable Git revisions against the project-local journal state. Other projects' write locks and pending intents do not block a stable project read. The browser retries only read requests when the service is temporarily busy.

### [F-0064](../features/F-0064.json) · Source-bound stakeholder requirement rendering

**Fact —** The local extraction worker requests classifications and evidence-bound obligation fields. A Python renderer checks full-sentence evidence and exact actor, modality and action before producing draft shall wording under the requirements policy. Layout-only source spans retain their IDs, and new document plans keep explicit bullet lists together. Legacy saved offsets and the human review gate remain valid.

### [F-0065](../features/F-0065.json) · Keep advisory passages and incomplete lists out of mandatory drafts

**Fact —** The extraction worker classifies unambiguous recommendations and permissions before inference, preserving their original passages as editorial context. The deterministic renderer holds obligations that cite a bare forward reference to a list.

### [F-0066](../features/F-0066.json) · Join source-spanning applicability exclusions

**Fact —** Stakeholder extraction joins explicit negative-applicability notes across adjacent source spans, including an unprocessed batch boundary. The checkpoint retains exact source IDs and records the exclusion separately from normative drafts. Guided Generation shows cited scope exclusions and includes them with export and stakeholder review.

### [F-0067](../features/F-0067.json) · Research a held requirement with cited public evidence

**Fact —** Guided Generation offers an explicit public search with user-entered public terms and a local public evidence intake. The Python supervisor combines engineer-selected citations and excerpts with approved local source passages in a structured local Ollama request. It verifies citation IDs and persists recommendations, assumptions and open questions for separate approval.

### [F-0068](../features/F-0068.json) · Preserve clearly conditioned stakeholder requirements

**Fact —** The extraction worker recognizes a narrow class of complete source obligations with an opening applicability clause. It preserves the original evidence and source citation, stores applicability, actor, modality and action separately, and sends remaining spans to local Ollama. The same checkpoint records the annotated draft without changing prior source offsets.

### [F-0069](../features/F-0069.json) · Show web system requirements in the Requirements workspace

**Fact —** The verified web review projection now includes its SYS.2 statements, acceptance criteria, and upstream IDs. The Requirements screen displays those rows and the existing approval status without copying them into the legacy register.

### [F-0070](../features/F-0070.json) · Show web SYS.3 architecture and PlantUML trace in Design

**Fact —** The local web review projection includes the revision-validated SYS.3 architecture and a deterministic PlantUML trace diagram. Design displays architecture contracts and their approved SYS.2 input statements. The local PlantUML renderer previews the graph without changing approval receipts.

### [F-0071](../features/F-0071.json) · Review a SYS.3 revision without replacing its baseline approval

**Fact —** The web review and stage runner share revision selection for SYS.3. A local revision proposal binds to the previous approved SYS.3 graph and keeps the same approved SYS.2 allocation. The proposed graph has its own review receipt and consumes no downstream stage before approval.

### [F-0072](../features/F-0072.json) · Explore the current and future software factory architecture

**Fact —** A standalone HTML5 guide presents the local runtime, registered workers, approval loop, synthetic trace graph and revision-scoped memory. Its interactions run entirely in the browser without project data, network dependencies or commands to the live service. Proposed durable cloud orchestration, execution isolation and evidence gates are labelled separately.

### [F-0073](../features/F-0073.json) · Render offline architecture flowcharts and navigate branching traces

**Fact —** The standalone guide renders three in-page SVG flowcharts while retaining their Mermaid sources. Trace navigation exposes the selected artifact's actual direct edges and focuses the selected neighbor. Narrow viewports wrap navigation and contain wide diagrams in scroll regions.

### [F-0074](../features/F-0074.json) · Fit flowchart captions and tighten diagram spacing

**Fact —** The local SVG diagrams use shorter source and checkpoint labels and clip unused vertical canvas space. The text reference retains the full terms.

### [F-0075](../features/F-0075.json) · Lead with a visual digital thread walkthrough

**Fact —** The static guide promotes a synthetic four-stage artifact explorer linking Git memory, cited request context, local agents and human approval. It adds requirement-change and failing-test walkthroughs. The deeper architecture and research references sit in expandable sections. All interactions are local.

### [F-0076](../features/F-0076.json) · Explore the full V-cycle in one interactive diagram

**Fact —** A local SVG combines the engineering stages with memory retrieval, cited context, agents and revision approval. Scenario controls traverse typed edges in either direction and highlight only the affected trace path. The diagram uses synthetic labels and the detailed reference remains available.

### [F-0077](../features/F-0077.json) · Preserve PDF module diagrams as cited extraction context

**Fact —** The requirements agent recognizes consecutive PDF UML module label and identifier pairs, including boundary neighbors from the existing segment plan. It records handled spans by citation as diagram context and excludes them from model obligation classification without renumbering or rewriting source spans.

### [F-0078](../features/F-0078.json) · Record PDF control-only spans without generating obligations

**Fact —** Before inference, the requirements agent classifies ASCII control-only extraction fragments as cited PDF context. The batch records empty requirement slots at their original positions while mixed-content spans still reach inference.

### [F-0079](../features/F-0079.json) · Preserve citations across wrapped diagram signatures

**Fact —** The requirements extraction path detects narrow wrapped call signatures across existing source spans. It records grouped citations and leaves empty requirement slots without rewriting or renumbering the document. Other text continues through model review.

<!-- end:features -->
