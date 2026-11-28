# TWS Model Library

Federated, local-first AI model inventory and lifecycle management for Three-Wheeled Sloth Studio applications. **Planning phase; no runnable service yet.**

## Purpose

- Discover multiple existing libraries without mandatory migration or duplicate downloads.
- Track precise model identity, role, format, variants, provenance, physical location, and application consumers.
- Find exact duplicate weights and preview safe consolidation/repointing with recovery.
- Check model revisions across Hugging Face, Civitai, GitHub Releases and other appropriate sources, distinguishing availability from compatibility.
- Update models in their current library by default, with staging, verification, and rollback.
- Integrate first with Song Harbor and Asset Forge; optionally ComfyUI, SwarmUI, TWS-Video/Maestro, Ollama and other tools.
- Expose a local API, MCP tools, and an AI agent skill with read-only defaults and explicit mutation approvals.

This is **not** a ComfyUI custom-node plugin, nor a fork of ComfyUI Asset Vault.

## Documents

- [Architecture](docs/ARCHITECTURE.md)
- [Proposed API and adapters](docs/API-CONTRACT.md)
- [Roadmap and QA gates](docs/ROADMAP.md)
- [Upstream references and requirements](docs/REFERENCES.md)
- [Development rules](AGENTS.md)

## Development

Develop on `dev`; keep `main` stable. No feature branches. Promotion requires explicit approval and QA. The initial implementation slice is read-only discovery and inventory. Do not assume documented contracts are already implemented.

## License

The repository currently contains an AGPL-3.0 license. License choice is under review before implementation; do not assume MIT until explicitly changed.

## Research notes
- [Initial consumer code audit](docs/INITIAL-CONSUMER-AUDIT.md)
- [AG-UI evaluation and decision](docs/AG-UI-EVALUATION.md)

## Current implementation status
A Python read-only inventory foundation with SQLite and eight passing unit tests is on `dev`. It is not yet a server, installer or complete product. See [Slice 1 foundation and QA](docs/SLICE1-FOUNDATION.md).
