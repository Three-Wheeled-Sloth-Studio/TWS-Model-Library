import json
import tempfile
import unittest
from pathlib import Path

from tws_model_library.inventory import Inventory
from tws_model_library.mcp_server import ReadOnlyTools
from tws_model_library.model_sets import discover_model_sets


class ModelSetsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / "models" / "large-model"
        self.folder.mkdir(parents=True)
        self.database = Path(self.temp.name) / "catalog.sqlite"
        self.inv = Inventory(self.database)
        self.addCleanup(self.inv.close)
        self.root_id = self.inv.add_root(self.folder.parent, "Test")

    def write_index(self, shards):
        (self.folder / "model.safetensors.index.json").write_text(
            json.dumps({"weight_map": {f"layer{i}": value for i, value in enumerate(shards)}}),
            encoding="utf-8")

    def discover(self):
        self.inv.scan(self.root_id)
        return discover_model_sets(self.inv)

    def test_complete_indexed_set_and_mcp_read_backend(self):
        for shard in ("model-00001.safetensors", "model-00002.safetensors"):
            (self.folder / shard).write_bytes(b"dummy")
        self.write_index(["model-00001.safetensors", "model-00002.safetensors"])
        item = self.discover()[0]
        self.assertTrue(item["complete"])
        self.assertEqual(item["total_bytes"], 10)
        self.assertEqual(len(item["shards"]), 2)
        backend = ReadOnlyTools(self.database)
        self.assertTrue(backend.status()["read_only"])
        self.assertEqual(len(backend.roots()), 1)
        self.assertEqual(len(backend.artifacts()), 2)
        self.assertEqual(len(backend.model_sets()), 1)

    def test_missing_shard(self):
        (self.folder / "model-00001.safetensors").write_bytes(b"dummy")
        self.write_index(["model-00001.safetensors", "model-00002.safetensors"])
        item = self.discover()[0]
        self.assertFalse(item["complete"])
        self.assertEqual(item["missing"], ["model-00002.safetensors"])

    def test_traversal_rejected(self):
        (self.folder / "model-00001.safetensors").write_bytes(b"dummy")
        self.write_index(["model-00001.safetensors", "../outside.safetensors"])
        item = self.discover()[0]
        self.assertFalse(item["complete"])
        self.assertIn("Unsafe shard", item["error"])

    def test_invalid_json_does_not_crash_scan(self):
        (self.folder / "model-00001.safetensors").write_bytes(b"dummy")
        (self.folder / "model.safetensors.index.json").write_text("{broken", encoding="utf-8")
        self.assertIn("JSONDecodeError", self.discover()[0]["error"])

    def test_no_inventoried_files_means_no_set_guessing(self):
        self.write_index(["model-00001.safetensors"])
        self.assertEqual(self.discover(), [])


if __name__ == "__main__":
    unittest.main()
