# Local OEM decomposition

**Fact —** This optional Python workflow runs alongside the existing register. It leaves AAD and existing browser jobs unchanged. Its labels and checks come from the supplied project guidance. Standards clauses remain to be confirmed.

**Proposal —** Start the updated service when idle. From the project root, create a new revision directory with `mkdir -p .tn-git/oem/demo`. Store an array of engineering inputs in `.tn-git/oem/demo/SYS.1.json`. This example is synthetic.

```json
[{"level":"SYS.1","id":"V1","statement":"The monitor shall report loss within 10 ms.","asil":"QM","cal":"CAL1","parent_ids":[],"acceptance_criteria":"Loss reported within 10 ms"}]
```

**Proposal —** Inspect each draft and its source before accepting it. Supply real classifications and sourced bounds only. Keep credentials out of files. Run from the project root.

```sh
python3 -I -B tools/oem.py demo check
python3 -I -B tools/oem.py demo review
python3 -I -B tools/oem.py demo generate
```

**Fact —** Repeat check, review and generate for successive layers, ending with review of SWE.3. Generation queries local kbuildbot once per reviewed software-path parent, caching successful drafts. Edit the new layer JSON before review to resolve gaps or merge children under multiple parent IDs. For an upstream revision use a new directory and review again. Stop after four unsuccessful attempts. The CLI does not count manual retries.

**Fact —** SYS.1, SYS.2, SYS.3, SWE.1, SWE.2 and SWE.3 are local workflow labels. Hardware routing at the domain split is held outside software design. Review JSON contains links, planned tests and a digest binding the decision to the preceding chain. Trace in either direction by source or target ID. These files are local working records without Git commits, signed identities or independent review. A human must verify semantics, evidence, architecture and test adequacy. Safety reductions stay blocked. Unit header and test skeleton fields are proposals only. No code, release, existing baseline or remote repository is changed by this command.
