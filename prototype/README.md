# Local workspace

**Proposal —** Start with [the architecture and setup guide](../README.md#local-setup). See the [repository file map](../README.md#repository-structure), [worked example](../README.md#worked-example-storage-bin-indicator) and [feature guide](../README.md#feature-guide) for the browser and Python responsibilities. Run Start.command from this directory for Git persistence, assistant and synchronization status. A standalone HTML file uses browser storage without model access.

**Fact —** Project input and human decisions are isolated by project ID. Local diagram rendering uses the bundled PlantUML engine. Only an explicit URL import requests a remote source. Use files or paste text to stay offline.

## Project navigation and changes

Use the project dropdown in the header to switch projects and **Manage projects** to find maintenance actions. **Input specification** opens a resizable editor. Saving during generation requests a pause at the current draft checkpoint. For an intermediate artifact, apply the reviewed impact set to continue the next eligible milestone. The [worked example](../README.md#worked-example-storage-bin-indicator) shows both paths.

## Offline diagram engine

**Fact —** The bundled browser renderer comes from [PlantUML 1.2026.10](https://github.com/plantuml/plantuml/releases/tag/v1.2026.10). The upstream js-plantuml-1.2026.10.zip SHA-256 is 7514c96b39e15f8e18f0f9597a01aa0ca3ecf385aee274cd5d2b45988c2c134f. The inline engine combines vendor/fflate-0.8.2.min.js for decompression, viz-global.js for Graphviz layout and plantuml.js for parsing and SVG generation. The module export is adapted to the isolated frame callback. The frame denies connections and on-demand library downloads. Graphviz WebAssembly is embedded for local layout. License notices remain inline and in [fflate-LICENSE.txt](fflate-LICENSE.txt).

**Proposal —** For upgrades, verify the upstream checksum, review library notices and the renderer export, and exercise the sandboxed component preview and rejected inputs before publication.
