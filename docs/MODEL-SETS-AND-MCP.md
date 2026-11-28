# Indexed model sets and read-only MCP (foundation)

## Logical model sets

The inventory remains file based, but `GET /api/v1/model-sets` groups indexed Hugging Face shards into logical sets. Supported manifests: `model.safetensors.index.json` and `pytorch_model.bin.index.json`. A set lists its manifest, format, relative directory, shard basenames, missing files, summed on-disk shard bytes and completeness flag. It does **not** prove the weights are valid, compatible, or up to date. A lone unindexed model, split GGUF distribution, LoRA collection or arbitrary neighboring files are not silently grouped.

Discovery is read-only, limited to directories represented in the latest inventory; scan a registered root before querying it. Candidate directories are bounded to 4,000 by default and manifest JSON is limited to 8 MiB. Symlinks, shard traversal and mixed shard extensions are refused. Scans that hit bounds may yield incomplete discovery; there is no automatic cleanup or consolidation.

The older `/api/v1/duplicates` response is **byte-identical file candidates only**, requiring SHA-256. A shard duplicate is **not** a recommendation to remove it. Safe consolidation of model sets requires further dependency and consumer reference analysis, explicit user review and backups.

## MCP

The optional `mcp` extra provides a local **stdio** MCP server for agents, using the official MCP Python SDK:

```sh
pip install '.[mcp]'
python -m tws_model_library.mcp_server
```

The MCP host can launch that command as a subprocess; it should provide the same Python environment as the installation. Set `TWS_MODEL_LIBRARY_DB` to the **existing** SQLite catalog path. If omitted, the default is `~/.tws-model-library/inventory.sqlite`; paths must be configured per installation. This is an adapter, not an MCP tool that launches scans or performs changes.

Tools exposed: `status`, `roots`, `artifacts`, `duplicate_files`, `model_sets`. All are read-only catalog queries. No model download/update, root registration, deduplication, deletion or filesystem rewrites are exposed to agents. MCP client integration and cross-platform packaging still need real-environment QA.

## Next steps

- Implement model identity with hashes and provider-independent provenance, keeping filenames and source metadata distinct from verifiable file content.
- Develop user-approved dependency-aware consolidation plans, including whole-model-set checks, rollback and consumer path compatibility.
- Add pluggable update-source connectors and manual URL checks, with model-library placement preserved.
- Verify Song Harbor, Asset Forge and ComfyUI/SwarmUI adapters against real application installations.
