# Service and adapter contract v0.1

Status: broader proposed contract; a smaller read-only subset exists on dev as of 2026-11-29. Routes under Proposed below are not necessarily implemented.

## Implemented developer interfaces
- HTTP GET: `/api/v1/health`, `/api/v1/roots`, `/api/v1/artifacts`, `/api/v1/duplicates`, `/api/v1/model-sets`, `/api/v1/source-claims`, `/api/v1/revision-observations`, `/api/v1/jobs/{32-character lowercase hex ID}`.
- HTTP POST returns 405. Root registration and scan/hash initiation currently require developer CLI; neither is an HTTP endpoint.
- Optional stdio MCP read tools: `status`, `roots`, `artifacts`, `duplicate_files`, `model_sets`, `source_claims`, `revision_observations`.
- The API is loopback-only and unauthenticated. Do not proxy or expose it to other users.

## API conventions
Local REST `/api/v1`, JSON, stable opaque IDs, request/transaction IDs, explicit status and errors. Read-only by default. No raw arbitrary destination paths in write requests. Root registration occurs through an authenticated local settings workflow.

### Proposed read and planning operations
- `GET /health`
- `GET /roots`: status, capabilities, free space, manager, last scan
- `POST /inventory/scans`: approved scan roots, resumable job
- `GET /jobs/{id}`: state, phase, current item, completed/total, errors
- `GET /artifacts`: query by family, role, variant, location, integrity
- `GET /artifacts/{id}`: identities, files, provenance, consumers
- `GET /consumers`: registered applications and model requirements
- `GET /duplicates`: exact / probable / related, confidence and bytes
- `POST /update-plans`: immutable proposal, source freshness and compatibility
- `POST /consolidation-plans`: proposed canonical copy, changes and savings

### Mutations (separate capability/approval)
- `POST /plans/{id}/accept`: explicit approved proposal, idempotency key
- `POST /transactions/{id}/cancel`: safe cancellation at phase boundary
- `POST /transactions/{id}/undo`: recover if possible and report exact outcome
- `POST /downloads`: trusted source, selected revision, staged verification
- `POST /adoptions`: register existing verified artifact without download

An operation must not return success until its committed state is verified. Partial batches return per-item outcomes. Never represent staging or model checks as installed updates.

## Consumer adapter
`probe()` -> installation/version/running state.
`discover_roots()` -> roots/ownership/capabilities.
`requirements()` -> artifact roles, versions, compatible variants, pin policy.
`resolve(model_id, variant)` -> usable reference and needed configuration.
`plan_configure(reference)` -> exact proposed config/link changes.
`apply_configure(approved_plan)` -> idempotent changes and rollback receipt.
`validate(reference)` -> application can resolve and load metadata.
`is_busy()` -> guards in-use replacement and restart.
`on_inventory_changed(event)` -> UI refresh without reopening dialogs.

ComfyUI adapter: use supported extra_model_paths.yaml conventions, preserving existing YAML entries and user customization. SwarmUI adapter: verify native shared path behavior before enabling writes.

## Source adapter
`identify(local_artifact)`, `list_releases(source_id)`, `fetch_manifest(revision)`, `plan_download(variant)`, `verify(download)`. Source freshness, rate limits, trust, licenses, and authentication are explicit fields. Versions are source-specific; Git commit ordering, Civitai version IDs, and semantic versions must not be conflated.

## MCP
Initially only: `library_status`, `library_search`, `library_inspect`, `library_find_duplicates`, `library_check_updates`, `library_plan_update`, `library_plan_consolidation`, `library_job_status`.
Write-capable tools are a later separately gated slice with explicit user confirmation, transaction previews, and auditing. Publish a reusable agent skill that explains the safe tool flow.
