# Project architecture

**Fact —** The local launcher serves one workspace. The optional FastAPI service on port 19553 redirects to the same workspace and exposes runtime readiness. The watcher tracks product source changes separately from private project data.

```mermaid
flowchart LR
  Engineer --> Workspace
  Workspace -->|Project ID and revision| API[Loopback service 19552]
  API -->|Checked command| Scheduler[Python scheduler]
  Scheduler --> Worker[Python V-cycle and impact workers]
  Worker <-->|Revision and checkpoint| Git[Local Git and SQLite journal]
  Git -->|Saved jobs on startup| Scheduler
  Worker -->|Pending decisions| API
  API -->|Poll progress and review| Workspace
  Worker -->|Draft diagram| PlantUML
  Worker --> Runtime[Python inference lock]
  API -->|Chat and review| Runtime
  Runtime -->|First choice| Shared[Local Ollama 11434]
  Runtime -->|Connection refused| Private[Private Ollama 11439]
  Workspace --> PlantUML[Local PlantUML renderer]
  Workspace -->|Status| Watcher[Feature watcher]
  Watcher --> Archive[Verified factory source]
```

**Fact —** New project takes text, a local file or an explicitly requested URL. The project receives a random identifier. Opening it restores its own source, approvals, history and pending work. The stage schema defines artifact types and relationships without supplying product content.

**Fact —** Guided generation splits documents into batches. Source IDs link drafts to passages. Approval unlocks the next stage. Retry comments guide revisions. After four failed attempts the engineer must intervene. Decisions authorize generation only. Contextual chat uses the current page. A standalone HTML session lacks the local services.

**Fact —** The package excludes personal project repositories, model weights and previous distributions. The current workspace does not execute arbitrary generated code. A project-specific verification contract remains to be confirmed.

## Diagram repair contract

**Fact —** The [local PlantUML skill profile](../agents/skills/plantuml-skill.md) is loaded at service startup. Ollama receives the reviewed syntax instructions with design generation only. Untrusted diagnostics and draft excerpts are data. No shell commands, remote rendering or third-party skill installation runs in the workspace.

**Fact —** The browser validates single and batched drafts with the same isolated renderer as Design. Server-reported diagram errors and local rendering failures enter a per-artifact repair loop. Each failure checkpoints the artifact ID, skill version and diagnostic. Repair feedback includes available previous source up to 2,400 characters, subject to context budget. Resuming retains the failure count. Each completed draft records its disposition. Manual skips remain available.

**Fact —** The automatic fallback applies to diagram failures only. Unavailable inference, unsafe content in a text response, stale inputs, model holds and failed persistence still stop generation. A text fallback cannot grant approval, certify a diagram or satisfy a separately mandated graphical deliverable.

## Local inference lifecycle

**Fact —** The workspace starts independently of Ollama. On each inference request, a single local worker checks the loopback service on port 11434. It verifies the requested model against the pinned local digest and rejects remote model metadata. A single matching resident Gemma can write and answer contextual questions. Explicit review still requires the separate reviewer. An incompatible active model holds inference only.

**Fact —** A reused model follows Ollama’s normal retention policy. Teamingneers preserves an adequate resident context and may request a larger context when necessary. A cold request uses immediate unload. The private service on port 11439 starts only after connection refusal. A timeout never triggers a duplicate generation. Shutdown stops only owned processes. The workspace does not change the shared Ollama service’s network settings.

**Proposal —** Keep the shared service bound to loopback for host isolation. Reopen saved work and resume at its existing gate. Startup can resume interrupted draft generation from the last verified Git checkpoint. Manual pauses, exhausted attempts and human decisions remain blocked. Refresh the workspace and open the recovering project to monitor progress or request a pause.

## Live generation

**Fact —** The strip above every project screen reports the current stage and saved draft or extraction counts. It shows repair, fallback, pause and human review states. Percentages measure completed work items within a stage, not model tokens or estimated time. The landing screen follows the recovery worker when one is active.

**Fact —** Foreground generation updates the strip when work is saved. An open project checks local revisions every four seconds. A newly available draft replaces its waiting panel without switching the selected requirement or stage. Status markers identify available drafts in the artifact panel. Latest opens the newest saved draft on request. Return to Guided generation for review. A dialog or active review form can defer incoming changes to protect unsaved input. Browser timer throttling may delay background tabs.

## kbuildbot artifact browser

**Fact —** Requirements, Design, Code, Tests and Traceability share a searchable artifact list and four-column graph. Choose an ID or search by text. Inputs and Used by navigate the saved links for the selected branch. Drafts are distinct from approved artifacts. Waiting positions carry no generated evidence. All branches shows the project matrix. Select a cell to reopen its branch. The focused graph is downloadable as Mermaid under All links in this branch.

**Fact —** The visible workspace name is kbuildbot and the local assistant is ask kbot. Existing local service identifiers, Git paths and historical replay filenames are retained to preserve continuity. The assistant still runs through local Ollama.

## Side-by-side revision review

**Fact —** Select a card or a rail entry. The four columns show available content for the same branch. Purple marks upstream inputs and green marks downstream outputs. The graph follows the recorded links in each direction. Select a diagram for the larger preview below the graph. Narrow windows scroll horizontally.

**Fact —** Edit a populated card and enter a reason. Saving pauses ordinary generation at a checkpoint. The local assistant proposes changes against the original branch and your edit. The review includes consistency checks for other descendants of potentially changed parents. Inspect each original and proposed value, check their combined consistency and record a decision. Held suggestions can be edited manually or left unchanged. After four attempts the engineer must intervene. Changing the initiating edit restarts the review.

**Fact —** Apply reviewed revisions updates Git history and the affected parent links. A pending stage stays pending. Complete its ordinary review or resume a paused batch from Guided generation. Test edits are specifications and do not establish execution or release evidence. Re-run applicable checks before sign-off. Manual C++ revisions require the updated local service and Clang. Discard changes leaves approved artifacts intact.

## Agent Control Center

**Fact —** Open Agent Control Center from Workspace or the project navigation. Select a project to see the current stage, checkpoint count, current worker, attempts and eligible controls. Start opens source review for a new project. Start, Resume and Retry operate on the next eligible stage. Pause takes effect after the current draft or extraction chunk. An individual request runs to completion. The review gate handles human decisions and four-attempt holds.

**Fact —** The local monitor checks for requests every three seconds while open. It reports loaded model size, context and token counts when Ollama supplies them. Loaded size is distinct from total system memory use. The seven displayed roles include local Clang validation. The runtime accepts one inference at a time. The Git observer indicator only checks its local lock. The monitor cannot start publication.

**Fact —** The newest 50 assistant operations across local projects stay in memory until the workspace service restarts. Held requests carry no raw exception or prompt. Project activity and decisions are separate from this session history and follow the saved project. A completed model request still needs artifact checks and human approval.

## Python execution

**Fact —** After a service update reload the project page before issuing commands. Select **Agent Control Center** to follow Python work. Closing the page leaves accepted work running. Pausing finishes the current unit. Resuming continues at the first unfinished unit. A project at a review gate requires a human decision. If another tab advanced the revision, reopen the project before acting.

**Fact —** Existing single-item and compact register checkpoints retain their Git format. The server checks the expected revision and loads the project itself. Generation and recovery can create drafts only. Human approval, rejection and application of reviewed changes are separate commands. Diagram rendering uses the local PlantUML UI engine. The AI runner and approval logic are Python.
