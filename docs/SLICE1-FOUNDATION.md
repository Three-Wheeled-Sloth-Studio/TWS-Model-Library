# Slice 1 foundation implementation (2026-11-28)

Status: first read-only core committed on dev. Not an end-user application or complete Slice 1.

## Implemented
- `tws_model_library.inventory.Inventory` with SQLite roots/files tables.
- Explicit registered roots; bounded scan (directory and depth limits); no symlink traversal.
- Filename-extension inventory and conservative safetensors/GGUF header checks, without executing or deserializing models.
- Lazy on-request SHA-256 with cancellation callback and stale-file checking.
- Exact duplicates require full matching hashes and distinct physical inode/device identity. No filename-based cleanup.
- Unavailable roots retain records but are excluded from current inventory; truncated/incomplete scans do not age out unvisited records.
- Tests: 8 passing under Python unittest on Linux, covering hashes, changed files, hardlinks, symlinks, interrupted scans, unavailable roots, cancellation and invalid header.

## Not implemented
- No HTTP/MCP server, installer, UI, job worker, resumable hash scheduler, source adapters, model update or consolidation operations.
- No Hugging Face directory/set semantics, GGUF tensor metadata parsing, safetensors JSON schema verification, model family inference, Windows junction detection, root-overlap deduplication, source compatibility or cloud registry integration.
- No Windows/WSL installation validation or GPU model-loading QA.
- The SQLite DB stores local paths and should remain machine-local and ignored by Git.
- Current scan marks removed files stale only after complete error-free scan. It does not delete historical records, and partial error scans keep previous rows conservative.

## Next implementation
1. Add persistent scan/hash job orchestration with cancel, resume, bounded I/O and progress events.
2. Model-set records for sharded Hugging Face checkpoints and model/component identity.
3. Read-only API and MCP surfaces with opaque identifiers and root boundary tests.
4. Windows test fixtures for junction/reparse point and concurrent file replacement.
5. Guided root discovery adapters for Song Harbor and ComfyUI; SwarmUI read-only config inspection.

## Asset Forge clarification
Asset Forge is a target consumer of future LLM-powered segmentation, articulation and other AI tools. The shared library service will manage those inference weights when they exist. That is separate from Asset Forge's existing 3D GLB/mesh asset handling, which remains under its own pipeline and manifests.
