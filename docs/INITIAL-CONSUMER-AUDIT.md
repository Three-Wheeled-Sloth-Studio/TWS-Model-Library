# Initial consumer audit (2026-11-28)

Scope: repository-code inspection through GitHub, not local Windows installation testing. Findings are limited to inspected files and do not assert complete system coverage.

## Song Harbor
Sources on dev:
- `app/backend/shared_model_settings.py`: stores one absolute shared model directory via workspace settings, validates avoiding application/work directories, writes atomically, advertises restart required. Its own docstring explicitly says no scans/downloads/runtime loads.
- `app/backend/model_registry.py`: bounded depth 3 / max 400 directory scan of MOSS checkpoints, no symlink traversal or model execution. Explicit register/unregister, WSL registration, JSON registry and install-manifest-based trust fingerprint. Registration status does not imply safe runtime loading.
- `app/backend/ace_install.py`: ACE native checkpoint root honors `ACESTEP_CHECKPOINTS_DIR` or ACE .env; allowlisted `ACE-Step/acestep-v15-base`, disk preflight, staged HF snapshot download, target-appearance guard, preserves failed staging.
- `app/backend/moss_setup_worker.py`: WSL/Linux isolated runtime; explicit HF cache environment, pinned SGLang revision; MOSS repository inventory and license checks before download.

Implications:
1. Do not replace Song Harbor settings/model registry in one pass. Build adapter that discovers several distinct stores, including native ACE checkpoints, Song Harbor root, WSL MOSS and HF cache.
2. Existing model install manifests can seed release revision and expected per-file hashes. Map path-based local IDs to stable library artifact IDs without breaking current API or trust controls.
3. Reuse installer safety concepts: staged download, allowlist, size/license preflight, non-overwrite, trust provenance. The future source adapter must avoid duplicate HF downloads and respect explicitly approved installs.
4. WSL filesystems require distinct root semantics and costs. Do not assume a Windows path points to a WSL checkpoint.
5. Confirm which existing Song Harbor UI paths call each setting before proposing an integration patch.

## Asset Forge
Sources on main:
- `apps/desktop/src/modelToolPreferences.ts`: model-folder and orientation-manifest preferences are project-scoped localStorage values with fallback `assets\\models\\ships`. These refer to 3D ship assets rather than inference weights.
- `docs/model-hardpoints.md`: shared remembered model folder for orientation/hardpoints/optimization, separate project-local manifests and explicit approval before publishing.

Implications:
1. Asset Forge is not currently proven to manage large inference model checkpoints.
2. Model Library's initial artifact scope is AI weights. Keep 3D asset manifests and mesh LOD versions distinct; do not deduplicate GLB models by AI weight assumptions.
3. Add a future processing-model adapter only after identifying inference models actually used by segmentation/articulation/decomposition workflows.
4. Preserve existing project-scoped local preferences.

## TWS-Video
Sources on main:
- `AGENTS.md`: main-only repository, Windows batch launchers, no automatic large downloads or unintended external mutations.
- `README.md` and `tools/sync_feature_ship.py`: canonical Imperatus-Assets manifests, checksum verification, staging of selected GLBs/LODs.

Implications:
1. Current inspected pipeline concerns 3D asset provenance, not necessarily AI model weights.
2. Optional future adapter should respect canonical asset manifests and never rewrite Imperatus-Assets.
3. The project-specific main-only branch policy takes precedence for any TWS-Video changes.

## External apps
- ComfyUI: supports `extra_model_paths.yaml` for native multi-root discovery. Verify Desktop-specific configuration generation and restart behavior on Windows.
- SwarmUI: integration feasibility and exact path conventions remain unverified. No write adapter until a code/Windows audit.
- Ollama/HF-managed caches: initially read-only external roots, never rewrite store internals.

## Risks requiring tests
- Same bytes under two symlinked roots must count as one physical copy.
- A sharded HF model is a model set with component dependencies, not a single interchangeable file.
- Model release, quantization, source and runtime requirements must be distinct from content hash.
- WSL and Windows paths require separate root adapters.
- Application-owned model caches may already deduplicate internally.
- Agent approval must not bypass local verification and transaction policy.

## Next research
- Trace Song Harbor model UI/API callers and ACE/MOSS installer tests.
- Inspect Asset Forge planned AI segmentation/articulation pipelines to identify actual ML weights.
- Evaluate ComfyUI Desktop vs portable and SwarmUI path configuration, then validate on the user's Windows machine.

## SwarmUI path audit (upstream documentation and code)
Sources:
- https://github.com/mcmonkeyprojects/SwarmUI/blob/master/docs/Advanced%20Usage.md
- https://github.com/mcmonkeyprojects/SwarmUI/blob/master/src/BuiltinExtensions/ComfyUIBackend/ComfyUISelfStartBackend.cs
- https://github.com/mcmonkeyprojects/SwarmUI/blob/master/src/BuiltinExtensions/ComfyUIBackend/README.md

Findings:
1. SwarmUI already supports multiple model roots through semicolon-delimited `Server Configuration -> Paths -> ModelRoot`. Subdirectory settings such as `SDModelFolder` can also contain semicolon-delimited values. Ordering controls preference, and `DownloadToRootID` chooses a download destination.
2. A self-starting ComfyUI backend generates an extra model paths YAML file from SwarmUI settings. This means a TWS adapter should generally change Swarm's native path settings and let Swarm generate its own config, rather than editing generated YAML.
3. API-By-URL ComfyUI integration requires the same relative model paths on both sides, and is documented as more complex than self-start. Validate with actual installed instances.
4. SwarmUI has a model-path-changed event that reloads relevant self-start backends. Treat restart/reload as a potentially disruptive operation requiring explicit approval and in-use checks.

Implications: SwarmUI native multi-root support makes it a promising early read-only adapter. It may not require symlinks at all. Test case: a ComfyUI-held model becomes visible to SwarmUI, with the same relative path, without physical copying. Do not write to SwarmUI's generated files.

## ComfyUI Desktop versus portable research status
Official ComfyUI docs describe Desktop as tracking stable releases with its own auto-update cadence; newer/nightly core nodes can appear in portable/Git installations earlier. Desktop's initial usability and managed update behavior must be weighed against flexibility and extension compatibility, not treated as defects by default.

Hypothesis: keep Desktop as primary until a reproducible Windows comparison demonstrates a specific workflow that works materially better in portable/Git, or SwarmUI self-start integration requires an independent backend. A secondary portable test install is safer than migrating a working primary blindly.

Validation matrix: exact version and Python runtime; custom node imports; model path resolution; restart behavior; five representative workflows (image, video, audio, model loader, custom node); SwarmUI self-start and API-by-URL; unattended startup and update recovery. No migration performed.
