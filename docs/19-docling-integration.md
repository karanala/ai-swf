# F-0045 — Structured document intake

## Use

1. In the local workspace, create a **new project**. Choose the Standard V-cycle for an AUTOSAR specification.
2. Choose a DoclingDocument JSON file (up to 32 MiB). It is automatically recognized from its schema. Review the projected text, counts and warnings. Do not paste the JSON as plain text.
3. Create project, review the read-only projection, enter a rationale and approve the source. The existing requirements agent runs bounded, resumable batches with local Ollama. Approve SYS.1 only after all chunks and source coverage have been reviewed.
4. In the SYS.1 register, click a source segment to inspect its Docling element references, labels, parent, provenance, definition candidate and offsets. Export source links for analysis. The register shows the original identifier beside the source link when a delimited definition candidate closes.

To produce Docling JSON from a native supported local document (PDF, DOCX, etc.) with Docling already installed:

```sh
python -m agents.core.docling_adapter ~/Downloads/spec.pdf ~/Downloads/spec.docling.json --docling-json
```

The conversion is an explicit CLI operation; Docling may need its own local model assets. The workspace JSON import does not install packages, initialize Docling models, fetch a path or contact an external service. The old preview CLI without the flag remains available.

## Data and safety

- The server walks the Docling body and furniture in tree order, follows known element references, preserves group hierarchy, and includes orphan text in recorded fallback order. Tables contribute cell text plus coordinates when available. Non-text payloads (images and unsupported structures) are flagged for separate review.
- The source is a read-only projection of Docling element text with added newline separators. UTF-16 ranges are exact for this projection, not necessarily the original native document. The input JSON text SHA-256 and projection SHA-256 are retained. Preserve the original PDF/DOCX and Docling JSON outside the checkout. The replay ZIP is code only.
- AUTOSAR SWS identifiers are recognized using the default identifier pattern. Definitions are conservative candidates starting with an anchored bracketed ID and opening delimiter; closing delimiters mark complete candidates, not verified requirements. Reference occurrences are recorded separately (their offsets are Unicode codepoints within the element). Duplicate IDs and unclosed candidates produce warnings; only closed candidates receive original IDs in draft rows. Existing STK identifiers remain generated register identifiers. Identical draft wording under different original IDs remains separately traceable.
- Segments are bounded to 600 UTF-8 bytes; nearby pieces of the same definition are merged if they fit. Each batch uses at most eight segments and a 2,400-byte JSON text budget. Standalone recognized headings and pure identifier references are recorded with empty draft rows without inference; all other source segments are submitted to the same guarded requirements agent. This is intentionally conservative, not an exact semantic classifier. Long definitions can cross segment boundaries and need reconciliation.
- Git workspace snapshots retain the projection in source/item.txt, structured links in source/docling-evidence.json, and extraction state in source/extraction.json. The approved source decision binds the evidence digest; source and evidence changes are blocked. Existing trace links remain, with definition-candidate links added for structured SYS.1 rows.
- A rejected SYS.1 set resets extraction using the same structured boundaries. Pause/resume uses existing checkpoints. Old plain-text projects are not migrated. Explicit source revision invalidates approvals and detaches the old structured evidence from the new plain-text revision; the previous Git revision retains it. To replace structured input, create a new structured project.
- No claim of exact semantic extraction, full AUTOSAR compliance, guaranteed obligation coverage, unlimited physical context, or validated native PDF geometry. In particular, a Docling export made from flattened Markdown cannot restore original tables or page coordinates. Manual approval and later verification remain required. No LangExtract or docling-agent dependency is needed for F-0045.

## Checks

Synthetic tests exercise definition/reference separation, incomplete candidates, separate IDs for identical wording, Unicode coverage, table-cell evidence, invalid references, checkpoint pause/reload/reject/resume, the evidence digest gate, and the actual local UI-to-Git intake/approval path. No live model or real product approval is performed by offline replay.
