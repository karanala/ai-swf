# Teamingneers · Phase 3 · Local reference architecture

**Fact — Implementation update.** See the [actual local service](09-project-workflow.md) and [future migration sequence](10-cloud-replay.md). The source bundle supports offline checks only.

**Fact — Scope.** The owner approved [Phase 2](02-architecture.md) and requires a fully local pilot on the M5 Pro MacBook. Licensed standards availability is **to be confirmed**. A label governs the full paragraph, table, diagram or example that follows it. The owner approved Phase 3 and requested [Phase 4](04-engineering.md).

**Proposal — Keep the MacBook.** Run the application and Ollama natively. Alternate one model with one network-isolated Linux ARM64 build or simulation job. Keep all decisions, code, prompts, evidence and inference on this Mac. Start with Gemma 4 12B for engineering drafts and Qwen 3.5 4B for separate review, subject to evaluation. Use the [capacity plan and model evidence](03-capacity.md) for limits, cost and unresolved risks.

**Fact — Readiness.** [Local checks](03-local-observations.json) found macOS 27.2.1, Ollama 0.40.25, three local models and about 797 GiB free. The installed SQLite CLI passed a recursive traversal and full-text lookup. No Apple developer directory was active. Podman, CMake, Ninja, LLVM coverage tools and npm were absent from this shell's path. The platform, C harness and isolation controls have not been installed or tested as a system.

## Deployment on one Mac

**Proposal — Runtime boundary.** Both clients use one API and the same human gates. Blue components persist decisions. Green components take turns using the compute budget.

```mermaid
flowchart TB
  subgraph Mac["M5 Pro MacBook · offline pilot"]
    UI["Local browser and VS Code"] --> API["Loopback API · one writer"]
    API --> Git["Local Git and bare remote"]
    API --> DB["SQLite journal and projections"]
    API --> OS["Keychain and evidence files"]
    API --> Broker["Supervisor and tool broker"]
    Broker -->|Model lease| AI["Native Ollama · one model"]
    Broker -->|Execution lease| VM["Podman VM · ARM64"]
    VM --> Job["Offline C build, tests and SIL"]
  end
  classDef records fill:#dbeafe,stroke:#1d4ed8,color:#172554
  classDef compute fill:#dcfce7,stroke:#15803d,color:#14532d
  class Git,DB,OS records
  class AI,VM,Job compute
```

**Proposal — Daily operation.** A user-level macOS LaunchAgent starts one application process and a dedicated, cloud-disabled Ollama endpoint. Bind the API to 127.0.0.1 on a reserved port. Open it through an authenticated local session, check Host and Origin, reject cross-site writes, expire sessions and require fresh human confirmation for decisions. The IDE never receives signing credentials. Require human presence to sign a gate digest and verify it before writing the decision. A signature establishes the recorded signer, while the gate still checks the Phase 2 independence exception. Keep the model endpoint private to the broker as far as host controls allow. Other software under the same macOS account remains a trust risk.

**Proposal — Offline provisioning.** Prepare a hash-checked installation bundle outside the running pilot. Include installers, local Python wheels, a packaged IDE extension, static assets, the ARM64 machine and runner images, dependencies, licences, model manifests and weights. Record provenance and redistribution restrictions. Install from the bundle, disable automatic pulls, cloud features, analytics, sync, external fonts and web tools. Use a separate offline editor profile with only the reviewed Teamingneers extension and VS Code telemetry off. Prove startup, replay and recovery with external networking disconnected. No external endpoint participates in a pilot run. The design research and local model probes did not provision this bundle.

## Technology choices

**Proposal — Selection and rationale.** Alternatives are design options only. Links reference the vendor or project documentation. Pin exact compatible builds and digests after clean installation tests. No managed service is required.

| Area | Pilot selection and reason | Alternative and trade-off |
|---|---|---|
| Application | CPython 3.13 in a [virtual environment](https://docs.python.org/3/library/venv.html), [FastAPI](https://fastapi.tiangolo.com/tutorial/server-sent-events/), Pydantic and [Uvicorn](https://www.uvicorn.org/settings/). Typed commands, validation and streamed inbox updates in one process. | Go service with an embedded web UI. Smaller distribution, extra ontology integration. |
| Workspace | Bundled HTML, CSS and JavaScript, local Mermaid, TypeScript VS Code extension. Node and npm only for packaging. Share API contracts and avoid a second application server. | React and Vite for a more complex editor, with a larger build chain. |
| Git and hosting | Apple Command Line Tools Git, local bare remote and disposable worktrees. Preserve a disabled GitHub adapter for later private code review. | A local Forgejo server adds a second user interface and service. |
| Graph and analytics | SQLite adjacency tables, [recursive queries](https://www.sqlite.org/lang_with.html), indexed endpoints and relational views. Keep the journal separate from rebuildable indexes. | PostgreSQL with recursive SQL for multiple writers, at the cost of a server. |
| Vector and text search | [SQLite FTS5](https://www.sqlite.org/fts5.html) plus float32 vectors stored as blobs. NumPy computes exact similarity over the permitted rows. Combine with graph results in the application. | Qdrant if measured latency or corpus size justifies a separate service. |
| Ontology and rules | RDFLib, Turtle and [pySHACL](https://github.com/RDFLib/pySHACL) for local graph validation. Versioned JSON rules and an allowlisted Python evaluator for gates. | Apache Jena SHACL adds a JVM and another execution environment. |
| Evidence objects | Local APFS directory, temporary writes, digest checks and manifest-last publication. Straightforward replay and backup. | Local S3-compatible server such as SeaweedFS adds operational overhead. |
| Local CI | Teamingneers runner invoking fixed profiles in rootless Podman. Bind every job to a candidate and image digest. | Local Jenkins adds a controller, configuration and plugin maintenance. |
| Queue | SQLite jobs, transactional claims, expiring leases and one active compute slot. | Redis with RQ for parallel workers, with separate persistence to reconcile. |
| Event bus | Journal transaction plus outbox, sequence numbers and resumable server-sent events. Clients replay from their last receipt. | NATS JetStream when independent consumers justify a broker. |
| Requirements and changes | Git Markdown bodies, JSON metadata, typed links, review diffs and a local task inbox. One revision model for all artifacts. | A local StrictDoc adapter would introduce a second authoring model. |
| Test management | Git test specifications, [Unity](https://github.com/ThrowTheSwitch/Unity) C tests, [CTest](https://cmake.org/cmake/help/latest/manual/ctest.1.html) results and a local run index. Match planned IDs to executed cases. | Local Kiwi TCMS adds a separate test database and synchronization. |
| Product build | C17, CMake, Ninja and one matching LLVM toolchain in a pinned Debian ARM64 image. Keep host SDK changes outside the reference build. | GCC and GNU Make with a separate coverage qualification effort. |
| Static analysis | Clang warnings as errors, [clang-tidy](https://clang.llvm.org/extra/clang-tidy/) and [Clang Static Analyzer](https://clang.llvm.org/docs/ClangStaticAnalyzer.html). Version the check list and suppressions. | Cppcheck with reviewed rule selection. |
| Coverage | llvm-profdata and [llvm-cov](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html) plus a separately validated statement inventory. Preserve raw counts. | GCC and gcov with an independently checked statement mapping. |
| Simulator | Custom C SIL executable with injected clock, virtual inputs and recorded event sequence. No hardware needed for the example. | A host-driven Python simulator over a C interface introduces another execution boundary. |
| Document generation | Markdown and JSON originals, Jinja2 autoescaped offline HTML, strict local [Mermaid](https://mermaid.js.org/config/schema-docs/config-properties-securitylevel.html) and optional print PDF for a frozen review copy. | Pandoc with a pinned PDF renderer adds formatting dependencies. |
| Secrets and signing | [macOS Keychain](https://developer.apple.com/documentation/security/keychain-services) for secrets and a Keychain-backed local signing helper for human decisions. Keep raw keys outside the app, Git and jobs. | Hardware-backed signing device and PIN, with procurement and recovery overhead. |
| Model execution | Native Ollama, installed local weights and scheduled loads to use the Mac GPU without another model service. | A local llama.cpp adapter would require separate model packaging and evaluation. |

**Fact — Platform constraints.** Podman on macOS requires a Linux VM. Its [machine configuration](https://docs.podman.io/en/latest/markdown/podman-machine-init.1.html) and [container controls](https://docs.podman.io/en/latest/markdown/podman-run.1.html) are separate. VS Code's [telemetry setting](https://code.visualstudio.com/docs/configure/telemetry) does not govern every extension. Disabling telemetry alone does not demonstrate offline operation.

## From change to evidence

**Proposal — Repository policy.** The fully local pilot uses a local bare Git repository as its only active remote. No GitHub connection, push, hosted Actions, GitHub self-hosted runner, Issues or Projects. Keep the approved private GitHub integration dormant. If separately enabled later, transfer only reviewed, permitted text and code. Use pull requests for collaboration and review references. Local signed decisions remain the approval record. Verify private branch protection eligibility and actual settings before connecting, using [GitHub's branch protection documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

**Proposal — Execution.** Export tracked, approved candidate files to a clean staging area without Git metadata, credentials, hooks or arbitrary symlinks. A trusted job profile invokes an image by digest with networking disabled, no image pulls, read-only root and inputs, no devices, no capabilities, no host sockets, a non-root user and bounded temporary storage. Restrict machine shares to staging. Inspect actual mounts and limits before use. Collect only allowlisted output files with validated paths, sizes, formats and digests. If isolation or a required limit cannot be verified, hold the job. Never run generated C directly on the host as a fallback.

**Proposal — C verification.** Use a trusted CMake project, compile with strict warnings and capture each diagnostic. Run unit, interface integration and system scenarios through CTest. Compare planned and reported test IDs, fail on unexpected omissions and replay the identical input trace twice. Keep a virtual monotonic clock. Record the build digest, test versions, event order, expected and observed project outputs, exit status and logs. Timing limits remain **to be confirmed**.

**Fact — Coverage distinction.** LLVM documents line, region and branch metrics separately. A region may span several lines, and a line may contain multiple regions. The [LLVM coverage definitions](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html#interpreting-reports) do not establish a standalone statement percentage.

**Proposal — Preserve the 100% statement and branch targets.** Track branch outcomes with LLVM. For the small C item, review an explicit list of executable statements by source span. Generate a separate instrumented build with an execution counter for each supported statement using [Clang syntax-tree locations](https://clang.llvm.org/docs/IntroductionToTheClangAST.html). Test the counter mapping against known hit and miss fixtures, compare functional outputs with the unmodified build, and inspect unmapped constructs or macros. Keep statement coverage unresolved until the denominator and instrumentation pass review. Never substitute line coverage. Block G3 for missing evidence.

## Storage, recovery and migration

**Proposal — Local layout.** Keep private state outside the project working tree under the user's Teamingneers Application Support directory. Version the schema and migrations. Index only permitted sources. Never distribute licensed content by default.

| Proposal · Location | Role |
|---|---|
| `repos/<project>.git` | Local authoritative text history and protected baseline references |
| `state/journal.sqlite` | Events, jobs, leases, decisions and outbox under one serialized writer |
| `views/search.sqlite` | Disposable graph, task and analytics projections, FTS and vectors |
| `projects/<project>/runs/<run-id>/` | Staged evidence and replay inputs |
| `projects/<project>/tags/<encoded-tag>/` | Verified objects under `objects/<digest>` and manifest.json written last |
| `scratch/<job-id>/` | Bounded disposable job area. No permanent records. |

**Proposal — Recovery.** Quiesce writes at a known sequence. Capture Git refs and objects, use the [SQLite backup API](https://www.sqlite.org/backup.html) for a consistent journal snapshot and copy referenced evidence and locks to an encrypted local backup. Rebuild views after restore, verify checkpoint signatures and the manifest chain, then rerun one scenario offline. Keep key recovery separate. A second folder on the same disk cannot protect against device loss. Independent backup media and key recovery are **to be confirmed** before relying on durable sign-off.

**Proposal — Cloud migration path, design only.** Keep versioned ports and a provider profile. Changing an endpoint is sufficient only after the replacement adapter passes the same contract tests. Do not implement or enable cloud providers now.

| Port | Preserve across environments | Rework before switching |
|---|---|---|
| Repository and identity | Revision IDs, review digest and independent-approval policy | GitHub adapter, human identity federation, role separation and branch protections |
| Journal, graph and search | Event IDs, edge semantics, vector model pin and query contracts | SQLite to database service, concurrency tests, index rebuild and access isolation |
| Object and document storage | Tag paths, checksums, evidence index and manifest-last visibility | Remote conditional writes, retention, encryption and restore tests |
| Queue, events and compute | Job IDs, leases, deduplication, budgets, runner image and result schema | Distributed locks, retries, private network policy and ARM64 equivalence |
| Models and secrets | Skill contracts, redaction, evaluation fixtures and signed decisions | Provider adapter, new evaluation, key migration and explicit data-policy approval |

**Proposal — Migration sequence.** Restore an offline copy into candidate adapters, compare traces and KPI results, run a read-only comparison, cut over at a verified checkpoint and retain the original read-only until rollback has been exercised. External disclosure and key loss can be irreversible. No approval for either follows from this design.

## Readiness and open questions

**Proposal — Before first execution.** Verify offline restart, digest enforcement, expired leases, blocked outbound traffic, denied host paths, resource limits, interruption recovery and deterministic replay. Run a clean C build and coverage fixture. Restore a baseline from backup. Require recorded evidence for each check.

| Fact · Open questions | Status |
|---|---|
| OQ1 · Licensed standards, editions, clauses and classification | **To be confirmed.** No standards mapping or compliance claim. |
| OQ2 · Item behavior and final KPI details | **To be confirmed.** Probe prompts are synthetic. |
| OQ3 · Model feasibility | Local generation and licence metadata checked. Embedding installation, sustained memory and role qualification are **to be confirmed**. |
| OQ4 · GitHub owner, plan and branch settings | **To be confirmed.** Integration remains disabled. |
| OQ5 · C toolchain readiness | No active developer directory. Offline image, host tools, isolation and coverage acceptance are **to be confirmed**. |
| OQ6 · Recovery | Separate local backup destination, retention and signing-key recovery are **to be confirmed**. |
| OQ7 · Installation lock | Exact package versions, image digests, offline installer inventory and platform compatibility are **to be confirmed** during provisioning. |

**Proposal — Approval boundary.** Approve the reference design and budgets for planning. Leave installation, downloads, coding, changes to the existing Ollama configuration, repository creation and any hardware purchase outside Phase 3.
