# Phase 3 · Models, resource budget and hardware

**Fact — Scope.** The [local reference architecture](03-local-architecture.md) is for one 24 GiB M5 Pro MacBook. Each label applies to its entire paragraph, table or sequence. The [observation file](03-local-observations.json) contains local inventory and model digests. Historical task inputs and responses are excluded.

## What ran on the Mac

**Fact — Method.** On 21 December 2026, temporary loopback Ollama 0.40.25 sessions ran with cloud disabled, one loaded model and one request at a time. Each model produced two short C drafts and reviewed one faulty and one correct condition. Gemma repeated the correct case after a fresh load. The context limit was 4,096 tokens, temperature zero and thinking disabled. Inputs used 56–113 tokens. No product files were sent to the model. Each tested model unloaded after its session. No weights were downloaded.

| Fact · Measurements from the nine responses | Qwen 3.5 4B | Gemma 4 12B |
|---|---:|---:|
| Calls | 4 | 5 |
| Installed size | 3.70 GiB | 7.18 GiB |
| Largest post-request Ollama size sample | 3.94 GiB | 7.29 GiB |
| First draft including load | 2.164 s | 3.556 s |
| Second draft, already loaded | 0.643 s | 0.502 s |
| Observed generation rate | 69.5–71.5 tokens/s | 51.7–75.9 tokens/s |
| Incorrect condition flagged | Yes | Yes |
| Correct condition accepted | Yes | No, twice |

**Fact — Hardware.** The Phase 0 machine inspection reported 15 CPU cores and 16 GPU cores.

**Fact — Limitations.** The test inspected [Ollama running-model data](https://docs.ollama.com/api/ps) after each response. The size and GPU-size fields were equal. These samples do not establish peak process memory, full-context throughput, C correctness or reviewer reliability. No generated snippet was compiled. The system already had swap in use before testing.

**Fact — Why this matters.** Qwen varied its draft function's return type between calls. The prompt had left the return type unspecified. Gemma reported a failure for both the inverted condition and the corrected condition, including the fresh-session repeat. These are results for this small fixture only.

**Proposal — Engineering consequence.** Supply the approved C signature and expected behavior to the writer. Check the signature, compile and run deterministic tests. Use a different model and prompt for review. Treat disputed findings as human review items. A model verdict alone can neither authorize a release nor change an expected output.

## Model selection

**Fact — Availability and licence metadata.** Each model link identifies an Ollama listing. Each licence link identifies the publisher's model card. The three installed manifests also contain Apache 2.0 licence text. The embedding model has no installed copy here. The licence labels below describe model metadata only.

| Fact · Model | Licence | Evidence of availability |
|---|---|---|
| [gemma4:12b](https://ollama.com/library/gemma4:12b) | [Apache 2.0 · Google](https://huggingface.co/google/gemma-4-12B-it) | Installed and tested, digest prefix c7597fc90b86 |
| [qwen3.5:4b](https://ollama.com/library/qwen3.5:4b) | [Apache 2.0 · Qwen](https://huggingface.co/Qwen/Qwen3.5-4B) | Installed and tested, digest prefix 7f3251fa6878 |
| [qwen3-embedding:0.6b](https://ollama.com/library/qwen3-embedding:0.6b) | [Apache 2.0 · Qwen](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | Registry listing 639 MB, prefix ac6da0dfba84. Full local digest to be confirmed. |
| [qwen3.8:27b](https://ollama.com/library/qwen3.8:27b) | [Apache 2.0 · Qwen](https://huggingface.co/Qwen/Qwen3.8-27B) | Installed 18.11 GiB, prefix 1aa3ff0f831c. Deliberately left unloaded. |

| Proposal · Task | Candidate | Unified-memory allowance per active model |
|---|---|---:|
| C patches, test drafts, requirements, decomposition, architecture and reasoning | Gemma 4 12B with distinct skills, limited to supplied sources | 11 GiB |
| Separate review, ambiguity detection and defect triage | Qwen 3.5 4B with a review-only prompt and no edit tools | 6 GiB |
| Local document and query embedding | Qwen3 Embedding 0.6B after offline staging and evaluation | 2 GiB |
| Larger reasoning experiment | Qwen 3.8 27B, excluded from the MacBook profile | Provisionally 24 GiB for the model alone on a larger machine |
| Trace checks, static analysis, test verdicts, KPI math, authorization and scheduling | Deterministic code | No model |

**Proposal — Largest practical candidate.** Use Gemma 4 12B at 4,096 tokens as the initial ceiling. The 27B files alone exceed the 11 GiB model allowance. The numbers above are planning allowances with headroom, not measured RAM requirements. The 12B model must still pass representative workloads. If it fails, stop and ask the engineer. Never let a fallback model review its own draft.

**Proposal — Promotion gate.** Verify the full installed digest, licence files and notices, exact runner, prompt, schema, tools and regression fixtures. A new tag value or runtime version requires reevaluation. Preserve correct and defective controls as paired tests. Keep all candidates unqualified until the role-specific evaluation passes. An unavailable distinct reviewer blocks the pilot exception. Recheck distribution terms before shipping any third-party assets.

## 24 GiB operating envelope

**Proposal — Memory accounting.** CPU and GPU share a single budget. Reserve 7 GiB for macOS, editor, browser and background use, plus 2 GiB for the application, database, indexes and idle orchestration. Treat these as admission assumptions. If actual usage is higher, defer work. The following rows are mutually exclusive.

| Proposal · Active mode | Base | Extra allocation | Remaining margin |
|---|---:|---:|---:|
| Gemma authoring | 9 GiB | 11 GiB | 4 GiB |
| Qwen review | 9 GiB | 6 GiB | 9 GiB |
| Embedding batch | 9 GiB | 2 GiB | 13 GiB |
| C build, tests or SIL | 9 GiB | 5 GiB for a 4 GiB guest and VM overhead | 10 GiB |

**Proposal — CPU and GPU.** Let native Ollama use the GPU alone during inference. Give the Linux VM four CPU cores. Limit the product job to two CPUs, two parallel compilation tasks, 2 GiB job memory and 128 processes. Keep the UI, journal and lightweight impact queries responsive. Pause index rebuilds during large work. Use CPU-only deterministic SIL.

**Proposal — Disk.** Set a 120 GiB planning envelope including existing models. Allocate 40 GiB to weights, 25 GiB to the VM and images, 10 GiB to source and indexes, 35 GiB to evidence and 10 GiB to scratch. Reserve at least 100 GiB free on the host. Before each run check both quotas and actual space. Cap job scratch at 2 GiB and exported results at 256 MiB. An overflow invalidates that run. Never silently truncate required evidence or purge frozen records. Backups have a separate capacity requirement.

**Proposal — Search scale.** At an illustrative 10,000 chunks and 1,024 float32 values per chunk the raw vectors occupy 39.1 MiB. Confirm actual dimensions on first embedding, record the model digest and reject mixed dimensions. Rebuild vectors when the model changes. Benchmark the two-second impact target separately from semantic retrieval. When embeddings are unavailable, label lexical and graph results as partial and hold any job requiring full hybrid retrieval.

## Scheduler and admission

**Fact — Runtime controls.** Ollama documents [local-only mode, context, concurrency and unloading](https://docs.ollama.com/faq), [generation](https://docs.ollama.com/api/generate), [embedding](https://docs.ollama.com/api/embed) and [loaded model inspection](https://docs.ollama.com/api/ps). The probe exercised generation and unloading. Embedding and full network isolation remain untested.

**Proposal — One durable queue, one exclusive compute lease**

1. **Proposal — Admit.** Reconcile unfinished jobs. Prioritize authorized gate checks, regression, user requests and then indexing. Age waiting tasks to avoid starvation. Check candidate freshness, installed digests, remaining time, disk, memory pressure and other loaded models. Defer if another Ollama instance holds a model. Never evict the user's unrelated work.
2. **Proposal — Isolate.** Run a dedicated loopback endpoint with OLLAMA_NO_CLOUD=1, OLLAMA_NUM_PARALLEL=1, OLLAMA_MAX_LOADED_MODELS=1 and OLLAMA_CONTEXT_LENGTH=4096. Verify effective local-only status. Deny remote tags, automatic downloads and external tools. Use only pinned installed local weights.
3. **Proposal — Bound.** Require the VM stopped before inference. Start with at most 3,072 input tokens including instructions and history and reserve 1,024 for output. Split oversized work by artifact with citations. Hold if splitting loses essential context. Never silently truncate. Cap each model call at five minutes, each CI or SIL job at ten minutes and each incident at 30 active minutes.
4. **Proposal — Switch.** Reuse the loaded model for queued eligible work for at most 30 seconds of idle time. Release with keep_alive set to zero and verify no model remains before changing models or starting the VM. Stop the VM after evidence collection. Confirm memory has recovered before granting a new lease.
5. **Proposal — Hold.** Stop new work on memory pressure warnings, sustained swap growth above 512 MiB from the job baseline, an exceeded budget or an unverifiable unload. Cancel safely and preserve diagnostics. Persist attempts across worker restarts. The fourth failed repair of the same incident triggers a human hold. No fifth automatic attempt or cloud fallback.

**Proposal — Qualification before relying on the budget.** Run mixed near-limit tasks with the editor open, including ten author–review–build cycles, an embedding batch and a cold reboot. Sample process footprints, system pressure, swap changes, queue wait, token rates, unload time and p95 impact latency. Require no concurrent model and guest, no failed unload, no pressure hold, complete evidence and stable replay. If a limit fails, reduce the workload and requalify or stop for a human decision.

## Hardware decision

**Fact — Price basis.** Apple lists [M5 Max configurations up to 128 GB and an M5 Ultra with 96 GB](https://www.apple.com/mac-studio/specs/). Apple's [US launch announcement](https://www.apple.com/newsroom/2026/08/apple-introduces-new-mac-studio-with-m5-max-and-m5-ultra/) gives starting prices of $2,499 and $5,499 respectively. These are launch reference prices, not live quotes for an upgraded configuration.

| Proposal · Option | Capability | Cost basis | Reversibility |
|---|---|---|---|
| Current M5 Pro, 24 GiB | One 12B author or 4B reviewer, or one isolated build. Prove the workflow first. | $0 incremental hardware. Local storage, power and time remain. | Highest. No purchase or migration. |
| Mac Studio M5 Max, 64 GB | Space to evaluate the installed 27B model, larger contexts and heavier runners. Retain the single-model rule. | Above the M5 Max starting-price reference. Exact [64 GB configuration](https://www.apple.com/shop/buy-mac/mac-studio/m5-max-chip-18-core-cpu-40-core-gpu-64gb-memory-1tb-storage) price **to be confirmed**. | Software can move back. Purchase and migration time are only partly recoverable. |
| Current Mac plus optional hosted model | Possible additional model choices for difficult work. No hosted model was evaluated. | Variable metered input, output, retention and integration costs. Provider and volume **to be confirmed** only if authorized. | Adapter can be disabled. External data disclosure may be irreversible. Excluded from pilot. |

**Proposal — Purchase trigger.** Keep the current Mac until the local qualification run establishes a repeatable bottleneck. Consider a 64 GB Studio only if memory or queue delay blocks required work and a trial on that hardware passes the same workload. If the bottleneck is a wrong answer, first test the candidate model on the same fixtures. More memory alone cannot establish correctness. Any hybrid approach requires separate, explicit approval.
