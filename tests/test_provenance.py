import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from tws_model_library.inventory import Inventory
from tws_model_library.mcp_server import ReadOnlyTools
from tws_model_library.provenance import Provenance


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "models"
        self.root.mkdir()
        self.file = self.root / "sample.gguf"
        self.file.write_bytes(b"GGUF" + bytes(32))
        self.database = Path(temp.name) / "catalog.sqlite"
        with closing(Inventory(self.database)) as inv:
            root_id = inv.add_root(self.root, "Models")
            inv.scan(root_id)
            self.file_id = inv.files()[0]["id"]

    def claim(self, ledger):
        return ledger.record_claim(self.file_id, provider="huggingface", source_id="org/model",
                                   revision="commit-a", variant="q4", evidence="user-supplied URL")

    def test_unhashed_file_cannot_claim_origin(self):
        with closing(Provenance(self.database)) as ledger:
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                self.claim(ledger)

    def test_revision_difference_is_not_assumed_newer(self):
        with closing(Inventory(self.database)) as inv:
            inv.hash_file(self.file_id)
        with closing(Provenance(self.database)) as ledger:
            claim_id = self.claim(ledger)
            self.assertEqual(claim_id, self.claim(ledger))  # idempotent evidence insertion
            ledger.observe_revision(claim_id, candidate_revision="commit-b", evidence="manual upstream note")
            ledger.observe_revision(claim_id, candidate_revision="commit-a", evidence="manual upstream note")
            self.assertEqual([r["comparison"] for r in ledger.observations()],
                             ["different_revision_unordered", "same_revision"])
            self.assertEqual(ledger.claims()[0]["matches_current_inventory"], 1)
        self.assertEqual(len(ReadOnlyTools(self.database).revision_observations()), 2)

    def test_changed_file_invalidates_claim_after_rescan(self):
        with closing(Inventory(self.database)) as inv:
            inv.hash_file(self.file_id)
        with closing(Provenance(self.database)) as ledger:
            self.claim(ledger)
        self.file.write_bytes(b"GGUF" + bytes(40))
        with closing(Inventory(self.database)) as inv:
            inv.scan(inv.db.execute("SELECT id FROM roots").fetchone()[0])
        with closing(Provenance(self.database)) as ledger:
            self.assertEqual(ledger.claims()[0]["matches_current_inventory"], 0)

    def test_unknown_claim_observation_rejected(self):
        with closing(Provenance(self.database)) as ledger:
            with self.assertRaisesRegex(ValueError, "Unknown"):
                ledger.observe_revision(999, candidate_revision="v2", evidence="user supplied")


if __name__ == "__main__":
    unittest.main()
