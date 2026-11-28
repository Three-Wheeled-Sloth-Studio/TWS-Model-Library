"""Bounded, non-executing model-file inventory backed by SQLite.

No downloads, deserialization, configuration edits, or file deletions occur here.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
import struct
from dataclasses import dataclass
from pathlib import Path

EXTENSIONS = {".safetensors", ".gguf", ".onnx", ".ckpt", ".pt", ".pth", ".bin"}


@dataclass(frozen=True)
class ScanResult:
    root_id: int
    visited_directories: int
    discovered_files: int
    truncated: bool
    errors: tuple[str, ...]


def inspect_header(path: Path) -> str:
    """Return only a conservative file-format verdict; never load a model."""
    try:
        size = path.stat().st_size
        with path.open("rb") as stream:
            header = stream.read(8)
            if path.suffix.lower() == ".gguf":
                return "gguf-header" if header[:4] == b"GGUF" and size >= 24 else "invalid-header"
            if path.suffix.lower() == ".safetensors":
                if len(header) != 8:
                    return "invalid-header"
                length = struct.unpack("<Q", header)[0]
                if not (2 <= length <= min(size - 8, 64 * 1024 * 1024)):
                    return "invalid-header"
                return "safetensors-header" if stream.read(1) == b"{" else "invalid-header"
            return "unverified-container"
    except OSError:
        return "unreadable"


class Inventory:
    def __init__(self, database: Path | str):
        self.database = Path(database)
        self.database.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.database)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS roots (
                id INTEGER PRIMARY KEY, path TEXT NOT NULL UNIQUE,
                label TEXT NOT NULL, available INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY, root_id INTEGER NOT NULL REFERENCES roots(id),
                relpath TEXT NOT NULL, size INTEGER NOT NULL, mtime_ns INTEGER NOT NULL,
                dev INTEGER NOT NULL, inode INTEGER NOT NULL, format TEXT NOT NULL,
                sha256 TEXT, seen INTEGER NOT NULL DEFAULT 1,
                UNIQUE(root_id, relpath)
            );
            CREATE INDEX IF NOT EXISTS files_hash_idx ON files(sha256);
        """)
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def add_root(self, path: Path | str, label: str) -> int:
        candidate = Path(path).expanduser().resolve(strict=True)
        if not candidate.is_dir() or candidate == Path(candidate.anchor):
            raise ValueError("ERROR: Select a dedicated existing directory, not a drive root.")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO roots(path,label) VALUES (?,?)", (str(candidate), label))
            self.db.execute("UPDATE roots SET available=1 WHERE path=?", (str(candidate),))
        return int(self.db.execute("SELECT id FROM roots WHERE path=?", (str(candidate),)).fetchone()[0])

    def scan(self, root_id: int, *, max_dirs: int = 4000, max_depth: int = 8,
             cancelled=lambda: False) -> ScanResult:
        if max_dirs < 1 or max_depth < 0:
            raise ValueError("Invalid scan bounds")
        root_row = self.db.execute("SELECT path FROM roots WHERE id=?", (root_id,)).fetchone()
        if root_row is None:
            raise ValueError("Unknown root")
        root = Path(root_row[0])
        if not root.is_dir():
            self.db.execute("UPDATE roots SET available=0 WHERE id=?", (root_id,))
            self.db.commit()
            return ScanResult(root_id, 0, 0, False, ("Root unavailable; existing inventory preserved",))
        pending = [(root, 0)]
        visited = found = 0
        overflow = False
        errors: list[str] = []
        # A bounded scan marks only visited files as seen; if truncated, retain old rows.
        records = []
        while pending and visited < max_dirs and not cancelled():
            folder, depth = pending.pop(0)
            visited += 1
            try:
                entries = sorted(folder.iterdir(), key=lambda p: p.name.lower())
            except OSError as exc:
                errors.append(f"Cannot list {folder}: {exc.__class__.__name__}")
                continue
            for item in entries:
                if cancelled():
                    break
                if item.is_symlink():
                    continue
                try:
                    if item.is_dir():
                        if depth < max_depth:
                            if len(pending) < max_dirs:
                                pending.append((item, depth + 1))
                            else:
                                overflow = True
                    elif item.is_file() and item.suffix.lower() in EXTENSIONS:
                        stat = item.stat()
                        records.append((root_id, str(item.relative_to(root)), stat.st_size,
                                        stat.st_mtime_ns, stat.st_dev, stat.st_ino, inspect_header(item)))
                        found += 1
                except OSError as exc:
                    errors.append(f"Cannot inspect {item}: {exc.__class__.__name__}")
        truncated = bool(pending) or overflow or cancelled()
        complete = not truncated and not errors
        with self.db:
            if complete:
                self.db.execute("UPDATE files SET seen=0 WHERE root_id=?", (root_id,))
            for record in records:
                self.db.execute("""
                    INSERT INTO files(root_id,relpath,size,mtime_ns,dev,inode,format,seen)
                    VALUES (?,?,?,?,?,?,?,1)
                    ON CONFLICT(root_id,relpath) DO UPDATE SET
                        size=excluded.size,mtime_ns=excluded.mtime_ns,
                        dev=excluded.dev,inode=excluded.inode,format=excluded.format,seen=1,
                        sha256=CASE WHEN files.size=excluded.size AND files.mtime_ns=excluded.mtime_ns
                            AND files.dev=excluded.dev AND files.inode=excluded.inode
                            THEN files.sha256 ELSE NULL END
                """, record)
            self.db.execute("UPDATE roots SET available=1 WHERE id=?", (root_id,))
        return ScanResult(root_id, visited, found, truncated, tuple(errors))

    def hash_file(self, file_id: int, *, cancelled=lambda: False) -> str | None:
        row = self.db.execute("""SELECT f.*,r.path AS root FROM files f JOIN roots r ON r.id=f.root_id
                                 WHERE f.id=? AND f.seen=1""", (file_id,)).fetchone()
        if row is None:
            raise ValueError("Unknown or stale file")
        root = Path(row["root"])
        file = root / row["relpath"]
        if file.is_symlink() or not file.resolve().is_relative_to(root.resolve()):
            raise ValueError("File escaped registered root")
        before = file.stat()
        if (before.st_size, before.st_mtime_ns, before.st_dev, before.st_ino) != (
            row["size"], row["mtime_ns"], row["dev"], row["inode"]
        ):
            raise ValueError("File changed since scan; rescan required")
        digest = hashlib.sha256()
        with file.open("rb") as source:
            while block := source.read(1024 * 1024):
                if cancelled():
                    return None
                digest.update(block)
        after = file.stat()
        if (after.st_size, after.st_mtime_ns, after.st_dev, after.st_ino) != (
            before.st_size, before.st_mtime_ns, before.st_dev, before.st_ino
        ):
            raise ValueError("File changed during hashing; result discarded")
        result = digest.hexdigest()
        with self.db:
            self.db.execute("UPDATE files SET sha256=? WHERE id=?", (result, file_id))
        return result

    def files(self) -> list[dict]:
        return [dict(row) for row in self.db.execute("""SELECT f.*,r.path AS root FROM files f
            JOIN roots r ON r.id=f.root_id WHERE f.seen=1 AND r.available=1 ORDER BY f.id""")]

    def duplicates(self) -> list[list[dict]]:
        """Only hashed distinct physical files count as reclaimable duplicates."""
        groups: dict[tuple[str, int], list[dict]] = {}
        for record in self.files():
            if record["sha256"]:
                groups.setdefault((record["sha256"], record["size"]), []).append(record)
        return [items for items in groups.values()
                if len({(item["dev"], item["inode"]) for item in items}) > 1]
