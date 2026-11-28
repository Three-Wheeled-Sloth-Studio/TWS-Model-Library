import json
import struct
import tempfile
import unittest
from pathlib import Path

from tws_model_library import Inventory
from tws_model_library.jobs import JobManager


class JobTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "models"
        self.root.mkdir()
        self.database = self.base / "db.sqlite"
        inventory = Inventory(self.database)
        self.root_id = inventory.add_root(self.root, "Models")
        inventory.close()

    def add_model(self, name):
        data = b"1234"
        header = json.dumps({"w": {"dtype": "F32", "shape": [1], "data_offsets": [0, 4]}}).encode()
        (self.root / name).write_bytes(struct.pack("<Q", len(header)) + header + data)

    def test_scan_and_hash_jobs_persist(self):
        self.add_model("one.safetensors")
        manager = JobManager(self.database)
        scan = manager.start("scan", self.root_id)
        manager.join(scan, 5)
        self.assertEqual(manager.status(scan)["state"], "completed")
        hashing = manager.start("hash", self.root_id)
        manager.join(hashing, 5)
        self.assertEqual(manager.status(hashing)["state"], "completed")
        self.assertEqual(manager.status(hashing)["completed"], 1)
        self.assertEqual(manager.status(hashing)["total"], 1)
        self.assertEqual(JobManager(self.database).status(hashing)["state"], "completed")

    def test_cancel_finished_job_is_noop(self):
        manager = JobManager(self.database)
        job = manager.start("scan", self.root_id)
        manager.join(job, 5)
        self.assertEqual(manager.cancel(job)["state"], "completed")

    def test_restart_marks_unfinished_jobs_interrupted(self):
        JobManager(self.database)
        import sqlite3
        with sqlite3.connect(self.database) as db:
            db.execute("""INSERT INTO jobs(id,kind,root_id,state,phase,updated_at)
                VALUES ('unfinished','hash',?,'running','hashing',0)""", (self.root_id,))
        manager = JobManager(self.database)
        self.assertEqual(manager.status("unfinished")["state"], "interrupted")

    def test_unknown_root_rejected(self):
        with self.assertRaises(ValueError):
            JobManager(self.database).start("hash", 999)


if __name__ == "__main__":
    unittest.main()
