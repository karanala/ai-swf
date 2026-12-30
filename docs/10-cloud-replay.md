# Teamingneers · Reproduction and future cloud transition

**Fact — Boundary.** This is a local source snapshot and a proposed future runbook. Nothing has been provisioned, uploaded or enabled in the cloud. Labels apply to each following block. The [implementation record](09-project-workflow.md) describes the behavior to retain. The [Phase 3 ports](03-local-architecture.md#storage-recovery-and-migration) remain the target design. The [first slice](08-plan.md) is still scoped to TN-001–006.

## What can be repeated

| Fact — Layer | Current evidence | Limit |
|---|---|---|
| Source | [Manifest](../replay/manifest.json) records SHA-256 and size for each included file. It covers both prompt implementations, inline PlantUML resources and model inventory. | No model weights, runtime installers, user projects, credentials or browser data in the bundle. A checksum needs an independently trusted copy. |
| Behavior | [Recorded paths](../replay/expected.json) capture both starting choices, target order, source revisions, serialized browser request digests and forward and reverse links. Synthetic responses fix the text for downstream steps. | No claim of equal model prose, timing, dates, random IDs or hardware behavior. |
| Engineering | The local tests exercise gate logic, context separation and project restore. | Simulated passes are not SIL results, product approvals or assessment evidence. |
| Existing projects | The UI can export decisions. | Full project transfer, replay of exact historic AI answers and server-side approval recovery are unavailable. Preserve the local Git repository, journal and any browser-only projects. |

## Rehearse now, entirely offline

**Proposal —** Use a clean directory on a trusted machine. Verify the ZIP against the separately retained checksum before unpacking. Extract into an empty folder. Run commands from the directory containing README.md. Match the observed runtime versions in the manifest where practical. Python and Node use standard libraries. Git supports the scratch history rehearsal. The offline check invokes no cloud or local model service.

```sh
printf "Archive filename including .zip "
read -r archive
shasum -a 256 -c "$archive.sha256" && unzip "$archive" -d fresh-copy
cd fresh-copy
python3 -I -B replay/verify.py
```

**Proposal —** Require a zero exit status, all active checks and every [registered feature test](11-feature-workflow.md) to pass. Stop on hash drift, fixture mismatch or missing tools. Investigate changes in a separate working copy. Never regenerate a fixture merely to clear a failure. To reproduce the ZIP from verified sources, run the command below with an unused output path.

```sh
python3 -I -B replay/verify.py --bundle ../copy.zip
```

**Proposal —** For a local Mac model smoke test, first check the approved Ollama binary at /usr/local/bin/ollama and both model digests in the inventory. Use a trusted single-user session. Port 11434 may already host pinned Gemma. Keep 11439 free for the private fallback and 19552 free when launching. Start the launcher in one terminal. Use a second terminal in the same root for the optional command. Reuse the launcher if it is already running.

```sh
python3 -I -B prototype/local.py
```

```sh
node prototype/check-projects.cjs --local
```

**Fact —** The optional smoke test uses in-memory data for a greenhouse SYS.2 proposal and a chat reply. These calls check availability and response shape. They do not verify the entire chain with a real model. URL tests use a mocked response.

## Proposal — Manual acceptance script for either environment

1. Open the [local workspace](http://127.0.0.1:19552/) or the future authenticated staging endpoint. Confirm the environment, project and model identities. Keep URL retrieval disabled for offline rehearsal.
2. Create Greenhouse A from the example sentence in [expected.json](../replay/expected.json) as an item. Enable validation. Confirm there is no call before a reasoned approval. Expect NEED-01 first. Inspect the proposal and source before each decision.
3. Save the same sentence as a UTF-8 file and create Greenhouse B as a stakeholder requirement. Approve the statement only after review. Expect SYS-01 first. Check that neither project displays the other's chat, artifacts, approvals or results.
4. In a separate authorized network test, use a controlled public HTTPS text page with the same sentence. Check the reviewed excerpt against the fixture. Reject redirects, private IPs, query strings and oversized files. Confirm model workers cannot fetch URLs. Skip public retrieval when offline and record the skip.
5. Reject a proposal, verify unchanged upstream text and zero automatic advancement. Retry with guidance. Verify the fourth unsuccessful attempt holds for a human. In a disposable copy, revise the root. Check that earlier decisions remain historical and old proposals cannot advance.
6. Run the approved path through the [stage table](09-project-workflow.md#fact--stage-and-link-contract). Inspect PlantUML locally. Verify code, test specifications, reverse links and the separate build dependency. Ask the top-right chat about the current page before and after switching artifacts. Confirm answering makes no changes.
7. Reopen a pending stage and export history. Compare stage order, source versions, links, decisions and holds. On a real model run, review content against source constraints and rerun the [agent evaluation plan](06-evaluation.md). Keep execution and release blocked without evidence.

## Proposal — Cloud architecture after separate approval

```mermaid
flowchart LR
  UI[Browser] --> API[Authenticated project API]
  API --> G[Versioned Git text]
  API --> J[Decision journal and outbox]
  API --> S[Scoped evidence storage]
  J --> Q[Leased job queue]
  Q --> W[Private inference worker]
  W --> M[Pinned self-hosted Ollama]
  W --> API
  API --> I[Optional isolated URL importer]
  I --> H[Approved HTTPS source]
  J --> R[Rebuildable trace and search views]
  R --> API
```

**Proposal —** First reproduce the local offline checks on a clean copy. After explicit cloud authorization, run those same checks on an isolated staging host using synthetic data. The current launcher assumes a Mac path, loopback Host and Origin, a child Ollama process and browser storage. Keep it private. A public deployment requires code changes. Never expose either loopback port directly. A hosted model provider requires separate approval.

## Proposal — Ordered extension backlog

**Proposal —** These work packages refine the cited stories. They are separate from the approved 49-story import. The sequence is dependency order. Each row ends with an observable acceptance check.

| Key and related stories | Depends on | Scope and exit check |
|---|---|---|
| CR-01 · TN-001, 007, 045 | Owner selects staging boundary | Pin OS, CPU/GPU, driver, browser, Python, Node, Git, Ollama and image digests. Verify model rights and hashes. Declare private network, storage, identity and compute in version-controlled infrastructure files. Rebuild twice from empty staging and compare manifests. |
| CR-02 · TN-003, 012–017 | CR-01 | Move decisions to authenticated server commands. Namespace all IDs by tenant and project. Store text revisions in Git, approvals and outbox in a transactional journal and large evidence by digest. Reject wrong tenant, stale version and unauthorized approvals. Verify duplicate submissions produce one decision. |
| CR-03 · TN-014, 018–022 | CR-02 | Port text, file, explicit URL and stakeholder shortcut. Keep only approved excerpt plus permitted provenance and extraction version. Separate the URL importer from inference, deny unapproved destinations and secrets. Compare three input paths and bad-source holds. |
| CR-04 · TN-024, 029–034 | CR-02 | Replace local child process and lock with a private model adapter and leased single-worker queue. Keep the prompt templates, model digests and options. Recheck input revisions on completion. Scope chat to authorized page and project. Test concurrent requests, denied cross-project reads, worker death and model mismatch. |
| CR-05 · TN-021, 022, 035–038 | CR-03, CR-04 | Enforce all gates and retry counts on the server. Bind each decision to project, source digest set, proposal digest, role and policy version. Rerun both recorded sequences through the real staging API with deterministic responses. Verify restored links, rejection, invalidation and fourth-attempt escalation. |
| CR-06 · TN-013, 016, 044 | CR-05 | Build versioned full project export and restore. Include root and revisions, decisions, prompts and response references after redaction, model digests, pending jobs, trace edges and evidence manifests. Import into a new namespace. Rebuild projections. Reconcile counts and hashes. Preserve prototype decisions as unauthenticated history. |
| CR-07 · TN-032, 045–049 | CR-06 | Complete staging comparison, evaluation, backup restore and rollback rehearsal. Obtain a human migration decision before production writes. Product release still needs its own gates. |

## Proposal — Cutover and rollback

**Proposal —** Freeze writes, drain jobs, record the last journal sequence and commit, snapshot encrypted data and manifests, and restore a copy under read-only staging access. Compare normalized traces, revision and evidence hashes, outstanding holds and authorization checks. Record the source manifest digest, target configuration digest, test reports, exceptions and human decision together. Switch a single writer only after acceptance. Preserve the original read-only checkpoint.

**Proposal —** On discrepancy, block writes, stop consumers and preserve both journals. If no target writes occurred, route back to the verified source checkpoint. Otherwise reconcile later decisions and evidence in order, verify the restored checkpoint and obtain human approval before resuming. Never discard divergent decisions. External disclosure and loss of keys can be irreversible.

## Fact — Open questions

| Decision | Status |
|---|---|
| Provider, region, residency, permitted data classes, external URL policy and explicit cloud authorization | To be confirmed |
| Identity provider, project roles, independence, secret custody, backup retention, recovery time and permissible data loss | To be confirmed |
| GPU and runtime compatibility, exact image and driver pins, model distribution rights, licensed standards access | To be confirmed |
| Production sizing, live quality thresholds, project transfer format approval and cutover owner | To be confirmed |

<!-- generated:features -->

## Feature updates

**Fact —** Generated from the local feature records. These additions leave the original pilot scope and approval status unchanged.

### [F-0001](../features/F-0001.json) · Keep feature records and replay packages synchronized

**Proposal —** Use the same trusted verifier on the staging copy. Require independent checksum verification and preserve prior archives for rollback. No deployment, credentials or remote publication are enabled.

### [F-0002](../features/F-0002.json) · Automatic watcher startup and dashboard status

**Proposal —** Use a managed single-writer service and health endpoint in staging. Replace macOS launchd and file locks with leases. Preserve the independent archive check and rollback to the prior verified package.

### [F-0003](../features/F-0003.json) · Accept long item definitions and stakeholder input

**Proposal —** Preserve approved scope and original text separately under project access controls. Evaluate memory and context limits on the target worker. Keep exports containing full source private. Preserve original documents across rollback.

### [F-0004](../features/F-0004.json) · Extract a traceable stakeholder register from whole documents

**Proposal —** Replace browser checkpoints with private revision-scoped jobs keyed by tenant, source digest, chunk range and model version. Replay both trace directions and failure recovery before migration. Retain earlier source revisions for rollback and protect full-text exports.

### [F-0005](../features/F-0005.json) · Process approved requirement sets through every selected V-cycle stage

**Proposal —** Use private revision-scoped jobs keyed by project, root, stage, stakeholder and approved parent IDs. Persist row results and gate decisions transactionally. Recheck authorization and coverage server-side. Retain the prior snapshot for rollback, preserve condensed context for review and never convert draft approvals into execution evidence.

### [F-0007](../features/F-0007.json) · Repair a paused stakeholder batch with local Ollama and reviewer comments

**Proposal —** Keep comments and validation diagnostics private to the authorized project. Preserve the source revision, retry counter and checkpoint atomically and restrict repair guidance to the affected batch. Never migrate pilot documents or reviewer feedback in a source package.

### [F-0011](../features/F-0011.json) · Start with the engineer’s own project

**Proposal —** Initialize new deployments without project content. Transfer approved projects separately under access controls. Require a reviewed execution adapter and fresh evidence before enabling release.

### [F-0012](../features/F-0012.json) · Optional diagrams and offline PlantUML 1.2026.10

**Proposal —** Include the pinned browser renderer and notices in the application image. Keep rendering isolated without network access. Preserve design format metadata and per-stage preferences during migration.

### [F-0013](../features/F-0013.json) · Repair diagrams locally and continue with reviewable text

**Proposal —** Bundle the same skill profile, renderer and feedback policy. Keep project data, diagnostics and inference inside the approved boundary. Restore per-branch progress and retain human decisions on migration.

### [F-0014](../features/F-0014.json) · Reuse local Gemma without blocking startup

**Proposal —** Keep loopback discovery local. Any future hosted provider needs separate authorization and equivalent identity, isolation and lifecycle checks.

### [F-0015](../features/F-0015.json) · Resume local drafting at Mac login

**Proposal —** Replace macOS login registration with a managed worker and durable queue while preserving checkpoint ownership and approval checks. No hosted services are enabled.

### [F-0016](../features/F-0016.json) · Observe approved project artifacts and publish a review branch

**Proposal —** Keep authorization per project and use a managed credential provider and serialized worker in a future hosted installation. Revoke access and stop the worker for rollback. Published history remains public.

### [F-0017](../features/F-0017.json) · Diagnose GitHub sign-in and verify unattended credential reuse

**Proposal —** Hosted workers require their own noninteractive credentials. The macOS login and Keychain remain local.

### [F-0018](../features/F-0018.json) · Generate project C++17 unit patches at the Code stage

**Proposal —** Retain server-owned paths and human gates in migration. Isolate and pin a compatible compiler worker and review analyzer licensing separately. Existing C records remain readable.

### [F-0019](../features/F-0019.json) · Separate model source from the public patch schema

**Proposal —** Keep this validation inside the trusted adapter when replacing inference providers. No new external dependency.

### [F-0020](../features/F-0020.json) · Recover the local Git session after workspace restarts

**Proposal —** Use the deployment identity provider for renewal in a future hosted setup. Keep revision checks and pre-write rejection semantics.

### [F-0021](../features/F-0021.json) · Browse saved project artifacts during background generation

**Proposal —** Preserve single-writer isolation for remote workers and expose explicit read-only snapshots.

### [F-0022](../features/F-0022.json) · Follow live AI generation without leaving the selected artifact

**Proposal —** Polling can be replaced by authenticated revision notifications. Preserve project scoping, stale revision guards and local UI state.

### [F-0023](../features/F-0023.json) · Navigate the kbuildbot graphical artifact browser

**Proposal —** The browser computes its graph locally from project records. Future hosted storage must retain tenant isolation and revisioned links. No additional external services.

### [F-0024](../features/F-0024.json) · Compare and revise linked artifact content

**Proposal —** Keep drafts isolated by project and revision. A hosted implementation needs authenticated reviewers, conditional writes and isolated diagram and compiler workers. The pilot uses only local processing.

### [F-0025](../features/F-0025.json) · Monitor and control local agent execution

**Proposal —** The session history is process-local. A hosted runtime needs tenant-scoped event storage, authenticated command authorization and single-writer coordination. No hosted dependency is added.

### [F-0026](../features/F-0026.json) · Group kbuildbot agents under one project directory

**Proposal —** Preserve the agents directory and relative launcher paths in replay packages. Build the offline HTML before deployment. No service or storage migration is required.

### [F-0027](../features/F-0027.json) · Execute kbuildbot agents and V-cycle transitions in Python

**Proposal —** Python workers can run outside a browser session. Hosted deployment still requires authenticated tenant-scoped commands, durable distributed scheduling, private storage and isolated compiler and diagram rendering. No cloud service is enabled.

### [F-0028](../features/F-0028.json) · Independent local Python workers and versioned profiles

**Proposal —** Package Python modules and their profiles together. Future process isolation requires authenticated task transport and durable checkpoint coordination. No cloud service is enabled.

### [F-0029](../features/F-0029.json) · Local reviewed OEM decomposition and coding regression alignment

**Proposal —** The CLI reads trusted local review files and calls loopback only. Hosted access would need identity controls, versioned storage and independent safety review.

### [F-0030](../features/F-0030.json) · Reviewable web application decomposition

**Proposal —** Local records and Ollama requests remain on the Mac. A future service needs authenticated review identities, storage and a separately authorized inference adapter.

### [F-0031](../features/F-0031.json) · Browser review for local web system requirements

**Proposal —** Local decisions use a browser session and filesystem records. A hosted deployment would require verified identity and shared transactional storage.

### [F-0032](../features/F-0032.json) · Visible SYS.2 human approval and save confirmation

**Proposal —** No external service added. Future hosted authentication still requires a verified identity.

### [F-0033](../features/F-0033.json) · Grouped web architecture with linked human review

**Proposal —** The plan, diagram files, decision and local model cache need isolated versioned storage and identity enforcement if hosted. No external adapter enabled.

### [F-0034](../features/F-0034.json) · Reusable web workflow, artifact colors and local project Trash

**Proposal —** Hosted migration requires tenant-scoped checkpoints, an authenticated retention policy, a single-worker lease and a versioned agent bundle. No remote storage enabled.

### [F-0035](../features/F-0035.json) · Classic AUTOSAR C coding path with preserved C++ support

**Proposal —** C toolchain, policy, source check and licensed static-analysis adapters need versioned deployment and tenant-scoped paths. No cloud services are used.

### [F-0036](../features/F-0036.json) · Cited approved context for Classic AUTOSAR C coding

**Proposal —** A hosted implementation would use a verified tenant-scoped artifact reader and preserve revision and policy identifiers in each proposal. The disposable SQLite index needs no migration.

### [F-0037](../features/F-0037.json) · Reduce repeated work in local Git checkpoint saves

**Proposal —** The optimization uses per-request state only and requires no cloud storage changes.

### [F-0038](../features/F-0038.json) · Align Uber coding with its approved web architecture

**Proposal —** The project-specific coding decision remains configuration. No external service is added.

### [F-0039](../features/F-0039.json) · Uber React and Node.js TypeScript proposals

**Proposal —** Use the same pinned project policy and a local or isolated Node validation worker. No cloud calls are required.

### [F-0040](../features/F-0040.json) · Return validated TypeScript patches from live generation

**Proposal —** No infrastructure or external service changes.

### [F-0041](../features/F-0041.json) · Editable project source with downstream revalidation

**Proposal —** Keep the same project-scoped Git revisions and human approval commands. No cloud inference or external storage is introduced.

### [F-0042](../features/F-0042.json) · Virtual context budget and checkpointed page drafts

**Proposal —** Local only; automatic dependency resolution, global semantic reconciliation and full provider integration remain unimplemented.

### [F-0043](../features/F-0043.json) · Configurable Python runtime and Python 3.12 compatibility

**Proposal —** Local runtime compatibility only; cloud and installed background service qualification remain pending.

### [F-0044](../features/F-0044.json) · Conservative semantic segmentation and heading-aware extraction

**Proposal —** Local only; Docling integration, original AUTOSAR identifier mapping and semantic qualification remain pending.

### [F-0045](../features/F-0045.json) · Docling structured source integration

**Proposal —** Local only. No cloud transfer, automatic approval, or LangExtract integration. Original documents remain separate; migration needs explicit review.

### [F-0046](../features/F-0046.json) · Document Teamingneers architecture and local setup

**Proposal —** No deployment or service change. The guide links to the existing migration design.

### [F-0047](../features/F-0047.json) · Expand the factory architecture and supported feature guide

**Proposal —** Documentation only. No deployment changes.

### [F-0048](../features/F-0048.json) · Document a worked source-to-test example

**Proposal —** Documentation only. The example uses the existing local workflow.

### [F-0049](../features/F-0049.json) · Edit specifications during generation and continue reviewed changes

**Proposal —** Retain revision checks and checkpoint pause semantics in any later hosted implementation.

### [F-0050](../features/F-0050.json) · Document the v50 project switch and review workflows

**Proposal —** Documentation only. No runtime or deployment changes.

### [F-0051](../features/F-0051.json) · Show live activity for each project in Guided Generation

**Proposal —** A future hosted endpoint would require tenant-scoped authorization and worker telemetry. The current endpoint is loopback only.

### [F-0052](../features/F-0052.json) · Show saved agent output on each project card

**Proposal —** A hosted version would need authorization scoped to each project before exposing previews. No cloud services are added.

### [F-0053](../features/F-0053.json) · Show saved output inline in the selected project

**Proposal —** No hosting changes. A future hosted endpoint still needs project-scoped authorization.

### [F-0054](../features/F-0054.json) · Retry truncated Uber TypeScript output with a larger reservation

**Proposal —** No service or infrastructure changes.

### [F-0055](../features/F-0055.json) · Cited Ollama proposals for missing coding inputs

**Proposal —** The Git revision and approval contract are unchanged. A later deployment can use the same review workflow with its configured inference adapter. Local project content is excluded from the reproducible archive.

### [F-0056](../features/F-0056.json) · Return missing-input proposals as structured text

**Proposal —** The local response contract and transport stay the same.

### [F-0057](../features/F-0057.json) · Cited Git and SQLite context for project coding

**Proposal —** A future deployment must provide a tenant-scoped verified artifact reader. The SQLite index is disposable and the proposal retains the exact evidence for auditing. No user project data enters the reproducible package.

### [F-0058](../features/F-0058.json) · Show full local model hold details

**Proposal —** No infrastructure or approval changes. The checkpoint uses the existing error field.

### [F-0059](../features/F-0059.json) · Cited local guidance for generation holds

**Proposal —** Use the same tenant-scoped Git workspace and inference contracts. Guidance does not enter the replay package and no cloud services are added.

### [F-0060](../features/F-0060.json) · Project coding policy selection and model conflict diagnostics

**Proposal —** Retain tenant-scoped policy selection in Git and deploy the same policy inventory with the inference adapter. No cloud services or project data are added to the package.

### [F-0061](../features/F-0061.json) · Save coding policy and source revision together

**Proposal —** Both files travel together within the project artifact store. The platform-level fallback mapping is unchanged.

### [F-0062](../features/F-0062.json) · Use approved Ollama guidance on Resume

**Proposal —** Reuse the same versioned workspace and approval contract with the configured inference adapter.

### [F-0063](../features/F-0063.json) · Load projects independently of checkpoint writers

**Proposal —** Keep revision-pinned reads and bounded concurrency through the artifact adapter. No hosting changes or project data in the package.

### [F-0064](../features/F-0064.json) · Source-bound stakeholder requirement rendering

**Proposal —** The same schema and deterministic validator run with any future approved inference adapter. Real project specifications remain outside the replay package.

### [F-0065](../features/F-0065.json) · Keep advisory passages and incomplete lists out of mandatory drafts

**Proposal —** The rules are local, deterministic and independent of the model provider.

### [F-0066](../features/F-0066.json) · Join source-spanning applicability exclusions

**Proposal —** Reuse the checkpoint and citation design in the local or hosted artifact adapter. No network or project data is added to replay.

### [F-0067](../features/F-0067.json) · Research a held requirement with cited public evidence

**Proposal —** Keep search and project inference separate. No project payload is sent to the public search provider and no hosted model is introduced.

### [F-0068](../features/F-0068.json) · Preserve clearly conditioned stakeholder requirements

**Proposal —** The deterministic parser and checkpoint contract are reusable with a future tenant-scoped artifact and inference adapter.

### [F-0069](../features/F-0069.json) · Show web system requirements in the Requirements workspace

**Proposal —** The existing review receipt remains authoritative. No hosted store or user data is added to replay.

### [F-0070](../features/F-0070.json) · Show web SYS.3 architecture and PlantUML trace in Design

**Proposal —** The review and trace projection can move with the workspace without external rendering services.

### [F-0071](../features/F-0071.json) · Review a SYS.3 revision without replacing its baseline approval

**Proposal —** The proposal and both receipts stay in the local artifact adapter and can move together in a future tenant-scoped deployment.

### [F-0072](../features/F-0072.json) · Explore the current and future software factory architecture

**Proposal —** The guide is portable static documentation. Proposed cloud services and controls are architectural recommendations and add no runtime dependencies or data transfer.

### [F-0073](../features/F-0073.json) · Render offline architecture flowcharts and navigate branching traces

**Proposal —** The updated guide remains portable static documentation and introduces no runtime service or dependency.

### [F-0074](../features/F-0074.json) · Fit flowchart captions and tighten diagram spacing

**Proposal —** Static presentation only. No change to service interfaces or data.

### [F-0075](../features/F-0075.json) · Lead with a visual digital thread walkthrough

**Proposal —** The guide remains offline static HTML. Sources are optional links and no live project data is used.

### [F-0076](../features/F-0076.json) · Explore the full V-cycle in one interactive diagram

**Proposal —** Static browser documentation only. No hosted service, data transfer or additional runtime dependency.

### [F-0077](../features/F-0077.json) · Preserve PDF module diagrams as cited extraction context

**Proposal —** The deterministic source processing remains portable and adds no external service or data transfer.

### [F-0078](../features/F-0078.json) · Record PDF control-only spans without generating obligations

**Proposal —** The offline deterministic rule introduces no external service or project-data transfer.

### [F-0079](../features/F-0079.json) · Preserve citations across wrapped diagram signatures

**Proposal —** Deterministic local preprocessing with no added external dependency or data transfer.

<!-- end:features -->
