# Web application decomposition

**Fact —** The web profile starts with the existing approved stakeholder register in local Git. It checks the project name, approval event and register on each run. Its review history is separate from the browser’s legacy one-row-per-source pipeline. An earlier system approval cannot authorize new web drafts. No browser session, upload, Git commit or remote is required.

**Fact —** The command below reads the approved Uber source and processes batches of ten using the pinned local Gemma writer on loopback. Run it from the project root. A changed approval, profile or pin selects a different revision. Completed batches are reused. The command stops at the first outstanding review and prints the directory.

```sh
python3 -I -B tools/web_decompose.py Uber check
```

**Fact —** Each revision under `.tn-git/web/Uber/` contains a source snapshot, raw local proposals and a draft for each generated layer. The generated HTML is an offline review copy. Select an ID to see linked artifacts. The trace JSON contains upstream and downstream indexes, planned checks and review flags. A check is a proposal, never test evidence. Raw model responses can contain errors, omissions or duplicated intent. Compare the actual source before deciding.

**Proposal —** Review SYS.2.html. Edit the draft SYS.2.json when necessary, preserving IDs and source links. Run check again after editing. Verify roles, data privacy, authorization, pricing, failure states, accessibility, numerical constraints and coverage against the source. Do not add unsupported targets. Flag checks are heuristic and do not replace engineering judgment.

**Fact —** The review command requires an interactive terminal, a named reviewer, rationale and explicit confirmation. Closing it without confirmation leaves the draft pending. The next command can only advance through valid decisions. Run review separately for each layer. These local records are bound to content by digest and provide no independent identity verification.

```sh
python3 -I -B tools/web_decompose.py Uber review
python3 -I -B tools/web_decompose.py Uber next
```

**Fact —** The supported order is stakeholder requirements, system requirements, web architecture, software requirements, component architecture and unit design. Architecture requires request, response, interface, authorization and failure behavior. Unit handoff requires a component, unit, algorithm, error behavior and test skeleton. No automotive classifications are assigned. No deployment, release or production code generation is authorized.

**Fact —** The browser workspace offers a web SYS.2 review link for a matching local candidate. It validates the current stakeholder approval and rebuilds the trace graph on read. The revised families filter shows previous text and proposed corrections when a local revision history is present. Review requires a name, rationale and explicit confirmation. The resulting decision binds to this graph only. It leaves the original register and architecture unchanged. A separate next command is still required.

**Fact —** For grouped SYS.3 proposals, place SYS.3.plan.json in the local revision folder before running next. Its basis is the digest of the SYS.2 decision. Each entry in groups has a component, responsibility and parent_ids from the approved system register. Optional style compact selects concise responses. All system IDs must be allocated. Cached proposals are keyed by the review, prompt and instruction. Keep earlier failed attempt files. The fourth unsuccessful attempt requires engineer review.

**Fact —** The SYS.3 browser link appears on the approved SYS.2 review page once the architecture exists. The review shows component contracts, planned integration checks and upstream IDs. Optional views reference local PlantUML and SVG pairs by digest. The server verifies their bytes when displaying the candidate and recording the decision. The approval binds to the reviewed architecture and the exact prior decision. Approval never generates software requirements. Local review and model data remain outside the replay package.
