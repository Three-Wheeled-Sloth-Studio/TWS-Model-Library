# Roadmap and QA gates

## Slice 0: research and contracts (initial)
- [x] Establish public repo, main/dev branch policy.
- [x] Document architecture, API, adapter interfaces, and safety.
- [ ] Audit Song Harbor existing install/discovery code.
- [ ] Audit Asset Forge and TWS-Video model conventions.
- [ ] Validate YuE2 model adoption, relocation, update handling as inspiration only.
- [ ] Inspect ComfyUI Desktop/portable and SwarmUI path conventions.
- [ ] Decide runtime, packaging, schema, and migration strategy.

## Slice 1: read-only discovery (in progress)
- [ ] Guided installation/root discovery; no hard-coded drive letters.
- [ ] SQLite schema for roots, files, artifacts, variants, versions, consumers, provenance, jobs.
- [ ] Fast filesystem and header inventory; duplicate scans, linked roots, symlink loop safety.
- [ ] SHA-256 queue with pause/cancel/resume, IO throttle, progress, cache invalidation.
- [ ] Exact duplicates vs probable duplicates vs related variants, with evidence.
- [x] Loopback read-only HTTP GET and optional stdio MCP inspection surface (host QA pending).
- [ ] Tests with synthetic models and disconnected drives.
Gate: scan changes no source files; results do not label related variants as exact duplicates; Windows hardware check required.

## Slice 2: sharing and adoption
- [ ] Song Harbor and Asset Forge adapters; ComfyUI config adapter.
- [ ] Adoption of already downloaded weights before offering download.
- [ ] Preview/accept native-path configuration; safe links only where necessary.
- [ ] Consolidation plans with canonical selection, consumer/reference checks, recoverable quarantine, undo.
- [ ] Batch progress, cancel, retry and clear errors.
Gate: two distinct applications resolve a shared file; interrupted operations recover without data loss.

## Slice 3: updates
- [ ] HF, Civitai, GitHub release adapters; extensible registry interface.
- [ ] Version freshness distinct from compatibility/recommendation/requirement.
- [ ] Respect pinned versions and model component dependencies.
- [ ] Staged, verified, resumable downloads and atomic activation/rollback.
- [ ] Update in existing library by default.
Gate: failure leaves previous model usable; no unintended duplicate downloads.

## Slice 4: broad integration
- [ ] SwarmUI and TWS-Video/Maestro adapters.
- [ ] Managed external Ollama/LM Studio support where APIs permit.
- [ ] Python/Rust client packages and embedded UI widgets.
- [ ] Guarded MCP mutations, reusable AI skill, activity/audit UI.
- [ ] Windows installer and batch launcher, auto-discovery and in-app updates.
Gate: no required manual CLI tasks for standard user flows.

## Separate research track: ComfyUI Desktop versus portable/Git
Evaluate installation and update reliability, custom-node support, external model path behavior, dependency isolation, Desktop-managed constraints, SwarmUI integration, recoverability, and migration effort. Test real existing workflows and models. Do not recommend migration solely because Asset Vault's launch/updater features are disabled under Desktop. Produce a recommendation and reversible migration plan before changing the primary instance.

## Working principles
No destructive silent action. Source-specific license, hash, and revision information must be preserved. False-positive duplicate cleanup is a critical defect. Batch operations expose truthful progress and per-item errors. Only explicitly approved and QA-ready changes move dev to main.

## Audit progress (2026-11-28)
- [x] Initial Song Harbor checkpoint discovery/storage/installer code inspection; follow-up caller and test audit remains.
- [x] Initial Asset Forge 3D model folder and manifest inspection; inference-model requirements remain unknown.
- [x] Initial TWS-Video asset-manifest inspection; preserve its main-only branch policy.
- [x] AG-UI evaluation: optional agent-to-UI adapter deferred until Slice 4; neutral job events in Slice 1.
- [ ] Native ComfyUI Desktop/portable and SwarmUI adapter audit and Windows verification.

See [consumer audit](INITIAL-CONSUMER-AUDIT.md) and [AG-UI evaluation](AG-UI-EVALUATION.md).

## Slice 1 implementation checkpoint (2026-11-28)
- [x] Initial SQLite root/file inventory, bounded non-executing scan, conservative safetensors/GGUF headers.
- [x] On-demand SHA-256, exact duplicate reporting with physical-identity guard, and eight unit tests (Linux).
- [ ] Persistent progress jobs, full metadata/model-set identification, local REST/MCP server, Windows junction tests and integration adapters.
See [foundation QA](SLICE1-FOUNDATION.md). Asset Forge is a future LLM inference-weight consumer distinct from its current 3D asset manifests.

## Current state (2026-11-29; supersedes earlier Slice 1 checkpoint)
- Implemented: SQLite root/file inventory, bounded scan and header checks, lazy SHA-256 and exact duplicate-file candidates, persistent scan/hash jobs, developer CLI and Windows batch launcher, loopback HTTP GET API, indexed HF sharded-model discovery, optional read-only MCP stdio adapter, local source-claim and revision-observation ledger.
- Verified: 24 Python unit tests on Linux; no Windows integration or MCP-host conformance QA.
- Not implemented: guided UI/setup, physical consolidation, rollback, source metadata lookups, true version freshness/compatibility, downloads, consumer integrations, root overlap/junction handling and complete artifact/variant/consumer schema.
- Next: unify CLI/MCP catalog defaults, implement opt-in read-only source adapter framework and first Hugging Face/GitHub Releases metadata checks, preserve evidence/freshness/offline semantics, add fixtures for failure cases. Civitai is an additional adapter, not the sole source.
- No permission to promote dev to main. See [handoff](HANDOFF-2026-11-29.md).
