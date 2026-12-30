# Teamingneers / kbuildbot

Teamingneers is a local engineering workspace for turning source specifications into traceable requirements, designs, code proposals and test specifications. The browser UI is called **kbuildbot**. Python coordinates the workflow, Ollama generates drafts on the Mac, and local Git preserves project revisions and human decisions.

This README documents the implemented architecture and the steps to set it up. Earlier architecture documents also describe proposed extensions. Use the implementation and replay evidence to determine what is supported today.

## Contents

- [Repository structure](#repository-structure)
- [Requirements and dependencies](#requirements-and-dependencies)
- [Local setup](#local-setup)
- [System architecture](#system-architecture)
- [Engineering workflow](#engineering-workflow)
- [Worked example](#worked-example-storage-bin-indicator)
- [Feature guide](#feature-guide)
- [Project data and recovery](#project-data-and-recovery)
- [Project coding policies](#project-coding-policies)
- [Verification and changes](#verification-and-changes)
- [Troubleshooting](#troubleshooting)

## Repository structure

Run setup, packaging and verification commands from the root. The repository contains the factory source. The local artifact vault is a separate Git repository and carries the engineer's project data.

```text
teamingneers/
├── README.md                 Architecture, setup and operation
├── AGENTS.md                 Rules for changing and verifying factory source
├── prototype/               Browser workspace, launchers and local persistence
│   ├── Start.command        Finder entry point
│   ├── local.py             Main Python launcher
│   ├── index.html           Bundled browser application
│   ├── ui/                  Editable browser modules
│   ├── vault.py             Git snapshots, manifests and SQLite journal
│   └── service.py           Optional Phase 8 readiness API
├── agents/                  Runtime, project orchestration and generation
│   ├── runtime.py           HTTP routing, local model requests and validation
│   ├── core/                Workflow, recovery, traceability and context
│   ├── workers/             Action-specific agent implementations
│   ├── config/              Agent parameters
│   ├── contracts/           Accepted inputs, outputs and artifact rules
│   ├── skills/              Prompts and stage instructions
│   ├── policies/            Project-to-policy mapping and engineering rules
│   ├── stages.json          Stage IDs, order and required inputs
│   └── bundle.py            Assemble editable UI modules into index.html
├── tools/                   Setup, login, decomposition and optional publishing
├── docs/                    Architecture, evidence, roadmap and runbooks
├── tests/                   Synthetic workflow and verification regressions
├── features/                Numbered source changes and acceptance criteria
├── backlog/                 Engineering backlog and generated feature inventory
├── replay/                  Offline verification, manifest and fixture runners
├── dist/                    Generated verified source packages
├── .tn-git/                 Local project Git store, journal and review data
├── .offline/                Local-only installation assets when provisioned
└── .venv/                   Optional Phase 8 Python environment
```

### Where to make a change

| Task | Files to start with |
|---|---|
| Change source intake or specification editing | [Browser requirements module](prototype/ui/requirements.js), [specification editor](prototype/ui/specification.js), [structured source](agents/core/structured_source.py), [document parsing](agents/core/document_intelligence.py), and [Docling adapter](agents/core/docling_adapter.py). |
| Add a stage or change its parent artifacts | [Stage schema](agents/stages.json), [worker registry](agents/core/registry.py), [supervisor](agents/core/supervisor.py) and the stage-specific [worker directory](agents/README.md). |
| Change retries, project limits or startup recovery | [Scheduler](agents/core/scheduler.py) and [runtime](agents/runtime.py). The supervisor defines which workflow commands may run against a saved checkpoint. |
| Change coding context or coding policy | [Cited coding memory](agents/core/coding_memory.py), [policy engine](agents/core/policy_engine.py), [compiler resolver](agents/coding_config.py), and the [C++](agents/cpp17.py), [AUTOSAR C](agents/autosar_c.py) and [TypeScript](agents/web_typescript.py) validators. |
| Change the workspace UI | Edit [prototype/ui](prototype/ui/) for modular logic and [index.html](prototype/index.html) for the page shell, styles and remaining inline application code. Rebuild with [bundle.py](agents/bundle.py). |
| Change storage, history or recovery of interrupted writes | [Artifact vault](prototype/vault.py) and [record helpers](agents/core/records.py). Test both a new project and reopening an existing snapshot. |
| Change specialized web or OEM workflows | [Web generator](tools/web_decompose.py), [browser review](agents/core/browser_review.py), [web graph rules](agents/core/web.py), and [OEM generator](tools/oem.py). |
| Change the source archive or login setup | [Feature publisher](agents/features.py), [replay verifier](replay/verify.py), [workspace login helper](tools/workspace_login.py) and [sync runtime](agents/sync_runtime.py). |

## Requirements and dependencies

| Dependency | Purpose and setup |
|---|---|
| macOS on Apple Silicon | The supported pilot and offline dependency kit use macOS arm64. Run from a trusted user account and a writable checkout. |
| Python 3 | Runs the local workspace, scheduler, Git adapter and replay tools. The source replay manifest records the Python version observed during verification. The optional Phase 8 service uses the separate pinned Python environment described below. |
| Git | Stores project artifacts in a separate local bare repository and supports replay and recovery. The workspace uses macOS Git at `/usr/bin/git`. |
| Node.js | Runs the JavaScript regression suite. Uber also needs a local Node build that supports syntax checking of TypeScript modules. Use the version recorded in the replay manifest as a reference. |
| Ollama | Required for live generation. Install the pinned model files before disconnecting. The runtime checks model identity and digest against [the local model inventory](docs/03-local-observations.json). |
| Chromium-based browser | Opens the workspace. A local Chrome executable is also needed for the Python diagram renderer. PlantUML and its browser assets are bundled. |
| Apple command-line developer tools | Supply Git and the Clang executables used to validate BCM and AAD code proposals. |
| Docling and its local assets | Required only to convert native documents into structured JSON. Importing a previously exported DoclingDocument JSON requires no Docling package. |
| Offline Phase 8 dependency kit | Required only for the separate readiness service. Use [the pinned inventory](tools/phase8-lock.json), approved wheels and the matching Python distribution. |

Functional requirements of the current pilot are project isolation, revisioned source intake, resumable generation, traceable artifacts, human decisions at approval gates, and verified local source replay. Generated test specifications are planned verification work. Running them against a product requires a configured harness and separate evidence. Human workflow approvals are local review records. Product release signing, product certification and hosted multi-user operation are outside the current pilot.

## Local setup

### 1. Prepare the checkout

Use a trusted checkout or unpack a verified source replay archive into an empty directory. From the directory containing this README, check your local tools and run the offline verification:

```sh
uname -m
python3 --version
git --version
node --version
python3 -I -B replay/verify.py
```

The replay uses synthetic inputs. It requires no Ollama connection. Match the runtime versions in [the replay manifest](replay/manifest.json) where practical.

### 2. Prepare local inference

Start Ollama and check the installed models on the Mac:

```sh
ollama list
curl --noproxy '*' -fsS http://127.0.0.1:11434/api/tags
```

The runtime uses `gemma4:12b` for drafting, `qwen3.5:4b` for review, and `qwen2.5-coder:14b` for the C and C++ coding paths. Uber TypeScript proposals use the drafting model. Check the installed digests against the local inventory. If any are missing, provision an approved local copy first. For offline use, complete this provisioning before disconnecting.

### 3. Start the workspace

Open [Start.command](prototype/Start.command) from Finder or run the following from the repository root:

```sh
python3 -I -B prototype/local.py
```

Open [kbuildbot](http://127.0.0.1:19552/) and verify the service:

```sh
curl --noproxy '*' -fsS http://127.0.0.1:19552/sync
```

Use a single workspace process for the checkout and port. The launcher opens the existing service if it is already responding. In the browser, select **New project**, choose the appropriate workflow and review the source before starting. The standalone HTML file can display a browser-storage prototype. Use the local service for Ollama, Git persistence and recovery.

### 4. Optional login and readiness services

For startup at macOS login, install the local helper first and then register the workspace. Use the same trusted checkout and grant macOS Documents access to the helper if prompted. Keep any manually launched workspace stopped while registering the service.

```sh
python3 -I -B replay/sync_runtime.py --install
python3 -I -B tools/workspace_login.py install
launchctl print "gui/$(id -u)/local.teamingneers.workspace"
```

Provision the optional Phase 8 environment only when the approved offline kit is present and there is no existing `.venv`. For an existing environment, run preflight directly. The bounded installer verifies hashes and installs without an index.

```sh
python3 -I -B tools/install_phase8.py
.venv/bin/python -I -B tools/preflight.py
```

With the environment present, the workspace can start the optional FastAPI readiness service on `127.0.0.1:19553`. Check `/ready` on that port. The later verification and execution work in the architecture plan requires further project-specific implementation. See [login and synchronization](docs/11-feature-workflow.md) and [execution scope](docs/04-execution.md).

## System architecture

Open the [interactive architecture guide](docs/teamingneers-architecture.html) in a browser to explore the current local factory and the proposed autonomy roadmap.

```mermaid
flowchart LR
    Engineer["Engineer"] --> UI["kbuildbot browser workspace"]
    UI -->|"Commands and status polling"| API["Python HTTP service · 19552"]
    API --> Scheduler["Project scheduler and recovery"]
    Scheduler --> Supervisor["V-cycle supervisor"]
    Supervisor --> Workers["Registered Python workers and contracts"]
    Workers --> Inference["Local inference lease"]
    Inference --> Shared["Ollama · 11434"]
    Inference --> Private["Private fallback · 11439"]
    API --> Vault["Local Git artifact vault"]
    Supervisor --> Vault
    Vault --> Journal["SQLite operation journal"]
    UI --> Renderer["Bundled PlantUML"]
    Workers --> Renderer
    Watcher["Feature watcher"] --> Package["Verified factory source ZIP"]
    API -->|"Package and recovery status"| UI
```

| Component | Responsibility |
|---|---|
| [Browser and UI modules](prototype/ui/) | Input specification, artifact views, trace navigation, comparisons, decision forms and progress. [index.html](prototype/index.html) is the bundled UI. |
| [Workspace launcher](prototype/local.py) and [runtime](agents/runtime.py) | Serve the UI and loopback API. Enforce local request boundaries, route commands and assemble model requests. |
| [Scheduler](agents/core/scheduler.py) | Recover eligible jobs from Git at startup. The scheduler accommodates up to three active projects, with serialized inference through the runtime lease. |
| [Supervisor](agents/core/supervisor.py) | Own stage transitions, checkpoints, revision invalidation and human decisions. |
| [Worker registry](agents/core/registry.py) and [agent directory](agents/README.md) | Select the worker for each stage and bind its skills, configuration and contracts. Workers operate within the Python process. |
| [Artifact vault](prototype/vault.py) | Validate expected revisions, write Git artifacts, verify manifests and coordinate the SQLite journal. |
| [Diagram renderer](agents/render.py) | Validate and render PlantUML locally. The workflow can propose plain-text design after failed diagram repair, subject to review. |
| [Feature watcher](agents/features.py) | Verify and package changes to factory source locally. It is separate from the project generation queues. |

### Command and generation sequence

```mermaid
sequenceDiagram
    actor Engineer
    participant Browser as kbuildbot UI
    participant API as Local HTTP service
    participant Scheduler as Recovery scheduler
    participant Git as Git vault and SQLite journal
    participant Stage as Supervisor and stage worker
    participant Model as Local Ollama
    Engineer->>Browser: Open project and choose an action
    Browser->>API: Project ID, session, expected revision and command
    API->>Scheduler: Validated workflow command
    Scheduler->>Git: Load current project and verify revision
    Git-->>Scheduler: Source, approvals, drafts and checkpoint
    Scheduler->>Stage: Prepare stage from approved parent artifacts
    loop Each source chunk or artifact unit
        Stage->>Git: Save checkpoint and attempt state
        Stage->>Model: Bounded context and expected response schema
        Model-->>Stage: Proposed artifact or diagnostic
        Stage->>Stage: Validate shape, links, context and stage rules
        Stage->>Git: Persist validated progress at a checkpoint
        Browser->>API: Poll project progress
        API-->>Browser: Saved artifacts, status and holds
    end
    Stage-->>Browser: Completed candidate and review links
    Engineer->>Browser: Approve or reject with rationale
    Browser->>API: Explicit decision on current revision
    API->>Stage: Verify the candidate and record decision
    Stage->>Git: Persist decision and trace links
    Note over Stage,Git: Approval unlocks the next stage. Rejection or pause leaves a review boundary.
```

### Source, revisions and traceability

```mermaid
flowchart TB
    Source["Input specification revision"] --> Segments["Source slices and optional Docling provenance"]
    Segments --> SYS1["SYS.1 stakeholder register"]
    SYS1 --> SYS2["SYS.2 system requirements"]
    SYS2 --> SYS3["SYS.3 system architecture"]
    SYS3 --> SWE1["SWE.1 software requirements"]
    SWE1 --> SWE2["SWE.2 software architecture"]
    SWE2 --> ICD["Interface contracts"]
    ICD --> LLD["SWE.3 detailed design"]
    LLD --> CODE["SWE.3 code units"]
    SWE1 -. "Approved requirement context" .-> CODE
    CODE --> VERIFY["Unit, component and integration test specifications"]
    SYS2 -. "Verification inputs" .-> VERIFY
    VERIFY --> SYSTEM["Software and system verification specifications"]
    SYSTEM --> VAL["Optional validation specification"]
    Source --> EDIT["Edit source and record rationale"]
    EDIT --> NEW["New Git revision and revalidation report"]
    NEW --> Segments
    EDIT --> HISTORY["Prior Git revision, approvals and trace links"]
```

The diagram shows major handoffs. For the exact parent edges and approval order, use [stages.json](agents/stages.json). The UI shows backward and forward links when inspecting an artifact. A draft belongs to particular upstream revisions. A new draft or a text match with a previous artifact still requires the engineer's decision.

### Persistence and restart flow

```mermaid
flowchart LR
    A["Validate project and expected Git head"] --> B["Write recovery payload"]
    B --> C["Journal intent"]
    C --> D["Write tree, manifest and commit"]
    D --> E["Journal staged revision"]
    E --> F["Update project Git ref"]
    F --> G["Journal completion"]
    G --> H["Expose new saved revision"]
    C -. "Interrupted write" .-> R["Hold and reconcile against journal"]
    E -. "Interrupted write" .-> R
    H --> S["Startup loads verified checkpoints"]
    S --> Q{"Eligible to resume?"}
    Q -->|Yes| W["Resume saved work"]
    Q -->|No| P["Keep deliberate pause, hold or human gate"]
```

### Service boundaries

- `127.0.0.1:19552` serves the workspace, project commands under `/artifacts`, assistant requests under `/assistant`, review views under `/web-review/`, status under `/sync`, and session-bound agent status under `/agents`.
- `127.0.0.1:11434` is the shared local Ollama endpoint. The runtime uses the private endpoint on `11439` when the shared connection is refused. Models are checked against local pins before use.
- `127.0.0.1:19553` is the optional Phase 8 readiness service.
- Project commands carry project identity, session information and an expected Git revision. Keep the workspace bound to loopback. Use the local file and text intake paths for disconnected operation. URL retrieval is an explicit user action. The [optional outbound artifact agent](docs/16-artifact-agent.md) is separate from normal workspace operation and replay.

## Engineering workflow

 1. **Intake.** Supply stakeholder or item text, a local file, or an explicitly requested URL. Each project receives its own ID. Use **Input specification** to inspect the saved input and view the impact of a plain-text revision.
 2. **Extract stakeholder requirements.** The supervisor divides large input into bounded chunks. Each local model response is validated against its source IDs before the batch advances. Source segments and draft requirements remain traceable through saved offsets and links.
 3. **Review and continue.** Verify source coverage and draft quality. A reasoned human approval authorizes the next stage. Rejection and pause preserve the review boundary.
 4. **Draft downstream artifacts.** The [stage schema](agents/stages.json) defines the exact order and inputs. It covers SYS.1 stakeholder requirements, SYS.2 system requirements, SYS.3 architecture, SWE.1 software requirements, SWE.2 software architecture, interface contracts, SWE.3 detailed design and software units, and downstream test specifications up to SYS.5 and optional VAL.1.
 5. **Review changes.** A source revision links to its previous Git checkpoint and puts affected stages back through review. Current source revision handling conservatively revalidates downstream stages. Exact text comparisons assist review. A text match alone cannot establish semantic equivalence.
 6. **Collect verification evidence.** Review code diffs, traces and test specifications in the project. Product build, execution, timing and release evidence require their own configured tools and gates.

### Intake and long documents

For structured input, upload a DoclingDocument JSON export and inspect the read-only projection, warnings and provenance before approving it. The JSON import retains element references, source offsets and recognized definition identifiers where available. A plain-text source revision detaches structured provenance from the new revision and preserves it in the previous Git checkpoint. To replace the structured input with another Docling export, use a new structured project. See [structured document intake](docs/19-docling-integration.md).

The newer [virtual context path](docs/18-virtual-context-manager.md) preflights model requests and can page long requirements and test inputs while retaining source ranges. Human reconciliation is still required for cross-page interpretation. Coding, diagram generation and all domain paths do not share identical paging support.

## Worked example: storage bin indicator

This synthetic example uses a disposable **Standard V-cycle** project with the default C++ coding path. The example artifacts show how to review a single source obligation. Actual wording, revision IDs, and the number of generated branches can vary. The example does not represent an existing project, a live model run, or test evidence.

### 1. Enter and approve the source

In kbuildbot choose **New project**, name it **Storage bin indicator — example**, select **Item definition**, and paste this specification:

> Given a valid unsigned count of items in a storage bin, show the Full indicator if and only if the count is at least 10. Counts below 10 show Not full.

Use the guided workflow to review the input, select **Extract a stakeholder set even for a single short statement**, and record a rationale such as “Source reviewed. The threshold of 10 is inclusive.” Submit the source to begin extraction. This authorizes draft generation. You still review and approve the stakeholder register separately.

The [specification editor](prototype/ui/specification.js) displays the saved source. The [supervisor](agents/core/supervisor.py) starts a source revision and passes bounded source segments to the [requirements worker](agents/workers/requirements_agent.py). The vault saves the text in `source/item.txt` and progress in `source/extraction.json`. The first source segment might appear as `S0001`. Select its source link to inspect the exact passage behind the draft.

### 2. Review the requirement chain

For each stage, the example below gives the engineer a concrete check before using **Approve stage & continue** or the equivalent approval action. Drafts and partial results use `drafts/` paths in the project snapshot. The paths in the table are the representative approved paths for a one-row register.

| Stage and worker | Example output and trace | Git artifact | What to check before approving |
|---|---|---|---|
| **SYS.1 Stakeholder requirements** · [Requirements](agents/workers/requirements_agent.py) | `STK-0001` · The operator shall see Full when the valid count is at least 10, and Not full otherwise. Links back to `S0001`. | `requirements/stakeholder/0001.md` | Confirm the inclusive threshold and the two outcomes directly against the source. Confirm there are no unexplained passages. |
| **SYS.2 System requirements** · [Decomposition](agents/workers/decomposition_agent.py) | `SYS-0001` · For a valid unsigned count, the system shall report Full for counts of 10 or more and Not full below 10. Derives from the approved stakeholder requirement. | `requirements/system/0001.md` | Check both outputs at the boundary. Reject added timing, hardware or invalid-input requirements unless supported by the input. |
| **SYS.3 System architecture** · [Architecture](agents/workers/architecture_agent.py) | `SAR-0001` · A count source supplies the current count to the indicator software, which supplies the classification to the display. Allocates the system requirement. | `design/system/0001.puml` | Check component responsibilities and the direction of the count and classification signals. |
| **SWE.1 Software requirements** · [Decomposition](agents/workers/decomposition_agent.py) | `SWR-0001` · The classification routine shall return true for counts at least 10 and false otherwise. Uses the approved system requirements and architecture. | `requirements/software/0001.md` | Confirm that the Boolean contract preserves the user-visible behavior and does not quietly change the threshold. |

For a revisioned upstream link the UI may display a value such as `SWR-01@G6/SWR-0001`. The first part identifies the approved register revision. The second identifies the row. The actual references are recorded in `trace/links.json`.

### 3. Review design and code

| Stage and worker | Example output | Git artifact | Human review |
|---|---|---|---|
| **SWE.2 Software architecture** · [Architecture](agents/workers/architecture_agent.py) | Assign the decision to a pure classifier. The display adapter maps its Boolean result to Full or Not full. | `design/software/0001.puml` | Check that classification and display responsibilities are separate. |
| **Interface contract** · [Design](agents/workers/design_agent.py) | In this example, `isFull(std::uint16_t count)` accepts a count in the agreed range and returns `bool`. | `design/interface/0001.puml` | Confirm the chosen representation with the count source and display owners. A 16-bit range is an example interface decision that must be reviewed. |
| **SWE.3 Detailed design** · [Design](agents/workers/design_agent.py) | Compare the count with the inclusive limit and return the result. | `design/detailed/0001.puml` | Inspect the local PlantUML preview and compare the algorithm with the interface and software requirement. A plain-text fallback uses `.md` and still needs review. |
| **SWE.3 Software unit** · [Coding](agents/workers/coding_agent.py) and [C++ validator](agents/cpp17.py) | Produce a requirement-tagged implementation and unified diff. | `code/unit/0001.cpp` and `code/unit/0001.patch.json` | Compare the diff to the approved detailed design. Review behavior, assumptions and any deviations before approving the coding stage. |

The following is an illustrative implementation of that design:

```cpp
#include <cstdint>

// @req SWR-0001
[[nodiscard]] bool isFull(std::uint16_t count) {
    constexpr std::uint16_t fullThreshold{10U};
    return count >= fullThreshold;
}
```

Clang syntax and selected policy checks help screen the proposal. The engineer still checks whether the implementation satisfies the approved behavior and can be integrated with the display.

### 4. Review the test specifications

The [test worker](agents/workers/test_agent.py) uses the approved artifacts specified for each stage in [stages.json](agents/stages.json). There is a separate review action for each proposed register. In this example, the key boundary cases are **count 9 → Not full**, **count 10 → Full**, and **count 11 → Full**.

| Stage | Example verification objective | Git artifact |
|---|---|---|
| **SWE.4 Unit** | Call `isFull` with 9, 10 and 11. Expect false, true and true. | `tests/unit/0001.md` |
| **SWE.5 Component** | Feed known counts to the classifier component and verify its classification output. | `tests/component/0001.md` |
| **SWE.5 Software integration** | Verify that the count adapter preserves the boundary value and that the display adapter correctly maps the result. | `tests/software-integration/0001.md` |
| **SWE.6 Software** | Check the assembled software against the approved two-outcome software requirement across the boundary. | `tests/software/0001.md` |
| **SYS.4 System integration** | Verify the installed count source, software boundary and display exchange the expected count and classification. | `tests/system-integration/0001.md` |
| **SYS.5 System** | Supply a known count and check the operator-visible indicator. | `tests/system/0001.md` |
| **VAL.1 Optional validation** | With a representative operator, check that the two indicator states meet the original operational need. | `tests/validation/0001.md` |

Approve a test specification once its inputs, expected outcomes and upstream links are suitable. Test execution requires a project harness and recorded results. The expected outcomes in this walkthrough are examples, with no execution claim.

### 5. Change the source and check the impact

Use the header **project dropdown** to reopen the example, then open **Input specification** from any artifact view. The editor is resizable and remains editable during background generation. Replace **10** with **12** in both sentences and enter the rationale “Increase the full threshold to 12 to match the revised operating definition.”

- If the project is idle, choose **Save revision and start revalidation**.
- If generation is active, choose **Pause and save revision**. The workspace waits for the active draft to finish and save, then reloads the checkpoint before submitting your edit. The typed text remains in the dialog while you wait.
- If another action changed the source or opened an impact review, the workspace holds the save. Copy the text from the dialog and reopen the latest specification before applying your revision.

1. The [supervisor](agents/core/supervisor.py) records the revised source, rationale, earlier Git revision and prior stage approvals. Current approvals are cleared for the new source lineage. Earlier artifacts and decisions remain in Git history.
2. Stakeholder extraction restarts from the revised input. Verify the new source citations and approve the SYS.1 register before the next stage runs.
3. Open **Downstream revalidation** while reviewing the new stages. It reports exact text matches and differences against previous approvals. Review whether the unchanged topology and interface still fit, and check that the software requirement, detailed design and code use 12.
4. Expect a code diff replacing `fullThreshold{10U}` with `fullThreshold{12U}`. Verify that count **10 now produces Not full** and that the new boundary cases are **11 → Not full**, **12 → Full**, and **13 → Full**.
5. Review and approve each regenerated stage. Historical approvals apply to the old source revision. Check the decision and trace records in `reviews/decisions.json` and `trace/links.json` if you need to reconstruct the change.

The current implementation deliberately revalidates all downstream stages after a source edit. The example shows where to reuse engineering judgment when diagrams or interfaces still look the same.

### 6. Edit an intermediate artifact and continue

To refine the design without changing the source, select the detailed design unit and choose **Edit**. For example, clarify that the comparison uses an inclusive threshold of 12 and returns a Boolean to the display adapter. Save with a rationale to open **Impact review**. If generation is active, the artifact editor waits for a saved checkpoint before submitting.

Review the affected code and test proposals by following their trace links. Accept the proposed revision or record why the current artifact can be kept. Applying the reviewed set saves new artifact revisions and updates affected links. An unfinished eligible milestone resumes generation. A complete draft awaiting approval stays at its gate. A held stage or exhausted retry budget still requires review before work continues.

## Feature guide

| Feature | How to use it | What the system does |
|---|---|---|
| Project management | Use the project dropdown to switch projects. Open **Manage projects** for project maintenance. | Saves state under its project ID. The project list and recovery read the local vault. Trash and restore use separate Git refs so a project can be restored without losing its history. |
| Source specification | Open **Input specification** from the header to read or edit the saved text in a resizable window. Enter a rationale. If generation is active, saving waits for a paused checkpoint. | Saves a new source revision, preserves prior approval records in Git, starts extraction, and shows a stage-by-stage comparison as outputs are regenerated. |
| Long and structured intake | Choose plain text, file input, or a prepared Docling JSON file. Review any parsing warnings. | Stores a reviewed projection with source offsets and, where available, document element references and provenance. Extraction keeps a resumable cursor. |
| Requirements and design | Start the workflow, inspect proposed requirements and open diagrams from the Design view. | Workers draft artifacts from approved parents. PlantUML renders locally. Bounded repair and a text design fallback keep diagram failures reviewable. |
| Code proposals | At the coding stage, inspect the source and diff before taking a decision. | Resolves the project policy and validates source locally. The proposal records its requirement link, and supported Classic AUTOSAR C proposals retain cited approved context. |
| Test specifications | Open **Tests** after the relevant design and code approvals. | Drafts case specifications and upstream links. Actual build, test execution, coverage and release evidence depend on separate product tooling. |
| Traceability and impact | Select an artifact in the workspace and follow its source and downstream links. Inspect the review when revising a unit. | Maintains typed parent links and proposes changes for affected artifacts. Review each proposed change before applying it. Applying the review starts the next eligible unfinished milestone or returns to an existing proposal awaiting approval. |
| Contextual assistant | Use **ask kbot** from the current project page. | Sends bounded page context through local inference. Chat is advisory and follows a separate action from editing or approval. |
| Generation control | Select a project and open **Guided Generation**. Its progress and **Latest saved output** appear inline. Switch projects with the header dropdown. | Shows the milestone, chunk or artifact, saved progress, and model when it is running. Saved draft previews remain available from the current checkpoint when a project is paused or held. Feature synchronization appears at the bottom. Use the Agent Control Center for request history. |
| Specialized web and OEM workflows | Use the supported project workflow and its corresponding review or CLI path. | Builds structured decomposition or architecture candidates. The web review presents SYS.2 and SYS.3 graphs and verifies the candidate and prior decision before recording approval. See [web](agents/Web.md) and [OEM](agents/OEM.md). |
| Local baselines and history | Use the Git area to inspect revisions and baseline a reviewed state. | Records the revision and preserves history. A baseline is an engineering reference. |
| Source replay and optional outbound publishing | Check the local package in sync status. Configure outbound publishing only as a separate authorized operation. | The watcher packages factory source after offline verification. The separately configured artifact agent selects approved project artifacts and has its own operational boundary. |

### Context assembly and validation

The worker takes the current task, project policy and approved source links as inputs. Text inputs are checked against model budgets, and supported requirements and test paths can split oversized inputs into source pages. Classic AUTOSAR C coding also reads a verified Git snapshot and resolves approved requirement and design text in a temporary SQLite index. Cited inputs remain available with the proposal for review.

The system treats model text as candidate data. Artifact schemas, source identifiers and approved revision links are checked before storing results. Code validation is language-specific. The approval decision, accepted baseline, executed test result and signed release are distinct records or milestones, and each requires its own evidence or authorized action.

## Project data and recovery

| Location | Contents |
|---|---|
| `.tn-git/artifacts.git` | Local bare Git store. Each project is under `refs/heads/projects/<project-id>`. |
| `.tn-git/journal.sqlite` | Append-only intent, staged and complete records for Git operations. |
| `.tn-git/pending-<command>.json` | Payload used to reconcile an interrupted write. |
| `project.json` and `workspace.json` within a project revision | Project metadata and the saved workflow state. |
| `source/item.txt`, `source/extraction.json`, optional `source/docling-evidence.json` | Source, extraction checkpoints and structured source evidence. |
| `requirements/`, `design/`, `code/`, `tests/`, `drafts/` | Stage artifacts, with draft material separated from approved outputs. |
| `reviews/decisions.json`, `trace/links.json`, `manifest.json` | Human decision history, artifact links and content digests. |
| `dist/`, `replay/manifest.json` | Versioned factory source archives and their source inventory. |

For read-only inspection from the checkout, replace the placeholder with the project ID:

```sh
git --git-dir=.tn-git/artifacts.git for-each-ref refs/heads/projects/
git --git-dir=.tn-git/artifacts.git show 'refs/heads/projects/PROJECT_UUID:project.json'
git --git-dir=.tn-git/artifacts.git show 'refs/heads/projects/PROJECT_UUID:source/item.txt'
```

A normal write checks the current head and manifest, records journal intent, stages a commit, updates the ref and records completion. Interrupted or inconsistent writes require reconciliation. Use the workspace recovery action and inspect the held command. Avoid editing refs or journal rows directly.

Closing the browser leaves accepted work running. Before an intentional restart, pause active generation from the workspace and wait for the saved checkpoint. A new server scans eligible jobs. Deliberately paused jobs and jobs awaiting human decisions remain at their gates. Resume a deliberately paused job from its project after the restart.

For backup, use a protected local destination and capture the relevant checkout plus a consistent copy of `.tn-git` while writes are paused or stopped. Preserve original specifications, offline dependency media and model data separately. The replay archive excludes local project history, model weights and credentials. It is a source reproduction package rather than a project backup.

## Project coding policies

The runtime resolves the project ID using [policy mappings](agents/policies/project_policies.json) and [coding configuration](agents/config/coding.json).

| Project | Coding path | Verification boundary |
|---|---|---|
| BCM | Classic AUTOSAR C11 with Clang | Policy and syntax checks. Cited coding context comes from an approved Git revision and a temporary SQLite index. |
| AAD | C++23 with Clang++, under its MISRA C++ policy and configured C++ extensions | Syntax and selected local rules. The policy baseline and compiler mode are distinct settings. |
| Uber | React with TypeScript for the frontend and Node.js with TypeScript for the backend | Local Node syntax validation of proposals. Full application type checks, dependencies and integration require project tooling. |

Code generation produces proposals and diffs. Syntax validation provides no proof of functional correctness, MISRA compliance or release readiness. Review dependency assumptions, defaults, timing and any generated test claims before approval.

## Verification and changes

Run the offline suite from the repository root:

```sh
python3 -I -B replay/verify.py
```

Useful focused checks include:

```sh
python3 -I -B agents/bundle.py --check
python3 -I -B tests/python_scheduler.py
node tests/git_workspace.cjs
node tests/long_source.cjs
```

After editing browser modules, rebuild with `python3 -I -B agents/bundle.py`. Follow [AGENTS.md](AGENTS.md) and the [local feature workflow](docs/11-feature-workflow.md) for repository changes. Factory publication generates versioned archives locally. For an archive received separately, compare its SHA-256 against a trusted checksum and run replay from a clean extraction. See [replay and migration](docs/10-cloud-replay.md).

## Troubleshooting

| Symptom | Check |
|---|---|
| Workspace is unreachable | Check `/sync`, the configured login service and `~/Library/Logs/Teamingneers-workspace.log`. Confirm that exactly one intended server owns port 19552. |
| Generation is held | Inspect the project error, its saved checkpoint, the pinned local model and Agent Control Center. Review corrective guidance before retrying. |
| Browser looks stale after an update | Confirm the active service has been restarted on the intended source version, then reload the local page. |
| Code or a diagram fails validation | Read the diagnostic and cited approved inputs. Review the corrected proposal at the same gate. |
| Git reports a held command or revision mismatch | Reopen the current project revision. Use human reconciliation for interrupted operations and retain the journal. |
| Source archive is held | Inspect the verification log and manifest drift. Use the feature workflow and rerun every affected regression. |

For deeper design and roadmap material, see [architecture](docs/02-architecture.md), [project workflow](docs/09-project-workflow.md), [agents](agents/README.md), [engineering and evidence](docs/04-engineering.md), [backlog](docs/07-backlog.md) and [implementation plan](docs/08-plan.md).
