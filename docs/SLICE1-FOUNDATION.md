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

## Not implemented at initial checkpoint (historical)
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

## Second implementation checkpoint (2026-11-28)
- Added `jobs.py`: one active scan/hash job per manager, SQLite-persisted state, cancellation, completed/total hash progress, partial failures, and explicit interrupted state after restart. Scans are indeterminate while traversing, then record discovered totals; per-directory progress remains future work.
- Added `server.py`: loopback-only HTTP GET endpoints `/api/v1/health`, `/api/v1/roots`, `/api/v1/artifacts`, `/api/v1/duplicates`, `/api/v1/jobs/{id}`. POST responds 405; no CORS or remote binding.
- Added developer CLI (`python -m tws_model_library`) and Windows `scripts/launch-model-library-dev.bat`. This is a development entry point, not a guided installer/UI.
- Tests: 15 passing with unittest and compileall under Linux; no Windows launch or model load verification.

### Known limitations
- HTTP reads include local paths and are intended for the local user's process. Do not expose loopback service through a proxy or LAN; authorization is needed before remote features.
- JobManager currently assumes a single active service instance. Creating a second manager in the same process while a job is running is unsupported; service startup marks prior in-flight jobs interrupted.
- The HTTP service reads existing jobs but deliberately offers no job-start or mutation endpoints. The developer CLI starts scan/hash operations.
- Scan cancellation is checked between directory entries. Hash cancellation is checked between 1 MiB chunks; there is no bandwidth throttle or persistent queue resume yet.
- At the second checkpoint MCP was not yet implemented; an optional stdio MCP adapter was subsequently added. Real client QA is pending.

## Latest implementation checkpoint (2026-11-29)
Earlier 8-test and 15-test snapshots above are historical, superseded by this checkpoint.

- Bounded, read-only indexed HF sharded-model grouping, with missing-shard and presence-based completeness detection.
- Optional Python MCP SDK stdio reader; no real-host conformance validation.
- SQLite source claims bound to hashed file inventory and revision observations that do not assume an ordering of differing identifiers. Claims show stale status after rescan.
- HTTP GET now additionally supports /api/v1/model-sets, /api/v1/source-claims and /api/v1/revision-observations.
- Verified: 24/24 Python unittest tests on Linux on 2026-11-29.

### Active limitations
- CLI and MCP currently default to different SQLite paths. Set TWS_MODEL_LIBRARY_DB for MCP to the CLI-created catalog path until this is unified.
- REST and MCP remain read-only; internal Python methods record local metadata but no source-provider lookup is performed.
- No revision ordering, compatibility check, remote update detection, downloads, consolidation plan, guided UI or undo.
- No Windows junction/reparse-point, real-app consumer, or end-to-end MCP-host tests. No production-readiness claim.

See HANDOFF-2026-11-29.md for next work.
