# Engineering workspace

**Fact —** Workspace lists saved projects and the latest verified factory package. New project accepts a name, source type and content. Nothing is created until the engineer submits valid input.

**Fact —** Guided generation shows editable source before approval, draft review, feedback, revision links and the next human gate. Requirements, Design, Code and Tests are separate inspection screens. Design renders local PlantUML. Traceability shows dependencies. Decisions shows recorded rationales and exports. Ask Ollama uses current page context.

**Proposal —** Verify the source before starting extraction. Review each draft against linked inputs. Treat generated tests as specifications until the project supplies independent execution evidence.

## Optional architecture diagrams

**Fact —** In Guided generation, **Skip diagram · Draft text** asks local Ollama for a text design from the same approved inputs. For documents, **Use text for the rest of this stage** keeps completed branches and changes only remaining drafts. Pause to switch back to diagrams. After four failed attempts, acknowledge the hold before continuing. All designs still require human review.

**Fact —** On Design, **Skip preview** hides rendering for the current project session. **Show diagram** restores the preview. Neither action changes an artifact or counts as approval. A skipped graphic supplies no graphical evidence.

## Automatic repair

**Fact —** Guided generation checks each new architecture, interface and detailed design diagram with the local renderer before presenting it. After the initial attempt, Ollama gets up to four repairs for that requirement. A successfully rendered draft still needs review for meaning, completeness and readability.

**Fact —** If all five diagrams fail, the same approved sources feed a text design request. The stage shows a fallback count and expandable diagnostics. The next requirement starts with a fresh diagram budget. Completed branches and their links stay intact. Approval applies to the complete stage, including text designs. A human can reject the set.

**Proposal —** For a previously paused project, reopen Guided generation and choose **Resume stage**. Acknowledge any existing four-attempt hold first. Only new generation attempts run the updated checks. Review prior approved designs separately.
