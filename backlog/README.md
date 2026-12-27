# Teamingneers · Offline backlog and GitHub Issues handoff

**Fact — Boundary.** The [pilot](../docs/03-local-architecture.md#from-change-to-evidence) uses local Git and local tasks. This folder contains text and an offline Node.js utility. The utility reads the [Phase 7 source](../docs/07-backlog.md) and the [skill catalogue](../docs/02-agents.md). It has no network or authentication code. It cannot create, update or close a remote issue. Each label governs its complete paragraph, list or table.

| Fact · File | Contents |
|---|---|
| [queue.csv](queue.csv) | 9 epics then 49 stories, UTF-8 CSV. Filter Kind to Story and sort BuildOrder numerically. Use a separate working copy for status updates. |
| [github-issues.jsonl](github-issues.jsonl) | 58 individual create-issue JSON bodies in queue order, one per line. Stable key in the title and a hidden Markdown marker in the body. No pre-existing labels, milestones or usernames required. |
| [github-relations.csv](github-relations.csv) | 49 parent-to-child associations and 107 blocked-story-to-prerequisite associations. Epic dependencies are descriptive rollups only. |
| [prepare.cjs](prepare.cjs) | Build, validate, extract a single body or prepare unsent request records. Uses Node.js built-ins only. |

## Local review

**Proposal — Start here.** Run these from the project root. The first command verifies the local design inputs against the generated files and tests synthetic mappings. The second prints one complete issue body. The optional third command rewrites the three generated files after an approved edit to the source tables. Preserve working copies separately.

```sh
node backlog/prepare.cjs check
node backlog/prepare.cjs payload TN-001
node backlog/prepare.cjs build
```

**Proposal — Initial state.** Start with TN-001. Use the Needs column in the Markdown source for direct dependencies. A waiting story becomes eligible when all its predecessors and applicable inputs are satisfied. Keep signed engineering decisions in the local journal. Treat issue and spreadsheet states as planning information.

## Optional future import

**Fact — Format.** The [GitHub create-issue operation](https://docs.github.com/en/rest/issues/issues#create-an-issue) accepts a title and body. Each line of the JSONL file is one such request body. The [sub-issue operation](https://docs.github.com/en/rest/issues/sub-issues#add-sub-issue) uses the parent issue number in the path and the child's numeric ID in the body. The [dependency operation](https://docs.github.com/en/rest/issues/issue-dependencies#add-a-dependency-an-issue-is-blocked-by) uses the blocked issue number and the blocking issue's numeric ID. The CSV files are local planning and mapping files. This handoff targets individual REST requests.

**Proposal — Keep dormant.** OQ4, destination privacy, enabled operations, permissions, transfer scope and separate publication approval are **to be confirmed**. No external step is part of this pilot. External disclosure can be **irreversible**. Review the content before any future transfer. Keep the map private, outside the project, and never add credentials or raw execution logs.

**Proposal — Local example.** For a dry run only, save the following synthetic mapping as a local JSON file. An empty issues object represents no confirmed matches. Here EP-01 has already been reconciled, so the planner would print 57 pending creates. Numbers and IDs are deliberately different.

```json
{
  "repository": "example/offline-fixture",
  "issues": {
    "EP-01": {"number": 101, "id": 9001}
  },
  "linked": []
}
```

```sh
node backlog/prepare.cjs plan /path/to/local-map.json
```

**Proposal — Two passes for a separately authorized future adapter**

1. Reconcile the intended repository's existing open and closed issues by exact key marker. Stop on ambiguity, changed content or a different destination. Supply the confirmed issue number and numeric ID for each match. The planner trusts this mapping and cannot detect unrecorded remote state.
2. While keys are missing, the planner emits only remaining create requests in epic-first order. Each line has `key`, `method`, `path` and `body`. Only the nested body is the REST payload. Persist each confirmed response against its local key before continuing. After an interruption or uncertain result, reconcile again before retrying.
3. Once all keys are mapped, the planner emits only pending relationship requests. Compare the actual parent and blocker relationships before use. Record confirmed RelationKey values such as `child/EP-01/TN-001` or `blocked_by/TN-002/TN-001` in the linked array. On a conflicting parent, stop. Never move an existing child or remove a blocker automatically.
4. Reconcile all 58 keys and 156 relations against the destination. A complete local map produces no output. An empty plan proves only that the map is complete. If native relationships are unavailable, retain the visible keyed dependencies in each issue body and record the missing relations.

**Fact — Verification limit.** Local tests exercise order, coverage, payload consistency, ID direction, completion, partial resumption and duplicate numeric ID rejection. No live repository, GitHub permission, remote endpoint or production import was tested.
