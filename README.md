# TWS Model Library

Federated, local-first AI model inventory and lifecycle management for Three-Wheeled Sloth Studio applications. **Read-only developer foundation is runnable on `dev`; this is not yet an end-user product.**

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
- [API implementation status and proposed adapters](docs/API-CONTRACT.md)
- [Roadmap and QA gates](docs/ROADMAP.md)
- [Upstream references and requirements](docs/REFERENCES.md)
- [Development rules](AGENTS.md)

## Development

Develop on `dev`; keep `main` stable. No feature branches. Promotion requires explicit approval and QA. The initial implementation slice is read-only discovery and inventory. Do not assume documented contracts are already implemented.

## License

The repository currently contains an AGPL-3.0 license. AGPL-3.0 is the agreed project license.

## Research notes
- [Initial consumer code audit](docs/INITIAL-CONSUMER-AUDIT.md)
- [AG-UI evaluation and decision](docs/AG-UI-EVALUATION.md)

## Current implementation status (2026-11-29)
Python foundation: bounded local inventory, lazy SHA-256, exact duplicate-file candidates, persistent scan/hash job records, indexed Hugging Face sharded-model grouping, source claims, and revision observations. A loopback HTTP GET API and optional stdio MCP inspection adapter exist. CLI and Windows batch launcher are developer tools only.

Automated online update checks, compatibility verification, guided setup, consumer adapters, downloads, consolidation, UI, undo, and Windows integration QA are **not** implemented. Different upstream revisions do not prove a newer version.

- [Foundation and QA](docs/SLICE1-FOUNDATION.md)
- [Model sets and MCP](docs/MODEL-SETS-AND-MCP.md)
- [Revision evidence](docs/PROVENANCE-AND-REVISION-LEDGER.md)
- [Current handoff](docs/HANDOFF-2026-11-29.md)

Developer: `python -m tws_model_library --help`; tests: `python -m unittest discover -s tests -v`. The CLI and optional MCP adapter currently use different default SQLite paths. Set `TWS_MODEL_LIBRARY_DB` for MCP to point to the CLI catalog until unified.
