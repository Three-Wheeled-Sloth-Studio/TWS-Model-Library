"""Conservative discovery of indexed Hugging Face sharded model sets.

This view groups files without moving, loading, or hashing model weights.
Only a trusted manifest inside a registered scanned directory defines a set.
"""

from __future__ import annotations

import json
from pathlib import Path

from .inventory import Inventory

INDEX_NAMES = ("model.safetensors.index.json", "pytorch_model.bin.index.json")
MAX_INDEX_BYTES = 8 * 1024 * 1024
MAX_SHARDS = 4096


def _describe(folder: Path, root: Path, name: str) -> dict:
    index = folder / name
    result = {"root": str(root), "directory": str(folder.relative_to(root)),
              "manifest": name, "format": "safetensors" if name.startswith("model.") else "pytorch-bin",
              "shards": [], "missing": [], "complete": False, "error": None,
              "total_bytes": 0}
    try:
        if index.is_symlink() or index.stat().st_size > MAX_INDEX_BYTES:
            raise ValueError("Manifest is a symlink or exceeds size limit")
        data = json.loads(index.read_text(encoding="utf-8"))
        mapping = data.get("weight_map")
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError("Missing or empty weight_map")
        shards = set(mapping.values())
        if len(shards) > MAX_SHARDS or not all(isinstance(s, str) for s in shards):
            raise ValueError("Invalid shard list")
        extension = ".safetensors" if result["format"] == "safetensors" else ".bin"
        if not all(s not in (".", "..") and Path(s).name == s and
                   "/" not in s and "\\" not in s and s.endswith(extension) for s in shards):
            raise ValueError("Unsafe shard path or inconsistent format")
        result["shards"] = sorted(shards)
        for shard in result["shards"]:
            path = folder / shard
            if path.is_symlink() or not path.is_file():
                result["missing"].append(shard)
            else:
                result["total_bytes"] += path.stat().st_size
        result["complete"] = not result["missing"]
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError, AttributeError) as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def discover_model_sets(inventory: Inventory, *, max_directories: int = 4000) -> list[dict]:
    """Inspect manifests adjacent to inventoried model files, with a hard directory cap."""
    if max_directories < 1:
        raise ValueError("Invalid directory bound")
    candidates: set[tuple[str, str]] = set()
    for record in inventory.files():
        candidates.add((record["root"], str(Path(record["relpath"]).parent)))
    results = []
    for root_name, rel_dir in sorted(candidates)[:max_directories]:
        root = Path(root_name)
        folder = root / rel_dir
        if folder.is_symlink() or not folder.resolve().is_relative_to(root.resolve()):
            continue
        for name in INDEX_NAMES:
            if (folder / name).exists() or (folder / name).is_symlink():
                results.append(_describe(folder, root, name))
    return results
