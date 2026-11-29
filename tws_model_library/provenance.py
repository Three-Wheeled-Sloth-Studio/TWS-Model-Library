"""Local evidence ledger for model identity and upstream revision observations.

Evidence is never inferred from filenames. Recording metadata changes only SQLite.
External sources are not contacted by this module.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .inventory import Inventory


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


class Provenance:
    def __init__(self, database: Path | str):
        self.database = Path(database)
        # Ensure the baseline schema exists before adding our ledger.
        with closing(Inventory(database)):
            pass
        self.db = sqlite3.connect(database)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS source_claims (
                id INTEGER PRIMARY KEY,
                file_id INTEGER NOT NULL REFERENCES files(id),
                file_sha256 TEXT NOT NULL,
                provider TEXT NOT NULL,
                source_id TEXT NOT NULL,
                revision TEXT NOT NULL,
                variant TEXT NOT NULL,
                evidence TEXT NOT NULL,
                recorded_at TEXT NOT NULL,
                UNIQUE(file_id, file_sha256, provider, source_id, revision, variant)
            );
            CREATE TABLE IF NOT EXISTS revision_observations (
                id INTEGER PRIMARY KEY,
                claim_id INTEGER NOT NULL REFERENCES source_claims(id),
                candidate_revision TEXT NOT NULL,
                evidence TEXT NOT NULL,
                checked_at TEXT NOT NULL
            );
        """)
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def record_claim(self, file_id: int, *, provider: str, source_id: str,
                     revision: str, variant: str, evidence: str) -> int:
        """Record an asserted origin only for a scanned, hashed file."""
        fields = (provider, source_id, revision, variant, evidence)
        if not all(isinstance(v, str) and v.strip() and len(v) <= 1024 for v in fields):
            raise ValueError("Source claim fields must be nonempty strings under 1025 characters")
        row = self.db.execute("""SELECT f.sha256 FROM files f JOIN roots r ON r.id=f.root_id
            WHERE f.id=? AND f.seen=1 AND r.available=1""", (file_id,)).fetchone()
        if row is None or row["sha256"] is None:
            raise ValueError("File must be active and SHA-256 verified before recording an origin")
        with self.db:
            self.db.execute("""INSERT OR IGNORE INTO source_claims
                (file_id,file_sha256,provider,source_id,revision,variant,evidence,recorded_at)
                VALUES (?,?,?,?,?,?,?,?)""",
                (file_id, row["sha256"], *fields, _timestamp()))
        return int(self.db.execute("""SELECT id FROM source_claims WHERE
            file_id=? AND file_sha256=? AND provider=? AND source_id=? AND revision=? AND variant=?""",
            (file_id, row["sha256"], provider, source_id, revision, variant)).fetchone()[0])

    def observe_revision(self, claim_id: int, *, candidate_revision: str, evidence: str) -> int:
        """Record an observed revision; differences do not imply a newer release."""
        if not all(isinstance(v, str) and v.strip() and len(v) <= 1024
                   for v in (candidate_revision, evidence)):
            raise ValueError("Observation fields must be nonempty strings under 1025 characters")
        claim = self.db.execute("SELECT id FROM source_claims WHERE id=?", (claim_id,)).fetchone()
        if claim is None:
            raise ValueError("Unknown source claim")
        with self.db:
            cursor = self.db.execute("""INSERT INTO revision_observations
                (claim_id,candidate_revision,evidence,checked_at) VALUES (?,?,?,?)""",
                (claim_id, candidate_revision, evidence, _timestamp()))
        return int(cursor.lastrowid)

    def claims(self) -> list[dict]:
        return [dict(row) for row in self.db.execute("""SELECT c.*,
            CASE WHEN f.sha256=c.file_sha256 AND f.seen=1 AND r.available=1
                 THEN 1 ELSE 0 END AS matches_current_inventory
            FROM source_claims c JOIN files f ON f.id=c.file_id
            JOIN roots r ON r.id=f.root_id ORDER BY c.id""")]

    def observations(self) -> list[dict]:
        return [dict(row) for row in self.db.execute("""SELECT o.*,
            CASE WHEN o.candidate_revision=c.revision THEN 'same_revision'
                 ELSE 'different_revision_unordered' END AS comparison,
            CASE WHEN f.sha256=c.file_sha256 AND f.seen=1 AND r.available=1
                 THEN 1 ELSE 0 END AS source_claim_matches_inventory
            FROM revision_observations o JOIN source_claims c ON c.id=o.claim_id
            JOIN files f ON f.id=c.file_id JOIN roots r ON r.id=f.root_id
            ORDER BY o.id""")]
