# Inspiration and upstream references

This is independent implementation, not a fork.

- [Geekatplay ComfyUI Asset Vault](https://github.com/GeekatplayStudio/ComfyUI-Asset-Vault): local inventory, header inspection, workflow dependency indexing, metadata provenance, duplicate candidates, optional Civitai enrichment, MCP. **Proprietary/all rights reserved**. Do not copy code or docs without written permission.
- [YuE2 Studio](https://github.com/timoncool/YuE2-Studio): guided model storage relocation, adoption of existing models, model set update plans, MCP operations. MIT repository; verify file/dependency licenses before reusing any code.
- [ComfyUI extra_model_paths.yaml.example](https://github.com/Comfy-Org/ComfyUI/blob/master/extra_model_paths.yaml.example): native multiple model path support.
- [ComfyUI Manager](https://github.com/Comfy-Org/ComfyUI-Manager): model/node registry and download behavior.

## User requirements (2026-11-28)
- Shared plugin/service for Song Harbor, Asset Forge, and future TWS apps, not a ComfyUI-only plugin.
- Federated model roots, including existing ComfyUI and other directories.
- Avoid duplicating downloads; detect verified duplicates and guide consolidation/repointing.
- Version checks across Hugging Face, Civitai, GitHub and other relevant registries, not Civitai-only.
- Update models in their current library by default.
- Optional ComfyUI and SwarmUI integration.
- Native use by AI assistants as tools/skill; minimize dangerous autonomous operations.
- Independently evaluate staying with ComfyUI Desktop versus moving primary install to portable/Git.

- [AG-UI protocol](https://github.com/ag-ui-protocol/ag-ui), [1.0 specification](https://docs.ag-ui.com/spec/1.0): optional standardized agent-user event streaming, state, interrupts and tool rendering. MIT upstream; adoption deferred pending UI integration. See [evaluation](AG-UI-EVALUATION.md).
