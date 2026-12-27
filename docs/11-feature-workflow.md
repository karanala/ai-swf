# Local feature automation

## Workspace at login

**Fact —** The per-user LaunchAgent starts after macOS sign-in, including after reboot. It keeps the loopback service running. The separate feature watcher handles product changes. Python recovers jobs from local Git and calls local Ollama without an open workspace. Only PlantUML rendering uses a temporary headless Chrome profile. Leave the workspace in place and retain Documents access for Teamingneers Sync. No project data travels in the replay archive.

**Proposal —** For a fresh trusted Mac with the local prerequisites installed, register the helper first and allow local folder access. Stop any manually started server before installing the workspace job. Run these commands from the project root.

```sh
python3 -I -B replay/sync_runtime.py --install
python3 -I -B tools/workspace_login.py install
launchctl print gui/$(id -u)/local.teamingneers.workspace
```

**Fact —** Open http://127.0.0.1:19552/ to inspect recovery. Errors go to ~/Library/Logs/Teamingneers-workspace.log. An unsaved chunk may run again. A damaged snapshot or interrupted Git transaction requires investigation. To disable the workspace job without deleting projects or disabling the separate watcher, run `python3 -I -B tools/workspace_login.py remove`.


**Fact — Scope.** The publisher tracks Teamingneers product source changes. Entering a requirement inside a browser project does not rebuild the platform or put project data in the ZIP. This workspace uses a local watcher and [agent instructions](../AGENTS.md). No Git hook, hosted CI, cloud call, credential or automatic release is involved.

**Proposal — Development.** Work in a trusted checkout with Python, Node and Git available. The local app launcher starts the watcher automatically. For a manual foreground run use the command below. Stop a foreground run with Ctrl+C. It checks for changes every few seconds and checks pending work on startup. It executes project tests, so keep untrusted files outside the checkout.

```sh
python3 -I -B replay/features.py --watch
```

**Proposal — One record per feature.** Add or update a meaningful offline regression in tests/ as a Python unittest script or a Node .cjs script. Include both success and failure paths. Write the next sequential file, starting with F-0002 after [F-0001](../features/F-0001.json), when the feature is ready. Saving the complete record triggers the build. The implementing engineer or agent supplies the design and test intent. The publisher checks completeness and runs the tests. Semantic adequacy remains a review decision.

| Proposal — Record field | Content |
|---|---|
| id, title | Match the filename without .json and supply a concise title. |
| architecture | Describe the changed components, data flow, decisions and trust boundaries. |
| story, acceptance | Identify the user outcome and observable conditions for acceptance. |
| steps | Ordered, nonempty list of build and verification actions. |
| cloud | Describe adaptation, data handling, parity and rollback implications. Explain a neutral impact explicitly. |
| files | Exact root-relative changed, added and removed source paths. Include manual edits outside generated sections. Exclude the new record, listed tests and generated outputs. |
| tests | New or updated executable paths directly under tests/. Regressions for active records remain mandatory. Python scripts run in isolated mode. |

**Fact — Outputs.** Generated sections in [architecture](02-architecture.md), [backlog](07-backlog.md), [plan](08-plan.md), [evaluation](06-evaluation.md) and [cloud replay](10-cloud-replay.md) come from the same records. [Supplemental CSV](../backlog/features.csv) keeps additions separate from the approved 49 stories. The verifier discovers and runs every active registered test, checks the original offline suite, verifies the file inventory and rejects stale generated sections. Every successful change creates a numbered ZIP and SHA-256 file in dist/ with an updated replay manifest. The snapshot number is one plus the feature count. V1 predates the publisher.

**Fact — Safeguards.** The workflow checks file membership, common credential patterns, tests and archive contents. It excludes hidden files, caches, node_modules, the manifest itself from its own hash list, and root dist/. Other unsupported file types and linked source paths block publication. Keep private files, real inputs, secrets, installed models and scratch outputs outside the project. Detection is incomplete. Only publish reviewed code. Anyone able to edit local files can change the checks.

**Proposal — One-shot or recovery.** If the watcher is stopped, the same transaction runs on demand. Resolve any reported holds with a corrected file or record. Avoid parallel writers. Use the version from replay/manifest.json and compare the checksum before moving a copy. A failure before publication leaves the last package available. A crash during multi-file replacement may require restoring generated sections and the previous manifest from the prior ZIP in a separate folder. Preserve all manual edits. Never replace an existing version with different bytes.

```sh
python3 -I -B replay/features.py
python3 -I -B replay/verify.py
```

**Proposal — Cloud handoff.** Run the same verifier from a clean extraction under a trusted, isolated build identity. Preserve the archive digest independently. Review each cloud section before enabling infrastructure or transferring data. The [transition plan](10-cloud-replay.md) retains the human migration gate.

## macOS startup and status

**Fact —** Starting prototype/local.py directly or through Start.command checks for an existing watcher. A per-checkout file lock prevents duplicates. Closing the browser does not stop the detached watcher. The separate per-user LaunchAgent starts only the watcher at login after a restart. It never starts a model or web server. The user must allow Documents access for Teamingneers Sync if macOS requests it. Until access is granted, use the trusted launcher. No service runs before sign-in.

**Proposal —** On a new Mac, use a trusted checkout with Python, Swift command line tools, Git and Node. Install the helper once from the root. The installer builds a local ad-hoc signed app in the user's Library/Application Support/Teamingneers folder and registers local.teamingneers.feature-sync in Library/LaunchAgents. Review and reinstall if the checkout moves or the helper changes.

```sh
/usr/bin/python3 -I -B replay/sync_runtime.py --install
/usr/bin/python3 -I -B replay/sync_runtime.py
```

**Fact —** Overview and named project Guided generation show a shared checkout status refreshed every five seconds. A missing lock means stopped. A heartbeat older than 30 seconds means stale. Held identifies a blocked publication. The newest numbered ZIP matching its adjacent SHA-256 and internal file manifest is shown independently. Retain a trusted checksum separately. No package contains the hidden lock or heartbeat files. These are local integrity checks with no release authority.

**Proposal —** To stop automatic login startup, unload the service with the command below and move its plist out of ~/Library/LaunchAgents. This leaves the application-start fallback available.

```sh
launchctl bootout "gui/$(id -u)/local.teamingneers.feature-sync"
```

**Fact —** Version 12 retires superseded components. The original records and approved backlog remain unchanged in private v11 history under ~/Library/Application Support/Teamingneers/History-v11. The sealed ledger preserves feature IDs and original SHA-256 hashes. The migration validates removed paths by SHA-256 of each exact UTF-8 path. Retired records are excluded from generated views and runnable checks.
