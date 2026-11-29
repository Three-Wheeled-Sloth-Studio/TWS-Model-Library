# Architecture v0.1

Status: target architecture with partially implemented read-only foundation (2026-11-29). See SLICE1-FOUNDATION.md and HANDOFF-2026-11-29.md for actual coverage.

## Mission
A local-first shared model inventory and lifecycle service for TWS applications. It can expose models already in ComfyUI or other directories without duplicating weights. ComfyUI and SwarmUI are optional consumers. No ComfyUI custom-node plugin is required.

## Current versus target
The SQLite inventory, scan/hash jobs, loopback HTTP GET interface, optional stdio MCP reader, indexed model-set discovery, and source/revision evidence ledger exist. The items below describe the broader target, not shipped features. There are no network update checks or write-capable service endpoints.

## Deployment
- One local daemon/service, SQLite database, HTTP API bound to 127.0.0.1, optional MCP endpoint, compact desktop/web UI.
- A reusable Python client and Rust client for Song Harbor, Asset Forge, and other TWS tools.
- Application adapters own native configuration and compatibility rules. Model loading/inference remains in the consuming application.
- Installation/restart/update integration must be guided from the application and avoid routine manual CLI steps.

## Federated roots
- Register one or more library roots, including ComfyUI Desktop, ComfyUI portable, SwarmUI, application-owned roots, Hugging Face cache, and Ollama/LM Studio managed locations.
- Root properties: id, canonical path, owner/manager, supported roles, read/write capabilities, priority, availability, filesystem, discovery source, and retention policy.
- Scanning must handle overlapping roots, reparse points, junctions, symlinks, mount changes, and unplugged volumes. Track physical identities to avoid double counting.
- Never take ownership of an application-managed cache merely because it is indexed. Native configuration is preferred to links; links are preferred to copies when safe.
- Preserve model physical location on updates unless an explicit destination policy changes it.

## Model identities
1. Artifact bytes: full SHA-256 + size, and format integrity.
2. Release: upstream source, repository/model id, immutable revision, release version.
3. Variant: precision, quantization, architecture, model role, component, fine-tune, compatibility constraints.
4. Family: logical model lineage, without treating related variants as duplicates.

Do not infer release identity from filenames alone. Record metadata provenance and confidence. Initial inventory should avoid hashing all large files; background hashing must be cancellable, resumable, and throttled.

## Storage lifecycle
- Discovery -> inventory -> provenance resolution -> consumer mapping -> update/duplicate planning -> user approval -> staged operation -> verification -> activation -> recovery window.
- Update compatibility is checked per consumer and dependency group; an upstream newer revision alone is not an instruction to replace.
- Downloads go to temporary staging with expected hashes/size, then atomically activated when filesystem capabilities allow. Never patch weights in place.
- A transactional journal records planned and completed changes and enables recovery after interruption.
- Deduplication must verify exact hashes and references, select a canonical physical copy, repoint consumers, validate paths, quarantine redundant copies, and offer undo.
- Moving files to trash may not immediately reclaim disk space; report potential and actual reclaimed bytes distinctly.
- Keep previous revisions while pinned, referenced, in use, or within rollback policy.

## Interfaces and trust
- HTTP API with stable versioned DTOs and request IDs. Loopback binding by default.
- MCP tools for search, inspect, resolve, explain compatibility, plan updates, and plan consolidation. Mutation tools are separately opt-in with approval tokens/transactions, audit trail, and per-root policy.
- No arbitrary filesystem paths accepted by mutation endpoints. Validate opaque IDs against roots and canonical resolved paths.
- External updates use source adapters: Hugging Face, Civitai, GitHub Releases, and supported application registries. Offline is a normal state, never silently 'current'.
- Distinguish read-only discovery, consented metadata lookup, downloading, and destructive cleanup permissions.

## First target consumers
Song Harbor: ACE-Step/YuE/separation; Asset Forge: 3D models; TWS-Video/Maestro: video models; optional ComfyUI/SwarmUI. Ollama and Hugging Face caches initially read-only.

## Open design decisions
- Implementation runtime (Python service versus Rust core): prototype with Python for broad model-format inspection, preserve language-neutral API.
- Windows service lifecycle and installer integration.
- Whether a Windows junction/hardlink fallback is required for particular consumers.
- Definition of semantic compatibility beyond exact artifact identity.
- Ownership and migration rules for application-managed stores.

## Agent-user interaction and eventing
The canonical service interface remains REST, with read-only MCP for agent tools. Internal typed job events expose status and truthful progress to embedded UIs; future optional AG-UI translation can expose agent-run events and user approvals. AG-UI is not a required dependency of discovery, installs, or updates, and never grants mutation permission. The backend validates approved immutable plans, scoped roots and transaction state regardless of client. See [AG-UI evaluation](AG-UI-EVALUATION.md).

## AI weights versus 3D assets
Initial inventory covers inference model weights and their component sets. Asset Forge and TWS-Video currently have 3D mesh/LOD manifests and folder preferences. Those remain independently owned and are not treated as AI checkpoint families. A future generalized artifact layer may support 3D assets with separate rules. See [initial consumer audit](INITIAL-CONSUMER-AUDIT.md).
