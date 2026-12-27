# Teamingneers change workflow

For every future feature change in this workspace, follow [the feature workflow](docs/11-feature-workflow.md) in the same task. Keep the pilot local. Do not upload, commit, push or authorize a release as part of synchronization.

1. Inspect the current manifest and any pending changes. Preserve unrelated edits and earlier records. Add or strengthen a behavioral regression in tests/ for the new feature. Use synthetic data.
2. Author the next numbered features/F-NNNN.json last. Include actual architecture changes, user story, acceptance criteria, implementation steps, cloud impact, exact changed source paths and changed tests. Keep the approved pilot backlog separate. Never invent evidence, silently regenerate expected results or change earlier records.
3. Run python3 -I -B replay/features.py from the root unless the watcher has already published this change. Run python3 -I -B replay/verify.py and check the latest ZIP and checksum. Fix failures before reporting completion. Report any hold honestly. Stop for the engineer after four failed attempts on the same problem.
4. Include the package version and verification outcome in the handoff. Only claim coverage that was exercised. A draft story, passing check or local archive grants no approval.
