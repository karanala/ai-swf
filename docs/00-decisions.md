# Teamingneers · Phase 0 decision record

**Fact — Implementation update.** The [replay boundary and open decisions](10-cloud-replay.md) record the later request for repeatability. Cloud execution remains deferred.

**Fact —** The owner selected a local AI software factory with no built-in item. Licensed standards availability remains to be confirmed.

**Fact — Sources.** The project brief, the Phase 0 recommendations and the owner's approval in this conversation are the sources for the decisions below. The labels on the tables apply to every row.

## Fact — Approved pilot decisions

| Decision | Scope |
|---|---|
| Q1–4 · Product | Teamingneers. Each project begins with engineer-supplied intent. The engineering profile supports C and PlantUML drafts. Execution requires a project-specific harness. |
| Q5–6 · Process | Automotive SPICE 4.0 as the primary reference. Target capability level 3 with PA 1.1, 2.1, 2.2, 3.1 and 3.2. Exclude levels 4 and 5. Candidate scope SYS.1–5, SWE.1–6, SUP.1, SUP.8–10 and MAN.3, pending source verification. |
| Q5 · Domain references | Assess applicability of ISO 26262:2018, ISO/SAE 21434:2021, AUTOSAR Classic and MISRA C. No safety classification assumed. |
| Q7 · Quality | Use the project targets below. Define functional and timing criteria separately for the item. |
| Q8 · Independence | One engineer with a documented pilot exception, a different reviewer model and prompt, deterministic checks, recorded rationale and a visible independence gap. No independent self-approval. |
| Q9 · Disciplines | Requirements, system architecture, software architecture, implementation, verification and validation, quality assurance, configuration management and release management. Include safety and cybersecurity when applicable. |
| Q10–11 · Workspace | Local web app plus VS Code extension. New private GitHub repository planned for branches, pull requests and release tags. Local execution, task tracking, evidence and approvals. Git is authoritative for text artifacts. |
| Q12–13 · Work | Local inbox and notifications for one engineer. Future routing by role, competence, ownership, independence, workload and escalation authority. Agents may draft, test and correct in isolation. Escalate on the fourth failure of the same problem. |
| Q14 · Machine | M5 Pro MacBook, 24 GiB unified memory. Local Ollama, one large model at a time. No cloud inference, hybrid fallback or external telemetry. Approved, pinned model downloads and public documentation research for design. Pilot agents offline by default. |
| Q15 · Direction | Commercial product direction. One pilot pack and one user view. Defer additional packs, cloud deployment and multi-user implementation. |

## Fact — Approved project targets

| Target | Measures, assessed separately |
|---|---|
| 100% | Baselined requirements linked to verification, requirements traced to design, mandatory tests passing, statement coverage, branch coverage, mandatory evidence completeness, repeatability of defined deterministic scenarios |
| 0 | Mandatory orphan artifacts, unresolved suspect links, compiler warnings, unresolved critical static analysis findings, open release-blocking defects, missing required human approvals |

**Fact — Standards access is to be confirmed.** These decisions record project intentions. No standards clause, mapping, capability rating or compliance assessment is asserted.

**Proposal — Change control.** Keep this approved record intact. Record later changes with the affected decision, reason, owner and approval. See the [Phase 1 open questions](01-vision-and-v-cycle.md#open-questions).
