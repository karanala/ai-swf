# Approved artifact agent

**Fact —** This optional macOS user job is separate from factory synchronization. It observes one explicitly selected project's journal-confirmed Git head every 30 seconds. It checks the manifest and selects numbered Markdown, PlantUML and C files from approved requirements, design, code and test stages. Drafts, source imports, metadata, review comments, credentials detected by pattern, local history and the factory itself are excluded. Approved text may quote its source. Automated credential checks cannot guarantee confidentiality.

**Fact —** Publish mode targets https://github.com/karanala/AI-ADAS.git. Its public branch is named `teamingneers/PROJECT_UUID`. Only `artifacts/PROJECT_UUID/` is managed. The first snapshot builds on main. Unrelated files remain. The agent never pushes to main, forces a push, merges or signs off. Revisions between scans are coalesced. Removed approvals disappear from the latest snapshot but remain in Git history. A changed branch with conflicting content requires inspection. After four consecutive failures the worker stops until manually restarted. Local job settings and status stay in `.tn-git/outbound/`.

**Proposal —** Run the following from the trusted workspace after installing the Mac login helper. Replace PROJECT_UUID with the intended local project ID. Observe mode stays local. Use publish mode only for text cleared for public disclosure.

```sh
python3 -I -B tools/artifact_agent.py observe PROJECT_UUID
python3 -I -B tools/artifact_agent.py status
python3 -I -B tools/artifact_agent.py sign-in
python3 -I -B tools/artifact_agent.py publish PROJECT_UUID
python3 -I -B tools/artifact_agent.py stop
```

**Fact —** With a project configured, opening tools/Connect-ADAS.command performs sign-in and starts publishing that project. Git uses the macOS Keychain helper with a repository-specific path. Use a fine-grained GitHub token restricted to AI-ADAS with Contents read and write at the hidden Git password prompt. Never put it in chat, a URL or the source files. The sign-in check is a dry run. Stopping unregisters the job and preserves history. Revoke the token separately to remove access. A fresh replay has no active configuration.

**Fact —** Sign-in checks the project review branch twice using Git dry runs. The second check disables terminal prompts. A successful check verifies credential reuse at that moment. It does not prove a new commit passed branch rules. Rejection, permission denial and unavailable Keychain credentials receive separate messages when Git supplies the distinction. Raw server errors are withheld.
