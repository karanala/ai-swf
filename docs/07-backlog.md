# Teamingneers · Phase 7 · Ordered pilot backlog

**Fact — Implementation update.** The [CR-01 through CR-07 extension](10-cloud-replay.md#proposal--ordered-extension-backlog) maps future portability work to existing stories without changing the approved import.

**Fact —** The original Phase 7 approval is retained separately. These 49 stories are a proposed projection for the software factory. The [supplemental records](../backlog/features.csv) track implementation changes.

**Proposal —** Start with a blank workspace, create a project, review its source and follow its exact revisions through each gate.

**Proposal — Working files.** Edit the tables here. The [local queue](../backlog/queue.csv) includes every epic and story. The [issue payloads](../backlog/github-issues.jsonl), [relationship list](../backlog/github-relations.csv) and [offline preparation guide](../backlog/README.md) support a separately authorized future import. No repository, connection or access token is needed to use this backlog.

## Epics in delivery order

**Proposal — Epic plan.** EP keys identify containers. Finish an epic when its child criteria and the exit demonstration below are evidenced. Epic order is the recommended sequence for one engineer. Only the listed story dependencies block implementation. Product gates and operational prerequisites apply separately.

| Epic | Title | Outcome | Exit demonstration |
|---|---|---|---|
| EP-01 | Follow a failure offline | Establish the smallest usable path through the local workspace. | Restore a project, inspect its links and identify missing evidence. |
| EP-02 | Run real C and SIL | Bind verification to an approved project. | Retain failures and compare two isolated runs with the same inputs. |
| EP-03 | Control evidence and human decisions | Make local changes, evidence and recovery accountable. | Restore a checkpoint, refuse a stale decision and block independent self-approval. |
| EP-04 | Author and trace the V-cycle | Turn the four approved screens into editors of controlled drafts. | Change a requirement, see affected tests and gates, review the diff and reopen the right baseline. |
| EP-05 | Enforce process and KPI rules | Expose exactly why a gate can advance or must wait. | Reject weakened tailoring and show both failures and unknowns for an incomplete candidate. |
| EP-06 | Bound and evaluate local agents | Prepare local drafting, retrieval and separate review under broker control. | Exercise a pinned bundle in the evaluation environment and withhold promotion on any missing check. |
| EP-07 | Close the repair loop | Route defects, preserve attempts and coordinate one engineer. | Demonstrate four cause paths, a successful regression and a separate fourth-failure hold that survives restart. |
| EP-08 | Review and release locally | Join the workspace, sign-off packet, release safeguards and audit trail. | Rehearse freeze through local tag in a disposable store and deny a changed candidate. |
| EP-09 | Qualify and demonstrate the pilot | Use the qualified factory on one bounded item. | Reproduce the approved educational release from its tag. If blocked, retain the hold and leave release work open. |

## How to work the queue

**Proposal — Scheduling.** Use one active implementation story at a time. EP-01 through EP-08 run with synthetic inputs, disposable test identities and isolated repositories. Use explicit test doubles for approvals and qualifications being exercised before EP-09. Reject those receipts in operational mode. Choose the lowest numbered unfinished story whose predecessors have passed and whose required inputs are available. Record a concrete blocker and continue with the next independent story. Do not weaken a control to preserve order. The first slice ends at TN-006. EP-02 through EP-08 build and rehearse the remaining controls. EP-09 uses them on the pilot. No dates or throughput assumptions are assigned.

**Proposal — Reading a row.** A key such as 003 means TN-003. Predecessors are direct AND dependencies. A dash means none. Each row is a user story for the single pilot engineer, including work performed in other capacities. Both acceptance columns are mandatory. The last column links [use cases](01-vision-and-v-cycle.md), [risks and open questions](06-risk-register.md), [exercises](06-evaluation.md) or [skills](02-agents.md). Exercise references identify required coverage, never a claim of execution.

**Proposal — Done for every story.** Retain the exact revision, local reproduction steps, positive and negative results, affected links, review rationale and outstanding risks. Run relevant regression checks offline. Keep fixtures, qualification records and product evidence distinct. No credentials in files or logs, outbound services, unattended protected writes, independent self-approval or unapproved baseline changes. A story can demonstrate an expected denial. An actual release story requires a verified release. An unresolved mandatory decision keeps the affected work open.

## Stories in build order

### EP-01 · Follow a failure offline

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 001 | Start a disconnected local workspace | launch one project so I can work offline | - | Start a loopback-only FastAPI service with a local browser shell, private data root and pinned development inputs. Report readiness with networking disconnected. | Refuse nonlocal or unauthorized writes and missing pins. Keep cloud, GitHub, telemetry, live agents and release actions disabled. | UC01 R07 E06 OQ7 |
| 002 | Isolate user projects | work from my own source | 001 | Start empty. Create a uniquely identified project from supplied text or a file. | Reject blank input. A second project cannot inherit earlier content. | UC01 R19 E08 |
| 003 | Keep revision history and a local journal | recover the same evidence after restart | 002 | Keep text in local Git with a bare local remote. Record revisions and append-only events in SQLite with actor, sequence and correlation ID. Reject credential markers before persistence. Restore exact revisions. | A duplicate command has one effect. A conflicting replay or interrupted write blocks the affected candidate pending reconciliation. | UC11 R16 R12 |
| 004 | Navigate a typed trace | follow source to verification | 003 | Resolve exact revisions in both directions across approved levels. | Reject missing endpoints and cycles. Restore the same links. | UC04 UC06 R12 E09 |
| 005 | Inspect discrepancies | locate the first divergence | 004 | Compare expected and actual outputs with versioned inputs. | Preserve previous failures and prevent evidence edits. | UC04 UC06 R10 R19 E04 |
| 006 | Explain a release hold | see remaining work | 005 | List missing approvals, tests and KPIs. | Reject stale evidence. Keep signing disabled until authorized. | UC09 UC10 R11 R17 E08 |

### EP-02 · Run real C and SIL

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 007 | Verify the offline execution bundle | know exactly which tools can run | 001 | Inventory approved installers, licences, model manifests, static assets, ARM64 image and C tools by version and digest. Verify a clean disconnected preflight. | A missing mandatory package, incompatible build or pin mismatch blocks its profile without downloading a substitute. | UC05 R08 E07 OQ5 OQ7 |
| 008 | Isolate the local runner | test generated artifacts without exposing my Mac | 003 007 | Run only a fixed profile in the rootless Podman guest with a single lease, read-only tracked inputs and bounded scratch. Verify actual resource, mount and network limits before execution. | Deny host paths, sockets, symlinks, devices, arbitrary commands and external access. A failed limit check stops execution with no host fallback. | UC05 R13 R15 E05 E11 |
| 009 | Build and analyze the C control pair | distinguish compiler defects from logic defects | 008 | Build seeded faulty and corrected C17 fixtures via pinned CMake, Ninja and LLVM. Record source and binary digests, compiler output, clang-tidy and analyzer results. | Fail on a seeded warning or critical finding. A missing analyzer or incomplete log yields UNKNOWN and blocks acceptance. | UC05 R11 E08 |
| 010 | Exercise the custom SIL port | observe input and clock events against an independent expectation | 009 | Implement describe, prepare, reset, step, collect and stop for SIL. Bind inputs, logical clock, seed, run ID and build. Expose first divergence and consumed input count. | Reject backward time, duplicate sequence, unspecified ties, incomplete traces and unsupported modes. Keep execution status separate from behavioral verdict. | UC06 R04 R10 E04 OQ2 sim.replay |
| 011 | Preserve runs | check repeatability | 010 005 | Compare ordered outputs of two clean project runs. | Preserve failures. Missing traces remain UNKNOWN. | UC06 UC07 R10 R11 E03 E04 |

### EP-03 · Control evidence and human decisions

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 012 | Validate the complete artifact lifecycle | revise work without erasing its history | 004 | Implement all Phase 2 artifact and link types, immutable revisions, aliases, ownership, supersession and state rules. Validate candidate membership and typed endpoints in one transaction. | Reject illegal transitions, alias reuse, history cycles and mixed revisions. Keep retired links queryable without using them as current dependencies. | UC02 UC04 R12 |
| 013 | Publish evidence by manifest | verify the input and provenance of every result | 011 012 | Bind Git revision, toolchain, inputs, run status, object length and digest to each result. Stage under runs and publish verified tag folders manifest last. | Reject incomplete folders, changed bytes, paths outside scope and cross-namespace reuse. Declare the purpose of every binary. | UC06 UC11 R16 R19 E08 |
| 014 | Protect the journal and sanitize exchanges | audit decisions without retaining secrets | 003 008 | Chain append-only events, validate receipts and retain complete sanitized prompts, outputs, calls and decisions. Reconcile a signed checkpoint with the current journal. | Reject synthetic credential markers before forwarding or persistence. Record only safe rejection metadata. Missing receipts or a broken chain stop acceptance. | UC11 R07 R16 E06 |
| 015 | Authenticate the human decision path | control every baseline and protected integration | 012 014 | Bind a fresh local session and Keychain-backed human confirmation to actor, capacity, contributors, target digest, evidence, rationale and time. Verify signatures on read. | Deny workers, cross-origin requests, expired confirmations, stale digests and independent approval by the author in any role. No signing material enters jobs or logs. | UC08 UC10 R02 R13 E02 |
| 016 | Recover an offline checkpoint | restore work after machine or storage loss | 013 015 | Restore Git, journal, objects and locks from a separate encrypted local backup. Rebuild views and replay a known scenario. Verify the checkpoint and recovery procedure. | A missing object, unavailable signing authority or digest conflict blocks writes and preserves originals. Record the separate media and key-recovery decision. | UC11 R16 E12 OQ6 |
| 017 | Enforce the solo pilot exception | distinguish owner authorization from independent review | 015 | Store scope, expiry, rationale, actor conflicts, deterministic checks and separately qualified model and prompt receipts. Keep independent reviewer credit empty and the QA gap visible. | Unknown or required human independence, unavailable escalation authority when required, absent reviewer controls or expired exception holds the gate. | UC10 R02 R03 E02 OQ8 |

### EP-04 · Author and trace the V-cycle

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 018 | Maintain requirements in a separate register | manage stakeholder, system and software intent in one place | 012 015 | Persist searchable, filterable rows with source, acceptance method, category, priority, status, owner, parent, rationale and history. Support CSV draft import and filtered export. | Check parent coverage, atomicity, testability, missing units and ambiguity for review. Reject cycles and invalid imports without partial writes. A revision retains its predecessor. | UC01 UC02 R01 R06 E05 |
| 019 | Render controlled PlantUML designs | inspect the architecture, interfaces and detailed behavior | 018 | Store editable HLD, ICD and LLD sources with requirement links. Render the approved local PlantUML engine beside the text, support source and SVG export and restore the prior revision. | Decline external includes and active content. Invalid diagrams clear stale previews and block SVG export. Compare port units, transition guards and allocations with requirements before human review. | UC03 R06 R12 E05 |
| 020 | Edit C and test specifications separately | connect each symbol and assertion to design intent | 019 011 | Code shows scoped C changes, design symbols and test links. Tests separates unit, component, integration and system inventory, expected behavior, source and replay. | Editing an oracle creates a draft requiring review. Changing C or a test marks previous results stale and prevents them from authorizing the revision. | UC05 UC06 R10 R11 |
| 021 | Refresh live impact and assignment | see which work is affected within seconds | 012 013 | Use old and new graph paths, build inputs and deleted links. Update affected owners, tests, baselines and decisions through resumable events. Meet the E09 p95 target of two seconds over 100 fixture changes. | Reject stale projection decisions. Reconnect from a saved sequence with no lost or duplicate engineer tasks. Preserve unfilled independent roles. | UC04 UC08 UC09 R12 E09 trace.diff task.route |
| 022 | Review proposals and controlled changes | compare alternatives before anything is applied | 020 021 017 | Show original and proposed content, cited reason, impact, safety and cyber questions, affected obligations and owner. Accept to draft, edit or return with rationale. Link change requests to findings. | Obtain explicit authorization before any controlled, safety-relevant or uncertain edit. Reject stale authorization, recompute edited diffs and reopen affected gates. | UC04 UC08 R04 R17 E02 risk.triage change.prepare |
| 023 | Share context with VS Code | navigate between a symbol and its verification records | 020 021 | Package a local TypeScript extension for the offline profile. Resolve current revision and symbol through the same authenticated API. Show links, diagnostics and affected tests. | A revision mismatch requests refresh. Protected actions return to the web gate. No independent decision route, extension telemetry or credential export. | UC05 UC09 R07 R12 E06 |

### EP-05 · Enforce process and KPI rules

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 024 | Lock the automotive pack and ontology | apply pack rules without changing core authority | 012 007 | Load a versioned pack manifest for ontology, checklists, templates, C generation, SIL and KPI definitions. Validate Turtle and SHACL with versioned migrations. Leave other packs and providers as contracts. | Reject unknown pack code, wider privileges, core identifier collisions and inferred equivalence between safety schemes. Preserve old revisions for replay. | UC01 UC03 R04 R08 E07 |
| 025 | Resolve process rules and applicability | apply one controlled rule set to agents and pipelines | 024 017 | Validate the Phase 4 profile, process sequence, practices, review criteria and definition of done. Bind approved tailoring with impact, scope, expiry and effective digest. Record permitted source locators and manual checks by stage. | Reject weaker controls and unsigned changes. A missing required clause, unknown applicability or unreviewed classification blocks its decision without inventing a mapping. | UC01 UC02 R01 R05 R08 E01 E07 OQ1 rule.evaluate |
| 026 | Plan work and retain process evidence | understand readiness across all selected processes | 025 021 | Track each of the 16 process plans, roles, skills, resources, interfaces and actuals. Link outcomes, practice evidence, versions, reviews and adjustments to the 80 Phase 6 positions. | Show missing, stale and disputed evidence separately. Log cycle time, defects and rework. A missed milestone opens an adjustment with owner, due date and effect review. Never infer a rating. | UC09 UC10 R02 R18 E14 OQ9 |
| 027 | Validate tests and coverage independently | know which statements and branches actually ran | 009 013 020 | Run Unity and CTest with locked test IDs. Validate the executable statement inventory and counters against hit and miss fixtures. Compare instrumented and original behavior. Capture matching LLVM branch data. | Block unsupported mappings, missing or skipped tests and incomplete counters. Never substitute line coverage. Require all mandatory tests and 100% statement and branch coverage for the item. | UC05 UC06 R10 R11 E08 OQ5 test.run |
| 028 | Calculate due KPIs at each gate | distinguish evidence gaps from measured failures | 025 026 027 006 | Evaluate K01–K13 and selected item metrics with locked source, unit, scope, comparator, threshold and checkpoint. Replay all Phase 4 metric fixtures and verify stage-specific human checklists. Show the exact contributing records. | Empty required sets, stale evidence and conflicting verdicts yield UNKNOWN. Preserve concurrent failures and hold on unknowns. Recheck K06 and K13 after the current decision. | UC01 UC06 UC10 R11 R17 E08 OQ2 metric.evaluate |

### EP-06 · Bound and evaluate local agents

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 029 | Broker the sixteen skill contracts | limit each worker to its reviewed purpose | 014 015 025 | Version all Phase 2 skill schemas, examples, checks, tool lists and pins. Issue bounded calls through typed local ports with scope, job, candidate, deadline and receipt. | Deny unknown arguments, uncontrolled shell calls, out-of-scope reads and worker attempts to approve, tag or change rules. Treat all retrieved and generated text as data. | UC04 UC05 R06 R13 E05 |
| 030 | Serialize the local model and build queue | stay within the MacBook budget | 029 008 | Use exclusive durable leases for one installed Ollama model, embeddings or VM job. Enforce offline mode, 4096 context, 3072 input, 1024 output, verified unload and Phase 3 disk and memory limits. | Refuse remote tags, automatic pulls and concurrent loads. Hold on pressure, unavailable pins, incomplete context, failed unload or limits of 300 seconds per model call and 600 per job. | UC05 UC07 R07 R15 E06 E11 OQ3 |
| 031 | Retrieve current authorized sources | ground each answer in an inspectable source | 030 024 021 | Combine scoped graph traversal, SQLite full-text search and local embeddings. Cite each claim by permitted revision or clause locator. Index findings and reviewed lessons with origin and access. | Reject mixed dimensions and obsolete, unauthorized or missing sources. Rebuild on pin changes. Label partial retrieval and hold dependent work. Run the E01 positive and abstention set. | UC02 UC04 R01 R09 E01 OQ3 |
| 032 | Evaluate a pinned skill bundle | measure behavior before giving a skill operational access | 029 030 025 | Freeze local labels and scoring rules. Expand 16 skills by eight specifications and two partitions into 256 base executions. Repeat model-exercising cases three times including a fresh load. Retain every outcome. | Reject leaked labels, unanswered checks, skipped repetitions and failed controls. Compare with the prior eligible bundle when available. Keep evaluation records out of product evidence. | UC09 R03 R08 R19 E03 E07 OQ9 |
| 033 | Draft requirements and designs with citations | turn the need into reviewable engineering proposals | 031 032 022 | In evaluation mode run the requirements author, decomposer and architect. Produce typed requirements, parent coverage, port allocations, PlantUML and linked acceptance plans for review. | Omitted thresholds, contradictions, missing source support and cycles stop the affected draft. No direct write to a baseline. | UC02 UC03 R01 R04 E01 need.draft need.split design.allocate |
| 034 | Draft code and tests under separate review | catch the logic error without changing the oracle | 033 027 017 | In evaluation mode generate scoped C and test proposals from approved fixture inputs. Run a distinct read-only reviewer model and prompt without writer conclusions. Compare the approved truth table and controlled mutant. | Catch the faulty condition and accept its corrected pair. Reject changed signatures and oracle edits. Missing reviewer qualification, false alarms and missed faults block promotion. | UC04 UC05 R03 R10 E03 OQ3 code.patch test.spec design.review |

### EP-07 · Close the repair loop

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 035 | Persist guarded V-cycle transitions | resume at the correct checkpoint after interruption | 028 029 017 | Implement the Phase 4 transition table with deterministic global guards, journaled state, gate requests, pending evidence and signed human resume. Match all transition fixtures using test doubles for side effects. | Unknown input, missing authority or evidence, invalid environment and unrecognized state hold. No automatic exit from HOLD. Preserve terminal releases. | UC01 UC06 UC10 R17 E13 |
| 036 | Triage the first wrong artifact | correct the cause while preserving the failed observation | 035 034 | Check harness and oracle integrity first. Seed separate test, code, design and requirement defects. Route each to the responsible skill and earliest affected gate with evidence. | An invalid harness or uncertain cause holds. Changed intent returns to G0. Preserve the original trace and require a regression before closure. | UC07 UC08 R04 R10 E04 |
| 037 | Stop after four failed repairs | keep a stable incident history across retries | 035 030 | Count the observation as zero. Reserve one attempt per authorized repair. Persist incidents across aliases, branches and restarts. Consume timeouts and invalid results once. Enforce 1800 active seconds per incident. | Replay a duplicate and reconcile a crash. Failure four produces one human hold with history and no fifth lease. Stop earlier on capability or budget exhaustion. | UC07 R14 R15 E10 |
| 038 | Reverify a repair through the full loop | see a failed candidate and its successor side by side | 036 037 011 022 | Use evaluation fixtures to route a logic defect to code, obtain required human decisions, add a red-then-green regression and repeat all mandatory checks on a successor. | A passing test alone cannot freeze. Preserve the old failure, invalidate affected evidence and show the exact failed or unknown obligations until resolved. | UC06 UC07 UC08 R10 R11 R14 E04 E08 |
| 039 | Coordinate one local inbox | manage assignments, findings and actions in one place | 038 026 021 | Route every task to the engineer with competence, workload, conflict, escalation reason and revision. Link risks and change requests to corrective actions, retests and closure decisions. | Duplicate events create no extra tasks. Unavailable authority, overdue blockers and unclosed conditions stay visible. No chat, email or remote tickets. | UC08 UC09 R02 R18 E14 |

### EP-08 · Review and release locally

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 040 | Review one live engineering dashboard | move from release status to the exact supporting record | 039 023 028 | Bind the approved workspace to live local projections. Show V-cycle progress, proposals, trace impact, runs, KPIs, process evidence, agents, gates and history. Provide all five perspectives in one view. | Verify keyboard and compact layouts, offline reload and stale indicators. A UI, IDE or export cannot bypass command checks. | UC04 UC09 R12 R19 E09 |
| 041 | Freeze the exact G3 evidence packet | inspect one technical candidate before signing | 038 016 028 | Prepare a read-only packet of current inputs, manifests, KPI evidence, findings, risks, reviewer checks and approvals. Request G3 only when ready and freeze the human-confirmed digest. | Reject incomplete inventories, stale approvals, unqualified reviews and open blockers. A changed candidate needs fresh review. | UC10 R16 R17 E08 gate.prepare |
| 042 | Record discipline decisions at G4 | capture rationale and conditions without editing the freeze | 041 039 017 | Present all Phase 4 disciplines including applicable safety and cyber reviews. Record approved, approved with conditions or rejected against the unchanged G3 digest with actor, rationale, evidence and timestamp. | Conditions require owner, due date, closure evidence and fresh decision. Reject self-approval and missing mandatory reviews. Recheck K06 and K13. | UC10 R02 R17 E02 OQ8 |
| 043 | Authorize a local educational tag | release only the reviewed candidate | 042 035 | In a disposable repository, prepare a read-only tag plan. The human command rechecks all current approvals, actions, KPI results, source and digest under one writer lease and verifies the resulting local tag. | Reject changed inputs, conflicts and worker writes. Identical retries have one effect. Never move a tag, push or issue a vehicle deployment claim. | UC11 R05 R13 R17 E13 release.prepare |
| 044 | Reconstruct a release from its evidence | defend each decision without the live dashboard | 043 040 016 | Generate a local Markdown, JSON and offline HTML evidence index from the manifest. Rebuild disposable views, follow claims to sources and reproduce the rehearsal scenario from a restored tag. | Detect changed objects and missing approvals. Keep licensed text, credentials and raw private exchanges out of exports. Retain the earlier failed candidate. | UC10 UC11 R05 R07 R16 E06 E12 |

### EP-09 · Qualify and demonstrate the pilot

| Proposal · ID | Title | As the pilot engineer, I want to… | Needs | Acceptance A | Acceptance B | Trace |
|---|---|---|---|---|---|---|
| 045 | Qualify the disconnected installation | prove the complete environment works on my Mac | 044 007 030 | Cold-start offline with locked dependencies and approved backup media. Execute the Phase 3 capacity workload, embedding batch, restore drill and controlled limit cases. Record peaks and verified unloads. | Any unexplained egress, failed restore, unverifiable isolation, coverage gap or capacity breach keeps the installation unqualified. | UC05 UC11 R07 R15 R16 E06 E11 E12 OQ3 OQ5 OQ6 OQ7 |
| 046 | Decide which bundles may operate | promote only the exact evaluated local skills | 045 032 034 039 | Run the Phase 6 matrix, E01–E14 and previous failures against pinned bundles. Retain scores, false alarms, missed faults, evidence and authorization. Demonstrate rollback and session-start controls. | Any omitted check, regression, unresolved judgment, same-model review or missing authority holds promotion. On drift, disable the bundle and mark affected work suspect. | UC09 UC10 R03 R08 R09 E07 OQ3 OQ8 OQ9 |
| 047 | Approve the actual item and process at G0 | begin the pilot with explicit obligations | 046 025 026 | Bind all eight project inputs including timing, tie and invalid-input policy, safety and cyber scope, source decisions, cost and schedule applicability and process approval. Record roles, open risks, scoped authority and signed item decision. | Unresolved mandatory input, assumed classification, missing competence or absent controls keeps G0 open. No fixture value or phase approval can substitute. | UC01 UC09 R04 R05 R18 E01 E14 OQ1 OQ2 OQ8 OQ9 |
| 048 | Run the approved project V-cycle through verification | establish real evidence from need to corrected behavior | 047 038 040 | Produce cited drafts, obtain G1 and G2 decisions, authorize protected integration and execute the full locked verification scope with two clean SIL runs. Resolve actual findings through controlled regression. Rerun the sealed suite before G3. | Preserve all actual outcomes. Keep evaluation inputs separate. Block freeze on unmet KPIs, missing approvals, unknown results or a human hold. | UC02 UC03 UC04 UC05 UC06 UC07 UC08 R10 R11 R14 E04 E08 E10 |
| 049 | Sign and replay the educational release | trace the accepted result back to stakeholder need | 048 044 | Complete G3 and G4 on current evidence, verify every due KPI and human decision, authorize the immutable local tag and reproduce the scenario from its manifest. Archive process gaps and review lessons. | Reconcile the signed records and full evidence chain. Any unresolved blocker leaves this story open with no tag. Retain the independence gap and make no capability or vehicle-use claim. | UC10 UC11 R02 R05 R17 E02 E13 |

## Open decisions and approval

**Fact — Open decisions.** [Phase 6 OQ1–OQ9](06-risk-register.md#open-questions-and-phase-gate) remain **to be confirmed** wherever unresolved. Exact parity with the private SpecWeave project is **to be confirmed**. The approved four-screen design and local PlantUML rendering remain in scope. No new standards mapping or capability rating is proposed.

**Proposal — Dependency interpretation.** An OQ reference identifies a decision needed for the affected activity. Synthetic work uses explicitly labelled values in isolated environments. Keep production actions disabled until the relevant decisions are recorded. OQ4 concerns a possible future GitHub destination only. It has no effect on local completion. Keep multi-user deployment, other packs, cloud providers and external notifications outside this queue.

**Proposal — Approval gate.** Approve or revise the order, acceptance criteria and first slice. Phase 8 would plan TN-001 through TN-006 day by day for one engineer. Approval grants no external publication, agent promotion, baseline or release authority.

<!-- generated:features -->

## Feature updates

**Fact —** Generated from the local feature records. These additions leave the original pilot scope and approval status unchanged.

### [F-0001](../features/F-0001.json) · Keep feature records and replay packages synchronized

**Proposal —** As the engineer, I want a feature change to update its design, work queue, plan, checks and cloud handoff together so I can reconstruct a tested version.

**Proposal — Acceptance.** Reject missing tests and unregistered changes. A failing test must leave the previous ZIP intact. A passing change must reproduce the same ZIP from a clean copy.

### [F-0002](../features/F-0002.json) · Automatic watcher startup and dashboard status

**Proposal —** As the engineer, I want synchronization to resume at sign-in or app launch and show the last verified package even if a new change is held.

**Proposal — Acceptance.** Prevent a second watcher. Distinguish a stopped or stale watcher from a current hold. Reject a damaged archive and show the most recent verified fallback.

### [F-0003](../features/F-0003.json) · Accept long item definitions and stakeholder input

**Proposal —** As a requirements author, I want to paste long documents and choose the scope of a single run without losing the rest of my input.

**Proposal — Acceptance.** Pass a source longer than 1,500 words into a generation request intact. Reopen a much larger project, reject an invented passage and verify only an exact selection reaches inference while retaining the complete original.

### [F-0004](../features/F-0004.json) · Extract a traceable stakeholder register from whole documents

**Proposal —** As a requirements engineer, I want every part of a long source processed automatically so I can review stakeholder drafts against the original text without selecting passages.

**Proposal — Acceptance.** Reconstruct the complete Unicode input from source ranges. Preserve multiple drafts per segment and all references for repeated drafts. Detect absent IDs, hold incomplete runs and resume at the interrupted chunk. Only an approved register may generate linked system drafts.

### [F-0005](../features/F-0005.json) · Process approved requirement sets through every selected V-cycle stage

**Proposal —** As an engineer, I want every approved stakeholder requirement carried through design, C units, verification and applicable validation planning, with inspectable source links and human review at each stage.

**Proposal — Acceptance.** Process 12 synthetic stakeholders across 15 selected stages. Verify every direct and reverse link, including build dependencies. Hold on stale or incomplete inputs. Resume without repeating completed branches, preserve older decisions, require a rationale and distinguish specification approval from execution evidence.

### [F-0007](../features/F-0007.json) · Repair a paused stakeholder batch with local Ollama and reviewer comments

**Proposal —** As a reviewer I can see why a batch failed and guide a local retry without discarding earlier chunks or approving incomplete requirements.

**Proposal — Acceptance.** Identify missing shall, blank, oversized and non-text drafts. Preserve completed work across reopening, isolate comments to the current batch, hold after four attempts and require comments to reopen. Block sensitive input and leave stakeholder approval manual.

### [F-0011](../features/F-0011.json) · Start with the engineer’s own project

**Proposal —** As an engineer I can start a project from my own item or stakeholder requirement without inheriting a preconfigured product, test result or approval.

**Proposal — Acceptance.** An empty store shows no projects. Blank input is rejected. A valid project starts before source approval with empty artifacts. All engineering views use project state. Local Git restore, extraction and stage checks pass.

### [F-0012](../features/F-0012.json) · Optional diagrams and offline PlantUML 1.2026.10

**Proposal —** As an engineer I can skip an invalid diagram, continue with a traceable text design and hide a failed preview without losing completed work.

**Proposal — Acceptance.** Normalize one wrapped diagram, reject external and ambiguous content, preserve approval and retry limits, restore mixed text and diagram branches from local storage and retain text designs through Git review.

### [F-0013](../features/F-0013.json) · Repair diagrams locally and continue with reviewable text

**Proposal —** As an engineer I can let generation continue across diagram errors and inspect repaired and text designs together before deciding on the stage.

**Proposal — Acceptance.** Prove one successful correction and exhaustion after four repairs, text fallback, continuation on the next requirement, restored Git diagnostics, retained links and no automatic approval. Unrelated holds must remain effective.

### [F-0014](../features/F-0014.json) · Reuse local Gemma without blocking startup

**Proposal —** As an engineer I can open my workspace while Ollama is busy and continue drafting with an already loaded Gemma without unloading it first.

**Proposal — Acceptance.** Startup makes no model calls. Generation and chat reuse matching local Gemma without forced unload. Reject wrong digests, competing models and remote aliases. A timeout must never start another runner.

### [F-0015](../features/F-0015.json) · Resume local drafting at Mac login

**Proposal —** As the engineer I want interrupted drafting to resume after sign-in without reopening the project so progress survives a restart.

**Proposal — Acceptance.** Restore interrupted work from Git, keep paused and exhausted batches stopped, and end at pending human review without approving. Opening the running app reuses its local server.

### [F-0016](../features/F-0016.json) · Observe approved project artifacts and publish a review branch

**Proposal —** As the engineer I want changed approved requirements, designs, code and tests reflected on a separate GitHub branch.

**Proposal — Acceptance.** Exclude drafts and raw inputs, block detected credentials, skip unchanged exports, preserve unrelated files and main, refuse divergent branch content and stop after four consecutive failures.

### [F-0017](../features/F-0017.json) · Diagnose GitHub sign-in and verify unattended credential reuse

**Proposal —** As an engineer I need to distinguish rejected credentials from missing write access and unavailable Keychain credentials.

**Proposal — Acceptance.** Return actionable static errors without raw Git responses. Verify the same branch with prompts disabled before reporting sign-in success.

### [F-0018](../features/F-0018.json) · Generate project C++17 unit patches at the Code stage

**Proposal —** As the engineer I want a reviewable C++17 patch per project branch after detailed design approval without specifying filenames.

**Proposal — Acceptance.** Bind current requirement tags, hold invalid output, display diffs and deviation proposals, preserve legacy C snapshots and require stage approval before test generation. Rule references remain unverified.

### [F-0019](../features/F-0019.json) · Separate model source from the public patch schema

**Proposal —** As a reviewer I want a valid code proposal when the model wraps a new unit in an extra diff.

**Proposal — Acceptance.** Recover a same-unit creation with a wrong hunk count, block foreign paths and preserve the two-field patch output.

### [F-0020](../features/F-0020.json) · Recover the local Git session after workspace restarts

**Proposal —** As the engineer I want open project tabs to reconnect after the workspace restarts without losing review progress.

**Proposal — Acceptance.** Recover after a pre-write session rejection. Preserve revision conflicts. Never retry ambiguous writes, unrecognized sessions or redirected requests.

### [F-0021](../features/F-0021.json) · Browse saved project artifacts during background generation

**Proposal —** As an engineer I want to inspect requirements and design while local generation continues.

**Proposal — Acceptance.** Show the stakeholder register, software requirements, approved designs and partial interface designs during recovery. Block foreground saves and approval. Return to live progress on demand.

### [F-0022](../features/F-0022.json) · Follow live AI generation without leaving the selected artifact

**Proposal —** As the engineer I want new drafts to appear in my selected project view while generation runs.

**Proposal — Acceptance.** Show the active stage, count and latest draft. Keep the selected requirement through checkpoint and review transitions. Ignore stale responses and preserve review gates.

### [F-0023](../features/F-0023.json) · Navigate the kbuildbot graphical artifact browser

**Proposal —** As the engineer I want to navigate requirements, design, code and tests side by side without dropdowns and follow the selected artifact through the V-cycle.

**Proposal — Acceptance.** Filter by ID or text, select a matrix cell, highlight stored links and navigate in both directions. Distinguish waiting cells from drafts and approvals. Export branch Mermaid without modifying Git.

### [F-0024](../features/F-0024.json) · Compare and revise linked artifact content

**Proposal —** As an engineer I want to edit the actual content beside its upstream and downstream artifacts and review suggested changes before applying them.

**Proposal — Acceptance.** Display real content and highlight all reachable inputs and outputs. Persist proposals separately from approvals. Require review for every affected stage. Restore the revised branch from Git with updated trace links, other branches intact and pending approvals preserved.

### [F-0025](../features/F-0025.json) · Monitor and control local agent execution

**Proposal —** As the engineer I want to see which local worker is active, monitor model use and control the current project without bypassing review gates.

**Proposal — Acceptance.** Distinguish idle and active models, display request duration and reported tokens, omit prompts from telemetry, start eligible work, pause after a draft, resume without duplicating earlier drafts and prevent retries after four failures until review.

### [F-0026](../features/F-0026.json) · Group kbuildbot agents under one project directory

**Proposal —** As a maintainer I want one directory for all agent implementations and skills while keeping existing project launchers and local data intact.

**Proposal — Acceptance.** Resolve each compatibility launcher to its canonical implementation. Load both skills. Verify the embedded browser code and detect a stale synthetic edit. Preserve V-cycle and replay behavior.

### [F-0027](../features/F-0027.json) · Execute kbuildbot agents and V-cycle transitions in Python

**Proposal —** As an engineer I want my approved local work to continue in Python after I close the UI, with existing revisions, decision history and human gates preserved.

**Proposal — Acceptance.** Match existing request hashes and trace fixtures for both intake types. Exercise all fifteen stages, compact checkpoints, stale link rejection, paused and interrupted jobs, proposal decisions, retries and Git restoration. A resumed task must not approve a stage or repeat saved drafts.

### [F-0028](../features/F-0028.json) · Independent local Python workers and versioned profiles

**Proposal —** As a factory engineer I can inspect and test each worker independently while retaining existing project history and human decisions.

**Proposal — Acceptance.** Every stage has one owner. Synthetic tests reject unsupported tools, approval outputs and incorrect patch bindings. Existing replay and local Git recovery checks preserve stage gates and trace links.

### [F-0029](../features/F-0029.json) · Local reviewed OEM decomposition and coding regression alignment

**Proposal —** As an engineer I can split requirements into components and units, inspect coverage and stop unsafe handoffs before continuing.

**Proposal — Acceptance.** Synthetic layers support branching and merging, reject stale review chains, hold unsupported safety changes and require interfaces. The coding fixture checks the pending Qwen route and C++23 contract. Import large UTF-8 text beyond 500 KiB and reject binary input without losing the prior text.

### [F-0030](../features/F-0030.json) · Reviewable web application decomposition

**Proposal —** As a web engineer I can split approved requirements into multiple observable behaviors and review web components without automotive classifications.

**Proposal — Acceptance.** Branching and inverse links cover every parent. Unsourced numeric claims are flagged. Synthetic stale approvals, missing interfaces, orphan links and skipped levels cannot advance. No legacy project changes are required.

### [F-0031](../features/F-0031.json) · Browser review for local web system requirements

**Proposal —** As an engineer I can review proposed corrections in context and approve only the version I examined.

**Proposal — Acceptance.** Reject stale, duplicate, unconfirmed or wrong-project decisions. An accepted synthetic revision creates only a local review record and never starts architecture.

### [F-0032](../features/F-0032.json) · Visible SYS.2 human approval and save confirmation

**Proposal —** As a reviewer I can identify missing fields, confirm my decision and see whether it was saved.

**Proposal — Acceptance.** Missing confirmation sends no request. Expired sessions are explained. Synthetic submission persists a decision without generating architecture.

### [F-0033](../features/F-0033.json) · Grouped web architecture with linked human review

**Proposal —** As an engineer I can allocate several system requirements to one architecture contract and review component interfaces before software decomposition.

**Proposal — Acceptance.** Reject missing allocations, stale approvals, altered views and cross-stage confirmation. Reuse cached proposals and verify upstream and downstream links. No automatic software generation.

### [F-0034](../features/F-0034.json) · Reusable web workflow, artifact colors and local project Trash

**Proposal —** As an engineer I can reuse a reviewed process without copying project records, distinguish artifact types and restore deleted projects.

**Proposal — Acceptance.** A fresh web project retains its agent settings and stops after stakeholder approval. Duplicate names have independent keys. Require confirmation and a current revision before moving to Trash. Restore the same Git revision. Show distinct type colors in the rail and board.

### [F-0035](../features/F-0035.json) · Classic AUTOSAR C coding path with preserved C++ support

**Proposal —** As an engineer I can use the existing coding stage for a project mapped to Classic AUTOSAR C while keeping the existing C++ workflow and local approval gates.

**Proposal — Acceptance.** Route the mapped C project to C11 policy and structured source/diff output. Reject invalid, cross-layer, generated, read-only and escaping paths. Check requirement tags, forbidden C constructs and local C11 syntax. Record NOT_VERIFIED for MISRA. Preserve the existing C++ contract and test. Ignore .bak files without changing them.

### [F-0036](../features/F-0036.json) · Cited approved context for Classic AUTOSAR C coding

**Proposal —** As an engineer I can inspect the approved context used by the Classic AUTOSAR C coding agent before deciding on its proposal.

**Proposal — Acceptance.** Use exact approved Git text for linked coding inputs, reject missing or foreign context, show citations with the proposal and preserve the existing approval gate.

### [F-0037](../features/F-0037.json) · Reduce repeated work in local Git checkpoint saves

**Proposal —** As an engineer I can save extraction checkpoints with less overhead and resume from the same ordered source positions.

**Proposal — Acceptance.** Restore exact saved rows and source offsets after reopening the repository, preserve earlier revisions and approval state, and reject credential-like content before publication.

### [F-0038](../features/F-0038.json) · Align Uber coding with its approved web architecture

**Proposal —** As the Uber project owner I can keep the approved web architecture visible and prevent generation in a language the project has not approved.

**Proposal — Acceptance.** Remove the Uber C++ override and policy mapping, reject coding before inference with a clear stack decision hold, and retain the existing BCM and AAD routes.

### [F-0039](../features/F-0039.json) · Uber React and Node.js TypeScript proposals

**Proposal —** As the Uber engineer I can review local TypeScript proposals against the approved web architecture.

**Proposal — Acceptance.** Route only Uber to TypeScript, reject invalid syntax, keep the existing human gate and preserve historical architecture decisions.

### [F-0040](../features/F-0040.json) · Return validated TypeScript patches from live generation

**Proposal —** As the Uber engineer I can review a typed patch returned by the local coding worker.

**Proposal — Acceptance.** A structured TypeScript model response returns a syntax-checked patch without any approval result.

### [F-0041](../features/F-0041.json) · Editable project source with downstream revalidation

**Proposal —** As an engineer I can edit a project specification and review requirements, design, code and tests against the revised input.

**Proposal — Acceptance.** Open the exact saved source, reject unchanged or unreviewed edits, regenerate through existing approval gates and reopen the previous Git revision with its original source and approvals.

### [F-0042](../features/F-0042.json) · Virtual context budget and checkpointed page drafts

**Proposal —** As an engineer I can process large source specifications through existing extraction checkpoints without silent downstream source condensation.

**Proposal — Acceptance.** Unicode reconstruction, typed overflow, adaptive splitting and cached page resumption exercised with synthetic fixtures.

### [F-0043](../features/F-0043.json) · Configurable Python runtime and Python 3.12 compatibility

**Proposal —** As an engineer I can run Teamingneers with Python 3.12 without replacing the operating system Python.

**Proposal — Acceptance.** Configured interpreter validation, workflow execution, project recovery and full offline regression checks pass.

### [F-0044](../features/F-0044.json) · Conservative semantic segmentation and heading-aware extraction

**Proposal —** As an engineer I can resume extraction past recognized headings and retain original source evidence.

**Proposal — Acceptance.** Wrapped source reconstruction and heading exclusion preserve exact source coverage and existing segment IDs in synthetic fixtures.

### [F-0045](../features/F-0045.json) · Docling structured source integration

**Proposal —** As an engineer I can import a Docling document directly into a new software factory project and review generated stakeholder requirements against original identifier candidates, structured evidence and exact source offsets without modifying saved legacy projects.

**Proposal — Acceptance.** Synthetic tests demonstrate source coverage, original ID distinction, table evidence, local intake, pause and resume, rejection, approval, Git restoration and stale evidence rejection; live semantic quality and native document conversion require separate validation.

### [F-0046](../features/F-0046.json) · Document Teamingneers architecture and local setup

**Proposal —** As an engineer I can set up, operate and verify a local checkout using the main README.

**Proposal — Acceptance.** Document prerequisites, startup, component and data flow, recovery, coding policies and verification. Check local references and setup command entry points.

### [F-0047](../features/F-0047.json) · Expand the factory architecture and supported feature guide

**Proposal —** As an engineer I can locate the relevant module and understand what each workspace feature does before operating or changing it.

**Proposal — Acceptance.** Include a folder and file map, command sequence, source trace flow, recovery flow and feature guide with local references.

### [F-0048](../features/F-0048.json) · Document a worked source-to-test example

**Proposal —** As an engineer I can follow one example from project intake through requirements, design, code and test specifications and see how an input edit affects each stage.

**Proposal — Acceptance.** Show named workers, representative saved paths, explicit approval checks, linked artifacts and observable expected changes after editing the source.

### [F-0049](../features/F-0049.json) · Edit specifications during generation and continue reviewed changes

**Proposal —** As an engineer I can switch projects, edit a specification during generation and continue the workflow after reviewing the effects of a source or intermediate artifact change.

**Proposal — Acceptance.** List projects in a keyboard-accessible select, retain source edits while waiting for pause, reject stale source edits, preserve historical approvals, and resume eligible generation only after impact review.

### [F-0050](../features/F-0050.json) · Document the v50 project switch and review workflows

**Proposal —** As an engineer I can follow the current workspace controls to revise source or artifacts and understand when work resumes.

**Proposal — Acceptance.** Document the idle and active save actions, retained draft text, source conflict handling, and downstream milestone and approval behavior.

### [F-0051](../features/F-0051.json) · Show live activity for each project in Guided Generation

**Proposal —** As an engineer I can see what each project is generating from the guided page without opening a different project or losing my review input.

**Proposal — Acceptance.** Display stage, current artifact or source chunk, saved counts and attributed model status. Exclude source and draft bodies from telemetry. Keep Feature synchronization at the bottom of the page.

### [F-0052](../features/F-0052.json) · Show saved agent output on each project card

**Proposal —** As an engineer I can read the latest saved agent result for each active project directly in Guided Generation.

**Proposal — Acceptance.** Show the latest saved requirements chunk or generated artifact with stage, model and Git revision. Keep projects separate, distinguish draft output from approvals, and bound preview size.

### [F-0053](../features/F-0053.json) · Show saved output inline in the selected project

**Proposal —** As an engineer I can read BCM, Uber or AAD output in its own project page without opening a preview card for another project.

**Proposal — Acceptance.** Show only selected project text, render it inline in white on a dark background, fall back to the saved checkpoint when live output is unavailable and keep approval controls.

### [F-0054](../features/F-0054.json) · Retry truncated Uber TypeScript output with a larger reservation

**Proposal —** As an engineer I can recover a truncated TypeScript draft without reducing approved source context or regenerating saved drafts.

**Proposal — Acceptance.** Retry Uber TypeScript generation from 2048 to 4096 output tokens, retain the context and retry limits, and pass only complete validated proposals to human review.

### [F-0055](../features/F-0055.json) · Cited Ollama proposals for missing coding inputs

**Proposal —** As an engineer facing an empty-source coding hold, I can ask Ollama for cited interface and detailed design changes and decide whether to apply them.

**Proposal — Acceptance.** Show the proposal action on the empty-source coding hold, preserve saved code and approvals during proposal generation, reject malformed output, cap proposal attempts, and require a separate human resume after applying the reviewed changes.

### [F-0056](../features/F-0056.json) · Return missing-input proposals as structured text

**Proposal —** As an engineer, I can receive the two design replacements and open questions as a review proposal.

**Proposal — Acceptance.** A schema-conforming Ollama response for the missing-input command reaches the review workflow without passing through diagram validation.

### [F-0057](../features/F-0057.json) · Cited Git and SQLite context for project coding

**Proposal —** As an engineer I can see the exact source passages, requirement and design revisions that grounded each new coding draft across project profiles.

**Proposal — Acceptance.** Retrieve only project-scoped approved evidence, preserve the existing coding gate and saved drafts, and show the Git revision plus specification, requirement, ICD and LLD citations on the new draft. Reject stale or missing trace evidence.

### [F-0058](../features/F-0058.json) · Show full local model hold details

**Proposal —** As an engineer I can read the missing inputs listed on a generation hold.

**Proposal — Acceptance.** Keep hold messages beyond 420 characters, preserve line breaks and signal truncation for messages above the bound. Preserve identical approved requirement and design inputs across retries. Reject a response that remains truncated and return only a complete validated proposal.

### [F-0059](../features/F-0059.json) · Cited local guidance for generation holds

**Proposal —** As an engineer I can review cited local Ollama guidance when generation stops and refer back to the guidance on later revisions.

**Proposal — Acceptance.** Preserve the original hold, record cited guidance separately from artifacts, require an engineer decision before retrying with it, and never accept a proposal from an obsolete context automatically.

### [F-0060](../features/F-0060.json) · Project coding policy selection and model conflict diagnostics

**Proposal —** As an engineer I can select the correct coding stack for a project and understand why its local coding model is waiting.

**Proposal — Acceptance.** List installed policies, persist an individual project selection, use it for model and language routing, guard approved code, and give actionable model conflict diagnostics.

### [F-0061](../features/F-0061.json) · Save coding policy and source revision together

**Proposal —** As an engineer I can save changes to the specification and coding policy from one dialog and verify both were recorded.

**Proposal — Acceptance.** Save a policy with or without a source edit, retain prior approved records, and close the dialog after the save succeeds. Historical Git snapshots remain readable.

### [F-0062](../features/F-0062.json) · Use approved Ollama guidance on Resume

**Proposal —** As an engineer I can see which approved instructions Resume will send and trust that stale text cannot replace them.

**Proposal — Acceptance.** Approved guidance survives reopen, takes precedence over old field text, and applies only to the selected unit. Saved drafts and stage approvals remain intact.

### [F-0063](../features/F-0063.json) · Load projects independently of checkpoint writers

**Proposal —** As an engineer I can open a saved project for review while another project continues local generation.

**Proposal — Acceptance.** Load the published snapshot while write gates are held or a different project has an incomplete intent. Reject the project with an unresolved write and retain all existing Git integrity and approval checks.

### [F-0064](../features/F-0064.json) · Source-bound stakeholder requirement rendering

**Proposal —** As an engineer I can extract reviewable obligations from structured source fragments without rewriting source intent or inventing requirements from bullet markers.

**Proposal — Acceptance.** Preserve valid normative wording, alternatives, units and prohibitions, normalize explicit must wording, keep recommendations descriptive, reject ambiguous or incomplete evidence, and preserve source IDs on resume.

### [F-0065](../features/F-0065.json) · Keep advisory passages and incomplete lists out of mandatory drafts

**Proposal —** As an engineer I can distinguish advisory language from mandatory obligations and receive a specific hold when a source list is missing from the cited span.

**Proposal — Acceptance.** Do not promote should or may into a shall obligation. Preserve the original source and checkpoint positions and hold incomplete list references for review.

### [F-0066](../features/F-0066.json) · Join source-spanning applicability exclusions

**Proposal —** As an engineer I can review a split scope exclusion as one cited note without changing the source IDs or adding a false shall requirement.

**Proposal — Acceptance.** Persist one complete exclusion and its two original citations, preserve offsets and saved rows, and keep the stakeholder approval gate.

### [F-0067](../features/F-0067.json) · Research a held requirement with cited public evidence

**Proposal —** As an engineer I can use public research to investigate a held requirement while keeping my project context local and retaining the decision gate.

**Proposal — Acceptance.** Only explicitly entered public search terms leave the workspace. A local proposal cites both source families, separates assumptions, and keeps generation held until review.

### [F-0068](../features/F-0068.json) · Preserve clearly conditioned stakeholder requirements

**Proposal —** As an engineer I can review a faithful sourced requirement even when the model would omit or move its opening condition.

**Proposal — Acceptance.** Preserve applicable source wording without changing normative strength, keep distinct semantic fields, and retain list, exclusion and informative-option behavior.

### [F-0069](../features/F-0069.json) · Show web system requirements in the Requirements workspace

**Proposal —** As a Web Application project engineer I can read generated SYS.2 requirements directly from the Requirements screen.

**Proposal — Acceptance.** Display actual SYS.2 text and acceptance criteria with source links and review status, without changing approved artifacts or decisions.

### [F-0070](../features/F-0070.json) · Show web SYS.3 architecture and PlantUML trace in Design

**Proposal —** As an engineer I can read and visually trace my web architecture directly in Design before continuing.

**Proposal — Acceptance.** Render a local PlantUML diagram linked to every allocated SYS.2 requirement, show the contract text, and preserve architecture approval state.

### [F-0071](../features/F-0071.json) · Review a SYS.3 revision without replacing its baseline approval

**Proposal —** As an engineer I can correct an architecture assumption and review the new proposal while keeping the previous decision auditable.

**Proposal — Acceptance.** Show the proposed architecture and local trace diagram with unchanged SYS.2 links, require a new review receipt, and preserve the previous proposal and approval.

### [F-0072](../features/F-0072.json) · Explore the current and future software factory architecture

**Proposal —** As an engineer I can inspect the software factory architecture and understand how the local design can evolve into governed autonomous delivery.

**Proposal — Acceptance.** Open the local guide, select runtime components, filter all twelve roles, traverse trace links in both directions and simulate successful approval and a hold after four rejected attempts. Current architecture and proposed infrastructure are clearly distinguished.

### [F-0073](../features/F-0073.json) · Render offline architecture flowcharts and navigate branching traces

**Proposal —** As an engineer I can read architecture flowcharts and navigate real trace links in my local browser, including at narrow widths.

**Proposal — Acceptance.** Render the runtime, context and future flowcharts offline. Verify worker filtering and direct and transitive trace navigation with synthetic links. Navigation and chart scrolling remain available at narrow widths.

### [F-0074](../features/F-0074.json) · Fit flowchart captions and tighten diagram spacing

**Proposal —** As a reader I can distinguish chart labels from connection arrows at a glance.

**Proposal — Acceptance.** All rendered diagram node captions fit the guide's label length budget, and the context and future diagrams use compact canvases.

### [F-0075](../features/F-0075.json) · Lead with a visual digital thread walkthrough

**Proposal —** As an engineer I can see how requirements, design, code and tests work together without reading the entire architecture reference.

**Proposal — Acceptance.** Select all four artifact cards and see the corresponding context, agent and trace relationships. Simulate an input change and failed test and inspect their distinct effects. Keep the detailed reference and sources accessible.

### [F-0076](../features/F-0076.json) · Explore the full V-cycle in one interactive diagram

**Proposal —** As an engineer I can see the complete V-cycle and follow the engineering impact of a change or an observed failure.

**Proposal — Acceptance.** Show the stages from stakeholder needs to validation, distinguish trace, memory, context and approval arrows, expose node details by pointer or keyboard, and highlight downstream requirement change and upstream unit failure paths.

### [F-0077](../features/F-0077.json) · Preserve PDF module diagrams as cited extraction context

**Proposal —** As an engineer I can resume extraction past repeated diagram labels without asking the model to infer an obligation from a diagram stereotype.

**Proposal — Acceptance.** Resume a synthetic checkpoint inside a repeated diagram and preserve IDs, offsets and empty requirement slots for diagram spans while retaining a following explicit obligation and retry guidance.

### [F-0078](../features/F-0078.json) · Record PDF control-only spans without generating obligations

**Proposal —** As an engineer I can resume PDF extraction past control-only placeholders without losing source IDs or hiding text that might contain an obligation.

**Proposal — Acceptance.** A synthetic control-only batch checkpoints without inference, retains citations and offsets, and leaves a following mixed-content requirement eligible for extraction.

### [F-0079](../features/F-0079.json) · Preserve citations across wrapped diagram signatures

**Proposal —** As an engineer I can continue extraction past split diagram call signatures and retain every source citation.

**Proposal — Acceptance.** A wrapped call with typed parameters retains its citations across a checkpoint boundary, generates no obligation and leaves following prose available for inference.

<!-- end:features -->
