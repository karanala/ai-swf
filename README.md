# kbuildbot · AI software factory

**Fact —** [Agent directory](agents/README.md) lists the local workers, their source files, skills and launch commands.

**Fact —** The [macOS login service](docs/11-feature-workflow.md#workspace-at-login) can resume interrupted AI drafting without an open browser tab. Human approvals stay manual.

**Fact —** The workspace starts with your projects. No predefined product, behavior, test outcome or release decision is supplied.

**Proposal —** Open [Start.command](prototype/Start.command) on the configured Mac, then open [the local workspace](http://127.0.0.1:19552/). Choose **New project**, enter an item definition or stakeholder requirement and review its source. Use local text or files for disconnected work.

**Fact —** Guided generation uses local Ollama. Review each proposed level, inspect links and supply a decision. Requirements, Design, Code and Tests show the selected project. Git stores saved project revisions locally. Execution and release require a separately configured project harness and evidence. No signing is enabled.

**Fact —** [Runtime](docs/09-project-workflow.md) · [Architecture](docs/02-architecture.md) · [Backlog](docs/07-backlog.md) · [Plan](docs/08-plan.md) · [Verification](docs/10-cloud-replay.md)
