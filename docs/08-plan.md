# Implementation plan · Project workspace

**Fact —** The owner closed EP-01 and TN-001 through TN-006. [Closure record](14-phase8-approval.md). The following sequence checks the current project workflow.

| Proposal · Day | Runnable result | Verification |
|---|---|---|
| 1 | Start the local workspace | An empty store lists no projects. |
| 2 | Create a named project | Reject blank input and restore the saved source from Git. |
| 3 | Process the full source | Inspect each batch and its reverse links. |
| 4 | Review generated artifacts | Reject one draft and verify downstream work waits. |
| 5 | Inspect the project history | Reopen the last revision and verify approvals and missing evidence. |

**Proposal —** Bind execution to the selected project before enabling verification runs. See [EP-02](15-ep02.md).

<!-- generated:features -->

## Feature updates

**Fact —** Generated from the local feature records. These additions leave the original pilot scope and approval status unchanged.

### [F-0001](../features/F-0001.json) · Keep feature records and replay packages synchronized

**Proposal —** Implementation sequence

1. Compare the current source inventory with the verified manifest and validate the next feature record.
2. Generate architecture, backlog, implementation, evaluation and cloud updates in a clean copy.
3. Run the original offline suite and every registered regression. Check the archive contents against the tested source.
4. Publish a new version locally, verify its checksum and retain prior versions.

**Proposal — Acceptance.** Reject missing tests and unregistered changes. A failing test must leave the previous ZIP intact. A passing change must reproduce the same ZIP from a clean copy.

### [F-0002](../features/F-0002.json) · Automatic watcher startup and dashboard status

**Proposal —** Implementation sequence

1. Register the macOS login helper and authorize access to the checkout.
2. Start the launcher and confirm a single watcher heartbeat.
3. Verify status on Overview and Guided generation and test corruption fallback in scratch storage.

**Proposal — Acceptance.** Prevent a second watcher. Distinguish a stopped or stale watcher from a current hold. Reject a damaged archive and show the most recent verified fallback.

### [F-0003](../features/F-0003.json) · Accept long item definitions and stakeholder input

**Proposal —** Implementation sequence

1. Remove input length attributes and intake rejection.
2. Review full source or an explicit excerpt and preserve both on approval.
3. Check combined request size, choose local context and exercise reload and scope tests.

**Proposal — Acceptance.** Pass a source longer than 1,500 words into a generation request intact. Reopen a much larger project, reject an invented passage and verify only an exact selection reaches inference while retaining the complete original.

### [F-0004](../features/F-0004.json) · Extract a traceable stakeholder register from whole documents

**Proposal —** Implementation sequence

1. Partition the full reviewed source and submit one local structured extraction batch at a time.
2. Validate returned source IDs, save progress, split truncated batches and expose gaps.
3. Review drafts in both trace directions and export the complete source mapping.
4. Require a human decision before drafting each linked system requirement.

**Proposal — Acceptance.** Reconstruct the complete Unicode input from source ranges. Preserve multiple drafts per segment and all references for repeated drafts. Detect absent IDs, hold incomplete runs and resume at the interrupted chunk. Only an approved register may generate linked system drafts.

### [F-0005](../features/F-0005.json) · Process approved requirement sets through every selected V-cycle stage

**Proposal —** Implementation sequence

1. Load the approved register and resolve exact parent rows by stakeholder ID.
2. Run bounded jobs with pause, retry, interruption recovery and a four-attempt hold.
3. Review all outputs together and approve or reject the stage with rationale.
4. Reopen the project, navigate individual artifacts in both directions and export the revision graph.

**Proposal — Acceptance.** Process 12 synthetic stakeholders across 15 selected stages. Verify every direct and reverse link, including build dependencies. Hold on stale or incomplete inputs. Resume without repeating completed branches, preserve older decisions, require a rationale and distinguish specification approval from execution evidence.

### [F-0007](../features/F-0007.json) · Repair a paused stakeholder batch with local Ollama and reviewer comments

**Proposal —** Implementation sequence

1. Open the saved project in the original browser and review the failed chunk in Guided generation.
2. Enter guidance in Comments for local Ollama and select Retry with Ollama and continue.
3. Inspect repair history and source links before making a separate stakeholder approval decision.

**Proposal — Acceptance.** Identify missing shall, blank, oversized and non-text drafts. Preserve completed work across reopening, isolate comments to the current batch, hold after four attempts and require comments to reopen. Block sensitive input and leave stakeholder approval manual.

### [F-0011](../features/F-0011.json) · Start with the engineer’s own project

**Proposal —** Implementation sequence

1. Separate prior project materials and preserve their records in private history.
2. Use a project list and blank intake on startup. Scope prompts, artifact views and decisions to the selected project.
3. Verify blank and populated stores, both intake paths, stage gates and Git restore. Build and inspect a clean replay archive.

**Proposal — Acceptance.** An empty store shows no projects. Blank input is rejected. A valid project starts before source approval with empty artifacts. All engineering views use project state. Local Git restore, extraction and stage checks pass.

### [F-0012](../features/F-0012.json) · Optional diagrams and offline PlantUML 1.2026.10

**Proposal —** Implementation sequence

1. Verify and embed the local renderer with its layout and decompression dependencies.
2. Validate diagram boundaries and separate optional graphics from mandatory design content.
3. Exercise single and batch recovery, reload, human gates and Git file formats.

**Proposal — Acceptance.** Normalize one wrapped diagram, reject external and ambiguous content, preserve approval and retry limits, restore mixed text and diagram branches from local storage and retain text designs through Git review.

### [F-0013](../features/F-0013.json) · Repair diagrams locally and continue with reviewable text

**Proposal —** Implementation sequence

1. Pin and review the local skill instructions and distinguish diagram errors from service failures.
2. Share the isolated renderer between generation and preview. Checkpoint feedback, bound attempts and preserve the approved source set.
3. Test single, mixed batch and Git recovery paths and verify rendering separately in a local browser.

**Proposal — Acceptance.** Prove one successful correction and exhaustion after four repairs, text fallback, continuation on the next requirement, restored Git diagnostics, retained links and no automatic approval. Unrelated holds must remain effective.

### [F-0014](../features/F-0014.json) · Reuse local Gemma without blocking startup

**Proposal —** Implementation sequence

1. Move model selection and checks from startup to inference.
2. Verify resident identity and preserve suitable context and retention.
3. Test warm reuse, offline startup, refusal and timeout behavior.

**Proposal — Acceptance.** Startup makes no model calls. Generation and chat reuse matching local Gemma without forced unload. Reject wrong digests, competing models and remote aliases. A timeout must never start another runner.

### [F-0015](../features/F-0015.json) · Resume local drafting at Mac login

**Proposal —** Implementation sequence

1. Register the workspace with the existing Mac login helper.
2. Persist restart intent and claim eligible projects one at a time.
3. Display progress and test interrupted generation through the next review gate.

**Proposal — Acceptance.** Restore interrupted work from Git, keep paused and exhausted batches stopped, and end at pending human review without approving. Opening the running app reuses its local server.

### [F-0016](../features/F-0016.json) · Observe approved project artifacts and publish a review branch

**Proposal —** Implementation sequence

1. Select a project and observe verified heads locally.
2. Test filtered snapshots and branch updates against a synthetic local repository.
3. Configure scoped Git authentication and enable the separate publisher only for authorized public text.

**Proposal — Acceptance.** Exclude drafts and raw inputs, block detected credentials, skip unchanged exports, preserve unrelated files and main, refuse divergent branch content and stop after four consecutive failures.

### [F-0017](../features/F-0017.json) · Diagnose GitHub sign-in and verify unattended credential reuse

**Proposal —** Implementation sequence

1. Map Git authentication failures to safe messages.
2. Run the review branch dry run with interactive Git followed by a noninteractive check.
3. Exercise both probes and error redaction with synthetic responses.

**Proposal — Acceptance.** Return actionable static errors without raw Git responses. Verify the same branch with prompts disabled before reporting sign-in success.

### [F-0018](../features/F-0018.json) · Generate project C++17 unit patches at the Code stage

**Proposal —** Implementation sequence

1. Bind single-item and batch generation to approved software requirements.
2. Validate structured proposals and inspect syntax trees using local Clang.
3. Compute a unified diff, present review details and store source and patch separately.
4. Exercise both intake paths and review the two changed Code request hashes.

**Proposal — Acceptance.** Bind current requirement tags, hold invalid output, display diffs and deviation proposals, preserve legacy C snapshots and require stage approval before test generation. Rule references remain unverified.

### [F-0019](../features/F-0019.json) · Separate model source from the public patch schema

**Proposal —** Implementation sequence

1. Keep the final output schema outside the internal source prompt.
2. Validate the new-file envelope before Clang checks and regenerate the final diff.

**Proposal — Acceptance.** Recover a same-unit creation with a wrong hunk count, block foreign paths and preserve the two-field patch output.

### [F-0020](../features/F-0020.json) · Recover the local Git session after workspace restarts

**Proposal —** Implementation sequence

1. Detect rejected artifact requests and read a fresh local workspace marker.
2. Retry once only with a changed session.
3. Test concurrent renewal, malformed responses, conflicts and network failures.

**Proposal — Acceptance.** Recover after a pre-write session rejection. Preserve revision conflicts. Never retry ambiguous writes, unrecognized sessions or redirected requests.

### [F-0021](../features/F-0021.json) · Browse saved project artifacts during background generation

**Proposal —** Implementation sequence

1. Separate progress from artifact browsing.
2. Expose direct links for compact screens and prevent foreground mutations.
3. Exercise navigation and approval guards with a synthetic project.

**Proposal — Acceptance.** Show the stakeholder register, software requirements, approved designs and partial interface designs during recovery. Block foreground saves and approval. Return to live progress on demand.

### [F-0022](../features/F-0022.json) · Follow live AI generation without leaving the selected artifact

**Proposal —** Implementation sequence

1. Mount the stage progress strip across project views.
2. Poll for newer Git heads and retain the active selection when hydrating.
3. Update the selected draft and offer optional navigation to the newest result.
4. Exercise stale and completed snapshots with synthetic registers.

**Proposal — Acceptance.** Show the active stage, count and latest draft. Keep the selected requirement through checkpoint and review transitions. Ignore stale responses and preserve review gates.

### [F-0023](../features/F-0023.json) · Navigate the kbuildbot graphical artifact browser

**Proposal —** Implementation sequence

1. Replace selectors with search and direct navigation.
2. Build the branch graph and full matrix from project records.
3. Refresh the panel alongside live progress and preserve selection.
4. Check all stages, branch scope, branding and navigation using synthetic projects.

**Proposal — Acceptance.** Filter by ID or text, select a matrix cell, highlight stored links and navigate in both directions. Distinguish waiting cells from drafts and approvals. Export branch Mermaid without modifying Git.

### [F-0024](../features/F-0024.json) · Compare and revise linked artifact content

**Proposal —** Implementation sequence

1. Show branch content, diagram previews and transitive highlights.
2. Pause ordinary generation at a saved checkpoint and stage the edit with its rationale.
3. Request local proposals, validate manual code and collect explicit review decisions.
4. Apply reviewed revisions with refreshed links and verify recovery in a disposable repository.

**Proposal — Acceptance.** Display real content and highlight all reachable inputs and outputs. Persist proposals separately from approvals. Require review for every affected stage. Restore the revised branch from Git with updated trace links, other branches intact and pending approvals preserved.

### [F-0025](../features/F-0025.json) · Monitor and control local agent execution

**Proposal —** Implementation sequence

1. Instrument the local inference lease with bounded session history.
2. Display active roles and model use alongside saved project progress and history.
3. Route eligible commands to the current project and retain manual approvals.
4. Exercise simulated model metrics, progress, control transitions and hold limits.

**Proposal — Acceptance.** Distinguish idle and active models, display request duration and reported tokens, omit prompts from telemetry, start eligible work, pause after a draft, resume without duplicating earlier drafts and prevent retries after four failures until review.

### [F-0026](../features/F-0026.json) · Group kbuildbot agents under one project directory

**Proposal —** Implementation sequence

1. Move the agent implementations and skill profiles under agents.
2. Keep compatible entry points and the registered login paths.
3. Bundle browser workers locally and document the source layout.
4. Verify delegation, bundle freshness and existing offline workflows.

**Proposal — Acceptance.** Resolve each compatibility launcher to its canonical implementation. Load both skills. Verify the embedded browser code and detect a stale synthetic edit. Preserve V-cycle and replay behavior.

### [F-0027](../features/F-0027.json) · Execute kbuildbot agents and V-cycle transitions in Python

**Proposal —** Implementation sequence

1. Load the stage registry and existing single and compact Git records in Python.
2. Move generation, review checks, decisions and impact handling to the local Python workflow.
3. Replace browser recovery with serial Python execution and retain the existing loopback command and polling interface.
4. Separate UI modules from agents and exercise unchanged replay expectations, synthetic Git projects and restart gates.

**Proposal — Acceptance.** Match existing request hashes and trace fixtures for both intake types. Exercise all fifteen stages, compact checkpoints, stale link rejection, paused and interrupted jobs, proposal decisions, retries and Git restoration. A resumed task must not approve a stage or repeat saved drafts.

### [F-0028](../features/F-0028.json) · Independent local Python workers and versioned profiles

**Proposal —** Implementation sequence

1. Separate records, diagram repair, supervisor and scheduler behind existing launchers.
2. Load local profiles and dispatch drafting, review, chat, link, impact, file selection and inventory work to explicit modules.
3. Check startup files, exercise each role independently and replay synthetic checkpoints and approval gates.

**Proposal — Acceptance.** Every stage has one owner. Synthetic tests reject unsupported tools, approval outputs and incorrect patch bindings. Existing replay and local Git recovery checks preserve stage gates and trace links.

### [F-0029](../features/F-0029.json) · Local reviewed OEM decomposition and coding regression alignment

**Proposal —** Implementation sequence

1. Normalize typed JSON and review one layer at a time locally.
2. Validate immediate links, numeric constraints, contracts and unit handoff fields and cache proposals.
3. Exercise synthetic gates and the pending compiler route without changing AAD.

**Proposal — Acceptance.** Synthetic layers support branching and merging, reject stale review chains, hold unsupported safety changes and require interfaces. The coding fixture checks the pending Qwen route and C++23 contract. Import large UTF-8 text beyond 500 KiB and reject binary input without losing the prior text.

### [F-0030](../features/F-0030.json) · Reviewable web application decomposition

**Proposal —** Implementation sequence

1. Read an approved register and bind a local revision to the source, profile and writer pin.
2. Process groups of ten with structured output and retain completed batches.
3. Check links and display parent, children and test oracles together. Require explicit approval before the next layer.

**Proposal — Acceptance.** Branching and inverse links cover every parent. Unsourced numeric claims are flagged. Synthetic stale approvals, missing interfaces, orphan links and skipped levels cannot advance. No legacy project changes are required.

### [F-0031](../features/F-0031.json) · Browser review for local web system requirements

**Proposal —** Implementation sequence

1. Match local candidate to the current approved register.
2. Display the proposal and earlier wording with a filter for revised families.
3. Revalidate the graph and require an explicit human decision.

**Proposal — Acceptance.** Reject stale, duplicate, unconfirmed or wrong-project decisions. An accepted synthetic revision creates only a local review record and never starts architecture.

### [F-0032](../features/F-0032.json) · Visible SYS.2 human approval and save confirmation

**Proposal —** Implementation sequence

1. Expose labeled controls and validate them before submission.
2. Show saving, session expiry and confirmed success.
3. Exercise the client and the Python request handler with synthetic data.

**Proposal — Acceptance.** Missing confirmation sends no request. Expired sessions are explained. Synthetic submission persists a decision without generating architecture.

### [F-0033](../features/F-0033.json) · Grouped web architecture with linked human review

**Proposal —** Implementation sequence

1. Validate the approved input and architecture plan.
2. Generate local contracts with bounded retries and reuse completed groups.
3. Present the architecture by component with expandable source requirements, diagram sources and separate approval.

**Proposal — Acceptance.** Reject missing allocations, stale approvals, altered views and cross-stage confirmation. Reuse cached proposals and verify upstream and downstream links. No automatic software generation.

### [F-0034](../features/F-0034.json) · Reusable web workflow, artifact colors and local project Trash

**Proposal —** Implementation sequence

1. Save a versioned preset at creation and show the saved configuration.
2. Route each web layer to a local job with explicit review boundaries.
3. Add type colors to the board, graph, rail and web reviews.
4. Move and restore project references atomically and test the synthetic workflow.

**Proposal — Acceptance.** A fresh web project retains its agent settings and stops after stakeholder approval. Duplicate names have independent keys. Require confirmation and a current revision before moving to Trash. Restore the same Git revision. Show distinct type colors in the rail and board.

### [F-0035](../features/F-0035.json) · Classic AUTOSAR C coding path with preserved C++ support

**Proposal —** Implementation sequence

1. Resolve project policy and choose the C or C++ path.
2. Use a separate Classic AUTOSAR C contract and skill with layer-aware output.
3. Check C paths and source then run the local C11 syntax compiler.
4. Keep manual approval and report MISRA status as not verified.
5. Exercise synthetic C policy and C++ preservation regressions.
6. Exercise automatic extraction repair exhaustion before manual resume and batch splitting.

**Proposal — Acceptance.** Route the mapped C project to C11 policy and structured source/diff output. Reject invalid, cross-layer, generated, read-only and escaping paths. Check requirement tags, forbidden C constructs and local C11 syntax. Record NOT_VERIFIED for MISRA. Preserve the existing C++ contract and test. Ignore .bak files without changing them.

### [F-0036](../features/F-0036.json) · Cited approved context for Classic AUTOSAR C coding

**Proposal —** Implementation sequence

1. Resolve linked inputs against a verified local Git revision.
2. Send approved text to local inference and persist the citation record with the proposal.
3. Show citations in the existing code review panel and exercise isolation with synthetic Git data.

**Proposal — Acceptance.** Use exact approved Git text for linked coding inputs, reject missing or foreign context, show citations with the proposal and preserve the existing approval gate.

### [F-0037](../features/F-0037.json) · Reduce repeated work in local Git checkpoint saves

**Proposal —** Implementation sequence

1. Profile a synthetic large checkpoint on disposable local Git.
2. Reuse string scans and Git reads within one save.
3. Exercise a restart, replay and rejected write.

**Proposal — Acceptance.** Restore exact saved rows and source offsets after reopening the repository, preserve earlier revisions and approval state, and reject credential-like content before publication.

### [F-0038](../features/F-0038.json) · Align Uber coding with its approved web architecture

**Proposal —** Implementation sequence

1. Inspect Uber architecture and its review record.
2. Remove the stale C++ routing and record the pending web stack decision.
3. Exercise project isolation and the coding hold.

**Proposal — Acceptance.** Remove the Uber C++ override and policy mapping, reject coding before inference with a clear stack decision hold, and retain the existing BCM and AAD routes.

### [F-0039](../features/F-0039.json) · Uber React and Node.js TypeScript proposals

**Proposal —** Implementation sequence

1. Map Uber to the approved TypeScript stack.
2. Generate a TypeScript module and validate syntax without running it.
3. Show the diff for human review and exercise the three project policy routes.

**Proposal — Acceptance.** Route only Uber to TypeScript, reject invalid syntax, keep the existing human gate and preserve historical architecture decisions.

### [F-0040](../features/F-0040.json) · Return validated TypeScript patches from live generation

**Proposal —** Implementation sequence

1. Separate diagnostic logging from required code validation.
2. Run the TypeScript generation regression with a synthetic model response.

**Proposal — Acceptance.** A structured TypeScript model response returns a syntax-checked patch without any approval result.

### [F-0041](../features/F-0041.json) · Editable project source with downstream revalidation

**Proposal —** Implementation sequence

1. Add the project specification viewer and editor.
2. Record the prior source and stage approvals and regenerate from a new source revision.
3. Show stage-level comparison and exercise saved revision history through the local workflow.

**Proposal — Acceptance.** Open the exact saved source, reject unchanged or unreviewed edits, regenerate through existing approval gates and reopen the previous Git revision with its original source and approvals.

### [F-0042](../features/F-0042.json) · Virtual context budget and checkpointed page drafts

**Proposal —** Implementation sequence

1. Preserve authoritative source text.
2. Plan final payload budget.
3. Checkpoint page proposals and require reconciliation rationale.

**Proposal — Acceptance.** Unicode reconstruction, typed overflow, adaptive splitting and cached page resumption exercised with synthetic fixtures.

### [F-0043](../features/F-0043.json) · Configurable Python runtime and Python 3.12 compatibility

**Proposal —** Implementation sequence

1. Configure Python 3.12 runtime.
2. Remove hardcoded system Python references.
3. Validate configurable interpreter selection.
4. Execute complete regression checks.

**Proposal — Acceptance.** Configured interpreter validation, workflow execution, project recovery and full offline regression checks pass.

### [F-0044](../features/F-0044.json) · Conservative semantic segmentation and heading-aware extraction

**Proposal —** Implementation sequence

1. Merge bounded wrapped continuations for new source plans.
2. Classify recognized standalone headings before inference.
3. Retain empty rows and existing checkpoint boundaries.

**Proposal — Acceptance.** Wrapped source reconstruction and heading exclusion preserve exact source coverage and existing segment IDs in synthetic fixtures.

### [F-0045](../features/F-0045.json) · Docling structured source integration

**Proposal —** Implementation sequence

1. Prepare a local Docling JSON document and recognize its schema at new project intake.
2. Preserve ordered text, cell coordinates, identifiers, references, provenance and digests with bounded segment plans.
3. Reuse checkpointed requirements extraction and manual review; export structured trace evidence.
4. Validate erasable TypeScript syntax without executing generated code.

**Proposal — Acceptance.** Synthetic tests demonstrate source coverage, original ID distinction, table evidence, local intake, pause and resume, rejection, approval, Git restoration and stale evidence rejection; live semantic quality and native document conversion require separate validation.

### [F-0046](../features/F-0046.json) · Document Teamingneers architecture and local setup

**Proposal —** Implementation sequence

1. Compare the current architecture and launcher scripts with the design documents.
2. Write the root setup and architecture guide and link it from the prototype guide.
3. Check documentation links and publish the verified local source archive.

**Proposal — Acceptance.** Document prerequisites, startup, component and data flow, recovery, coding policies and verification. Check local references and setup command entry points.

### [F-0047](../features/F-0047.json) · Expand the factory architecture and supported feature guide

**Proposal —** Implementation sequence

1. Map runtime and repository responsibilities from the current source.
2. Describe how the features work and where engineering verification remains manual.
3. Verify documentation links and publish the local replay archive.

**Proposal — Acceptance.** Include a folder and file map, command sequence, source trace flow, recovery flow and feature guide with local references.

### [F-0048](../features/F-0048.json) · Document a worked source-to-test example

**Proposal —** Implementation sequence

1. Check the current stage order and vault paths.
2. Write the synthetic source-to-test example and its revised threshold.
3. Verify example navigation, references and replay.

**Proposal — Acceptance.** Show named workers, representative saved paths, explicit approval checks, linked artifacts and observable expected changes after editing the source.

### [F-0049](../features/F-0049.json) · Edit specifications during generation and continue reviewed changes

**Proposal —** Implementation sequence

1. Add the project dropdown and resizable editor.
2. Use the existing checkpoint pause and source revision commands.
3. Resume eligible generation after applying impact decisions and verify pending approval boundaries.

**Proposal — Acceptance.** List projects in a keyboard-accessible select, retain source edits while waiting for pause, reject stale source edits, preserve historical approvals, and resume eligible generation only after impact review.

### [F-0050](../features/F-0050.json) · Document the v50 project switch and review workflows

**Proposal —** Implementation sequence

1. Update the source revision walkthrough.
2. Add the intermediate artifact review walkthrough.
3. Verify the guide and package the documentation locally.

**Proposal — Acceptance.** Document the idle and active save actions, retained draft text, source conflict handling, and downstream milestone and approval behavior.

### [F-0051](../features/F-0051.json) · Show live activity for each project in Guided Generation

**Proposal —** Implementation sequence

1. Capture stage progress after each saved checkpoint.
2. Expose project-scoped local telemetry and poll it independently of the review form.
3. Verify cross-project attribution, progress counts and page ordering.

**Proposal — Acceptance.** Display stage, current artifact or source chunk, saved counts and attributed model status. Exclude source and draft bodies from telemetry. Keep Feature synchronization at the bottom of the page.

### [F-0052](../features/F-0052.json) · Show saved agent output on each project card

**Proposal —** Implementation sequence

1. Capture each preview after a successful Git checkpoint.
2. Show expandable previews in the per-project cards without resetting open panels.
3. Verify checkpoint boundaries, escaping and project isolation.

**Proposal — Acceptance.** Show the latest saved requirements chunk or generated artifact with stage, model and Git revision. Keep projects separate, distinguish draft output from approvals, and bound preview size.

### [F-0053](../features/F-0053.json) · Show saved output inline in the selected project

**Proposal —** Implementation sequence

1. Replace the multi-project cards with selected-project activity.
2. Render saved output inline with checkpoint fallback.
3. Verify filtering, escaping, fallback and layout ordering.

**Proposal — Acceptance.** Show only selected project text, render it inline in white on a dark background, fall back to the saved checkpoint when live output is unavailable and keep approval controls.

### [F-0054](../features/F-0054.json) · Retry truncated Uber TypeScript output with a larger reservation

**Proposal —** Implementation sequence

1. Handle the typed truncation diagnostic inside the existing coding retry loop.
2. Keep the larger reservation for subsequent syntax repair.
3. Exercise the retry using a synthetic truncated model response.

**Proposal — Acceptance.** Retry Uber TypeScript generation from 2048 to 4096 output tokens, retain the context and retry limits, and pass only complete validated proposals to human review.

### [F-0055](../features/F-0055.json) · Cited Ollama proposals for missing coding inputs

**Proposal —** Implementation sequence

1. Add the hold action and show citations and open questions in the existing review UI.
2. Resolve revision-scoped inputs in Python and request bounded local Ollama output.
3. Save the proposal in the existing impact review and keep the stage paused after application.
4. Exercise valid and rejected proposals with synthetic data.

**Proposal — Acceptance.** Show the proposal action on the empty-source coding hold, preserve saved code and approvals during proposal generation, reject malformed output, cap proposal attempts, and require a separate human resume after applying the reviewed changes.

### [F-0056](../features/F-0056.json) · Return missing-input proposals as structured text

**Proposal —** Implementation sequence

1. Route missing-input output before the diagram-only branch.
2. Exercise the production inference path with a synthetic structured model response.

**Proposal — Acceptance.** A schema-conforming Ollama response for the missing-input command reaches the review workflow without passing through diagram validation.

### [F-0057](../features/F-0057.json) · Cited Git and SQLite context for project coding

**Proposal —** Implementation sequence

1. Extend the SQLite approved-artifact index with upstream links.
2. Resolve the coded unit's source passages from approved stakeholder trace offsets.
3. Enable retrieval for every project's Python coding worker and avoid repeating the software requirement in the model prompt.
4. Exercise document retrieval, isolation, missing passages and existing AUTOSAR behavior with synthetic Git workspaces.

**Proposal — Acceptance.** Retrieve only project-scoped approved evidence, preserve the existing coding gate and saved drafts, and show the Git revision plus specification, requirement, ICD and LLD citations on the new draft. Reject stale or missing trace evidence.

### [F-0058](../features/F-0058.json) · Show full local model hold details

**Proposal —** Implementation sequence

1. Preserve hold details in inference and checkpoint errors.
2. Wrap escaped text in guided generation.
3. Verify a synthetic multiline hold and the upper bound.
4. Exercise the existing TypeScript output reservations, context preservation, and rejection of partial drafts with synthetic responses.

**Proposal — Acceptance.** Keep hold messages beyond 420 characters, preserve line breaks and signal truncation for messages above the bound. Preserve identical approved requirement and design inputs across retries. Reject a response that remains truncated and return only a complete validated proposal.

### [F-0059](../features/F-0059.json) · Cited local guidance for generation holds

**Proposal —** Implementation sequence

1. Resolve the held unit and approved source inputs.
2. Request a bounded structured guidance response from local Ollama.
3. Show and retain proposals, citations and human decisions in Guided Generation.
4. Exercise long diagnostics, cited history and the retry review gate locally.

**Proposal — Acceptance.** Preserve the original hold, record cited guidance separately from artifacts, require an engineer decision before retrying with it, and never accept a proposal from an obsolete context automatically.

### [F-0060](../features/F-0060.json) · Project coding policy selection and model conflict diagnostics

**Proposal —** Implementation sequence

1. Expose the installed policy list in Input Specification.
2. Persist the selection with the checked project revision and honor it in local agent and web workflows.
3. Explain coding model conflicts and the retry gate.
4. Verify a saved Git policy, language routing, draft reset and approval protection.

**Proposal — Acceptance.** List installed policies, persist an individual project selection, use it for model and language routing, guard approved code, and give actionable model conflict diagnostics.

### [F-0061](../features/F-0061.json) · Save coding policy and source revision together

**Proposal —** Implementation sequence

1. Unify the specification and coding policy save flow.
2. Persist a project-scoped policy index in the checked Git revision.
3. Verify the dialog closes and the saved policy and source are both visible after reload.

**Proposal — Acceptance.** Save a policy with or without a source edit, retain prior approved records, and close the dialog after the save succeeds. Historical Git snapshots remain readable.

### [F-0062](../features/F-0062.json) · Use approved Ollama guidance on Resume

**Proposal —** Implementation sequence

1. Preserve a held unit's approved guidance during reopen.
2. Make matched approved guidance authoritative and show its exact text.
3. Verify that a retry ignores stale manual guidance.

**Proposal — Acceptance.** Approved guidance survives reopen, takes precedence over old field text, and applies only to the selected unit. Saved drafts and stage approvals remain intact.

### [F-0063](../features/F-0063.json) · Load projects independently of checkpoint writers

**Proposal —** Implementation sequence

1. Separate authenticated snapshot reads from mutation requests.
2. Verify the selected immutable revision against Git and the project journal.
3. Test project isolation and interrupted-intent handling with local synthetic repositories.

**Proposal — Acceptance.** Load the published snapshot while write gates are held or a different project has an incomplete intent. Reject the project with an unresolved write and retain all existing Git integrity and approval checks.

### [F-0064](../features/F-0064.json) · Source-bound stakeholder requirement rendering

**Proposal —** Implementation sequence

1. Classify source structure before local model extraction.
2. Use a structured evidence contract for local stakeholder drafts.
3. Render and validate exact source-bound obligations deterministically.
4. Verify the local model protocol, source provenance and legacy bullet checkpoint handling.

**Proposal — Acceptance.** Preserve valid normative wording, alternatives, units and prohibitions, normalize explicit must wording, keep recommendations descriptive, reject ambiguous or incomplete evidence, and preserve source IDs on resume.

### [F-0065](../features/F-0065.json) · Keep advisory passages and incomplete lists out of mandatory drafts

**Proposal —** Implementation sequence

1. Keep advisory passages in the request context without generating mandatory rows for them.
2. Reject incomplete list references and exercise the old-checkpoint path with synthetic source segments.

**Proposal — Acceptance.** Do not promote should or may into a shall obligation. Preserve the original source and checkpoint positions and hold incomplete list references for review.

### [F-0066](../features/F-0066.json) · Join source-spanning applicability exclusions

**Proposal —** Implementation sequence

1. Recognize complete and split negative-applicability notes.
2. Keep exclusions in checkpoint context instead of the requirements register.
3. Show their original source links in Guided Generation.
4. Test joining at a saved batch boundary with synthetic source text.

**Proposal — Acceptance.** Persist one complete exclusion and its two original citations, preserve offsets and saved rows, and keep the stakeholder approval gate.

### [F-0067](../features/F-0067.json) · Research a held requirement with cited public evidence

**Proposal —** Implementation sequence

1. Expose public search and local evidence intake at a generation hold.
2. Assemble local source passages and supplied public evidence only in local inference.
3. Validate citations and save the pending proposal.
4. Verify isolation and the retry gate with synthetic inputs.

**Proposal — Acceptance.** Only explicitly entered public search terms leave the workspace. A local proposal cites both source families, separates assumptions, and keeps generation held until review.

### [F-0068](../features/F-0068.json) · Preserve clearly conditioned stakeholder requirements

**Proposal —** Implementation sequence

1. Recognize and preserve clearly separated applicability clauses.
2. Store source evidence and fields at the checkpoint and show them in Guided Generation.
3. Verify the exact source and related list, exclusion and advisory scenarios.

**Proposal — Acceptance.** Preserve applicable source wording without changing normative strength, keep distinct semantic fields, and retain list, exclusion and informative-option behavior.

### [F-0069](../features/F-0069.json) · Show web system requirements in the Requirements workspace

**Proposal —** Implementation sequence

1. Expose read-only verified SYS.2 rows from the existing web review adapter.
2. Render them in the Requirements workspace.
3. Verify that an approved candidate loads with unchanged statements and links.

**Proposal — Acceptance.** Display actual SYS.2 text and acceptance criteria with source links and review status, without changing approved artifacts or decisions.

### [F-0070](../features/F-0070.json) · Show web SYS.3 architecture and PlantUML trace in Design

**Proposal —** Implementation sequence

1. Project saved SYS.3 contracts through the verified review adapter.
2. Generate a local PlantUML view from validated IDs and their existing links.
3. Show the contracts and diagram in the Design workspace.
4. Test the six-input trace and diagram input restrictions.

**Proposal — Acceptance.** Render a local PlantUML diagram linked to every allocated SYS.2 requirement, show the contract text, and preserve architecture approval state.

### [F-0071](../features/F-0071.json) · Review a SYS.3 revision without replacing its baseline approval

**Proposal —** Implementation sequence

1. Select and validate a proposed SYS.3 revision against the previous approved graph.
2. Route the browser and CLI through the same revised approval gate.
3. Verify the audit and linkage behavior using a synthetic contract.

**Proposal — Acceptance.** Show the proposed architecture and local trace diagram with unchanged SYS.2 links, require a new review receipt, and preserve the previous proposal and approval.

### [F-0072](../features/F-0072.json) · Explore the current and future software factory architecture

**Proposal —** Implementation sequence

1. Inspect the implementation and document its actual storage, execution and context boundaries.
2. Build a dependency-free HTML5 guide with accessible interactive explorers and synthetic inputs.
3. Exercise navigation, worker filtering, graph traversal and approval and hold behavior.

**Proposal — Acceptance.** Open the local guide, select runtime components, filter all twelve roles, traverse trace links in both directions and simulate successful approval and a hold after four rejected attempts. Current architecture and proposed infrastructure are clearly distinguished.

### [F-0073](../features/F-0073.json) · Render offline architecture flowcharts and navigate branching traces

**Proposal —** Implementation sequence

1. Reproduce the source-only diagrams and misleading linear trace in the verified guide.
2. Render offline diagrams and make individual direct trace links navigable.
3. Check browser layout and extend the interaction regression.

**Proposal — Acceptance.** Render the runtime, context and future flowcharts offline. Verify worker filtering and direct and transitive trace navigation with synthetic links. Navigation and chart scrolling remain available at narrow widths.

### [F-0074](../features/F-0074.json) · Fit flowchart captions and tighten diagram spacing

**Proposal —** Implementation sequence

1. Inspect a local browser rendering of all three diagrams.
2. Shorten tight labels and reduce unused canvas area.
3. Check node caption lengths in the interaction regression.

**Proposal — Acceptance.** All rendered diagram node captions fit the guide's label length budget, and the context and future diagrams use compact canvases.

### [F-0075](../features/F-0075.json) · Lead with a visual digital thread walkthrough

**Proposal —** Implementation sequence

1. Research published digital-thread, traceability and agent workflow patterns.
2. Build a compact synthetic walkthrough with revision context and approval gates.
3. Verify navigation, selection and both change scenarios.

**Proposal — Acceptance.** Select all four artifact cards and see the corresponding context, agent and trace relationships. Simulate an input change and failed test and inspect their distinct effects. Keep the detailed reference and sources accessible.

### [F-0076](../features/F-0076.json) · Explore the full V-cycle in one interactive diagram

**Proposal —** Implementation sequence

1. Lay out the engineering and support nodes in one offline chart.
2. Derive the impact and investigation highlights from trace edges.
3. Verify scenario reversal, reset and node keyboard interactions.

**Proposal — Acceptance.** Show the stages from stakeholder needs to validation, distinguish trace, memory, context and approval arrows, expose node details by pointer or keyboard, and highlight downstream requirement change and upstream unit failure paths.

### [F-0077](../features/F-0077.json) · Preserve PDF module diagrams as cited extraction context

**Proposal —** Implementation sequence

1. Inspect the stored retry guidance and original source spans.
2. Recognize narrow diagram structure before inference and record context citations.
3. Verify the behavior on a synthetic resumed checkpoint.

**Proposal — Acceptance.** Resume a synthetic checkpoint inside a repeated diagram and preserve IDs, offsets and empty requirement slots for diagram spans while retaining a following explicit obligation and retry guidance.

### [F-0078](../features/F-0078.json) · Record PDF control-only spans without generating obligations

**Proposal —** Implementation sequence

1. Identify the exact saved source spans.
2. Classify control-only spans before inference without rewriting source text.
3. Verify checkpoint progression and mixed-content protection.

**Proposal — Acceptance.** A synthetic control-only batch checkpoints without inference, retains citations and offsets, and leaves a following mixed-content requirement eligible for extraction.

### [F-0079](../features/F-0079.json) · Preserve citations across wrapped diagram signatures

**Proposal —** Implementation sequence

1. Inspect the saved signature and its neighboring spans.
2. Recognize split signatures and preserve their local citations.
3. Exercise boundary handling and preservation of a following normative sentence.

**Proposal — Acceptance.** A wrapped call with typed parameters retains its citations across a checkpoint boundary, generates no obligation and leaves following prose available for inference.

<!-- end:features -->
