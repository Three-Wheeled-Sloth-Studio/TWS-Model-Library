# TWS Model Library development rules

Follow the Three-Wheeled Sloth Studio development standards.

## Branch policy
- Develop on `dev`; `main` stays stable.
- Never create feature branches. Promote `dev` to `main` only after explicit user approval and QA.
- Keep documentation and tests with each coherent change.

## Product boundaries
- This is a standalone local-first library service with adapters for Song Harbor, Asset Forge, and other TWS tools, not a ComfyUI custom-node plugin.
- Support optional ComfyUI, SwarmUI, Ollama, and LM Studio integration without making any application mandatory.
- A federated library indexes existing model roots. Do not mandate a migration to one central physical folder.
- Use independently authored code; ComfyUI Asset Vault is proprietary and only a conceptual reference.

## Safety
- Scans are read-only. Never silently move, overwrite, update, replace, or delete model data.
- Use opaque asset IDs and configured root scopes in mutating API calls. Reject path traversal, symlink escapes, and paths outside approved roots.
- Do not upload local paths, manifests, files, user prompts, or credentials. Any external provenance lookup must be opt-in and disclose transmitted identifiers.
- Stage downloads, verify integrity, perform atomic activation where possible, and retain rollback and transaction logs.
- Exact SHA-256 equality identifies duplicate bytes; filenames and similar model family names alone never authorize consolidation.
- Distinguish installed, available, compatible, recommended, and required revisions. Preserve pinned versions.
- Handle offline/unplugged roots and running consumers without treating them as unused.
- Tool/agent access defaults to read-only; mutating MCP/API actions require explicit user approval and robust audit logging.

## Interaction
- Compact icon-first UI, accessible labels, distinct status/error states.
- Provide discover/install/adopt, batch actions, completed/total progress, cancellation, retry, preview, Accept, and Undo where relevant.
- Errors start with ERROR: and say what was not changed.
- Discover drive paths rather than hardcoding C:, D:, or G:.

## Validation
- Exercise tests for duplicate detection, root boundaries, cancelled download, interrupted migration, update rollback, symlink/junction cycles, and multi-consumer compatibility.
- Never claim Windows/ComfyUI hardware QA from Linux-only or mocked tests.
- Preserve application-owned caches (Hugging Face/Ollama) unless supported adapters explicitly authorize changes.
