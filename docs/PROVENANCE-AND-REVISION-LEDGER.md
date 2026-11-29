# Source provenance and revision evidence (foundation)

## Purpose

This slice separates byte-level identity from a model's claimed source and source-specific revision. Hash identity is an exact SHA-256 of a scanned file. Source identity is a separately recorded claim, never guessed from a filename. A revision observation is a historical statement about a possible upstream revision, **not** proof that an update is available or compatible.

## SQLite ledger

- `source_claims`: file ID, exact SHA-256 at claim time, provider namespace, upstream source ID, installed revision, variant, evidence description, timestamp. A claim requires an active, SHA-256-hashed inventoried file.
- `revision_observations`: claim ID, observed candidate revision, evidence description, timestamp.
- Claims and observations remain as audit evidence if a subsequent scan invalidates the file hash. `matches_current_inventory` and `source_claim_matches_inventory` explicitly mark staleness.
- Revision comparison is only `same_revision` or `different_revision_unordered`. Distinct Git commits, Hugging Face revisions, Civitai IDs, semantic release versions and dates are **not** assumed to share an ordering.

## Interfaces

Read-only REST: `GET /api/v1/source-claims`, `GET /api/v1/revision-observations`. Read-only MCP: `source_claims` and `revision_observations`. HTTP/MCP mutation endpoints are deliberately absent. Recording APIs currently exist only in the internal Python `Provenance` class for future guided UI workflows and controlled source adapters. They do not download, inspect remote endpoints, or change model files.

## Future sources and updates

Provide independent opt-in adapters for Hugging Face, Civitai, GitHub Releases, and other registries. Each adapter should resolve an unambiguous source identifier, request explicit consent before transmitting any identifier or local metadata, handle credentials, limits and offline mode, and record source-specific comparison evidence. Upstream availability must be checked separately from compatibility, pinning and user approval. For sharded models, identity and updates ultimately operate on the complete model set rather than a single file. An update plan should retain the library location, stage verified downloads, then offer preview, Accept and Undo.

## Validation

`python -m unittest discover -s tests -v`: 24 passing tests at implementation time. This is Linux/unit coverage, **not** Windows or end-to-end MCP host QA. No real-provider update check is implemented yet.
