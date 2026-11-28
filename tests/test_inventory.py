import json
import os
import struct
import tempfile
import unittest
from pathlib import Path

from tws_model_library import Inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root1 = self.base / "one"
        self.root2 = self.base / "two"
        self.root1.mkdir()
        self.root2.mkdir()
        self.inventory = Inventory(self.base / "inventory.sqlite")
        self.addCleanup(self.inventory.close)
        self.id1 = self.inventory.add_root(self.root1, "First")
        self.id2 = self.inventory.add_root(self.root2, "Second")

    def safetensors(self, path, data=b"weights"):
        header = json.dumps({"w": {"dtype": "F32", "shape": [1], "data_offsets": [0, len(data)]}}).encode()
        path.write_bytes(struct.pack("<Q", len(header)) + header + data)

    def test_exact_duplicates_and_changed_file(self):
        a = self.root1 / "a.safetensors"
        b = self.root2 / "renamed.safetensors"
        self.safetensors(a)
        b.write_bytes(a.read_bytes())
        self.inventory.scan(self.id1)
        self.inventory.scan(self.id2)
        for item in self.inventory.files():
            self.assertEqual(item["format"], "safetensors-header")
            self.inventory.hash_file(item["id"])
        self.assertEqual(len(self.inventory.duplicates()), 1)
        b.write_bytes(b.read_bytes() + b"different")
        self.inventory.scan(self.id2)
        self.assertEqual(self.inventory.duplicates(), [])

    def test_only_fully_hashed_files_are_duplicates(self):
        self.safetensors(self.root1 / "a.safetensors")
        self.safetensors(self.root2 / "b.safetensors")
        self.inventory.scan(self.id1)
        self.inventory.scan(self.id2)
        self.inventory.hash_file(self.inventory.files()[0]["id"])
        self.assertEqual(self.inventory.duplicates(), [])

    def test_symlink_not_traversed(self):
        self.safetensors(self.root2 / "outside.safetensors")
        try:
            (self.root1 / "linked.safetensors").symlink_to(self.root2 / "outside.safetensors")
            (self.root1 / "nested").symlink_to(self.root2, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink unavailable")
        self.inventory.scan(self.id1)
        self.assertEqual(self.inventory.files(), [])

    def test_truncated_scan_keeps_old_records(self):
        self.safetensors(self.root1 / "old.safetensors")
        self.inventory.scan(self.id1)
        (self.root1 / "deep").mkdir()
        result = self.inventory.scan(self.id1, max_dirs=1)
        self.assertTrue(result.truncated)
        self.assertEqual(len(self.inventory.files()), 1)

    def test_unavailable_root_retains_inventory(self):
        self.safetensors(self.root1 / "file.safetensors")
        self.inventory.scan(self.id1)
        self.root1.rename(self.base / "disconnected")
        result = self.inventory.scan(self.id1)
        self.assertIn("unavailable", result.errors[0])
        # Hidden from current results but retained in storage for reconnection.
        self.assertEqual(self.inventory.files(), [])
        self.assertEqual(self.inventory.db.execute("SELECT count(*) FROM files").fetchone()[0], 1)

    def test_hash_cancel_keeps_unhashed(self):
        self.safetensors(self.root1 / "a.safetensors")
        self.inventory.scan(self.id1)
        item = self.inventory.files()[0]
        self.assertIsNone(self.inventory.hash_file(item["id"], cancelled=lambda: True))
        self.assertIsNone(self.inventory.files()[0]["sha256"])

    def test_invalid_header_detected(self):
        (self.root1 / "bad.safetensors").write_bytes(b"not weights")
        self.inventory.scan(self.id1)
        self.assertEqual(self.inventory.files()[0]["format"], "invalid-header")

    def test_same_physical_file_not_duplicate(self):
        self.safetensors(self.root1 / "a.safetensors")
        os.link(self.root1 / "a.safetensors", self.root1 / "b.safetensors")
        self.inventory.scan(self.id1)
        for item in self.inventory.files():
            self.inventory.hash_file(item["id"])
        self.assertEqual(self.inventory.duplicates(), [])


if __name__ == "__main__":
    unittest.main()
