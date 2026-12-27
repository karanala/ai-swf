# kbuildbot Python agents

**Fact —** The Python worker runs independently of the user interface. Closing the page leaves an accepted job running. One local model request can execute at a time. A job ends at a human gate, pause, hold or completion of its assigned work.

## Python worker directory

**Fact —** Each row has a Python module, a versioned skill, an input and output contract, local configuration and an independent synthetic test. The modules run in the same Python process. Callback checks constrain normal dispatch and provide no operating system isolation.

| Responsibility | Python | Skill | Contract | Configuration | Regression |
|---|---|---|---|---|---|
| Stakeholder extraction and drafting | [requirements](workers/requirements_agent.py) | [skill](skills/requirements.json) | [contract](contracts/requirements.json) | [config](config/requirements.json) | [test](../tests/agent_requirements.py) |
| System and software requirements and source summaries | [decomposition](workers/decomposition_agent.py) | [skill](skills/decomposition.json) | [contract](contracts/decomposition.json) | [config](config/decomposition.json) | [test](../tests/agent_decomposition.py) |
| System and software architecture | [architecture](workers/architecture_agent.py) | [skill](skills/architecture.json) | [contract](contracts/architecture.json) | [config](config/architecture.json) | [test](../tests/agent_architecture.py) |
| Interfaces and detailed design | [design](workers/design_agent.py) | [skill](skills/design.json) | [contract](contracts/design.json) | [config](config/design.json) | [test](../tests/agent_design.py) |
| Requirement binding and C++ patch checks | [coding](workers/coding_agent.py) | [skill](skills/coding.json) | [contract](contracts/coding.json) | [config](config/coding.json) | [test](../tests/agent_coding.py) |
| Verification specifications | [test](workers/test_agent.py) | [skill](skills/test.json) | [contract](contracts/test.json) | [config](config/test.json) | [test](../tests/agent_test.py) |
| Review instructions | [review](workers/review_agent.py) | [skill](skills/review.json) | [contract](contracts/review.json) | [config](config/review.json) | [test](../tests/agent_review.py) |
| Page assistant instructions | [chat](workers/chat_agent.py) | [skill](skills/chat.json) | [contract](contracts/chat.json) | [config](config/chat.json) | [test](../tests/agent_chat.py) |
| Parent links | [traceability](workers/traceability_agent.py) | [skill](skills/traceability.json) | [contract](contracts/traceability.json) | [config](config/traceability.json) | [test](../tests/agent_traceability.py) |
| Bidirectional impact analysis | [impact](workers/impact_agent.py) | [skill](skills/impact.json) | [contract](contracts/impact.json) | [config](config/impact.json) | [test](../tests/agent_impact.py) |
| Approved file selection and credential checks | [git](workers/git_agent.py) | [skill](skills/git.json) | [contract](contracts/git.json) | [config](config/git.json) | [test](../tests/agent_git.py) |
| Inventory changes including removals | [feature_sync](workers/feature_sync_agent.py) | [skill](skills/feature_sync.json) | [contract](contracts/feature_sync.json) | [config](config/feature_sync.json) | [test](../tests/agent_feature_sync.py) |

**Fact —** The [registry](core/registry.py) assigns each [stage](stages.json) to one worker. The [base classes](core/base_agent.py) validate profiles and draft calls. [Record helpers](core/records.py) preserve saved formats. [Diagram repair](core/diagram.py) shares the [renderer](render.py) and [PlantUML skill](skills/plantuml-skill.md). [Configurable C++ validation](cpp17.py) retains its [patch contract](skills/cpp17.json).

**Fact —** The [scheduler](core/scheduler.py) manages recovery. The [supervisor](core/supervisor.py) owns decisions and checkpoint writes. The [runtime](runtime.py) calls local Ollama for generation, review and chat. [Git transport](artifact_agent.py) stays separately opt-in. [Local packaging](features.py) uses the inventory worker without contacting GitHub.

**Proposal —** To add a role, create the five matching files, register the class explicitly, extend preflight and exercise both rejection and success. Follow the feature workflow before restarting an idle service.

**Fact —** The local service uses the existing loopback HTTP and polling interface. Project commands carry the expected Git head. Python loads that revision, validates the requested action, records explicit decisions and checkpoints progress. The Git repository remains the durable store. An interrupted draft can be recomputed. Waiting approvals and deliberate pauses are retained.

**Fact —** [Browser UI modules](../prototype/ui/) collect user input and display project data. The bundled PlantUML library needs a DOM. Python uses an isolated temporary Chrome profile for diagram rendering only. The renderer has no project session or model access. Startup recovery does not open the application in a browser.

**Fact —** The existing entry points in prototype, tools and replay remain valid. Run these checks from the project root. Rebuild the UI bundle only after changing the UI sources.

```sh
python3 -I -B agents/bundle.py
python3 -I -B agents/bundle.py --check
python3 -I -B -m unittest discover -s tests -p 'agent_*.py'
python3 -I -B tests/python_scheduler.py
node tests/stage_sets.cjs
node tests/git_workspace.cjs
```

**Fact —** The [feature workflow](../docs/11-feature-workflow.md) applies to changes. Open [the workspace launcher](../prototype/Start.command) on the configured Mac.
