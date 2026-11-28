"""Persistent, cancellable read-only inventory jobs.

Jobs never mutate model files. Interrupted jobs are recorded explicitly; they
are not automatically replayed after a service restart.
"""

from __future__ import annotations

import sqlite3
import threading
import time
import uuid
from pathlib import Path

from .inventory import Inventory


class JobManager:
    def __init__(self, database: Path | str):
        self.database = Path(database)
        self._lock = threading.RLock()
        self._cancel: dict[str, threading.Event] = {}
        self._threads: dict[str, threading.Thread] = {}
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, root_id INTEGER NOT NULL,
                state TEXT NOT NULL, phase TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0,
                total INTEGER, current_item TEXT, error TEXT, updated_at REAL NOT NULL
            )""")
            db.execute("""UPDATE jobs SET state='interrupted',phase='stopped',
                error='Service stopped before completion' WHERE state IN ('queued','running','cancelling')""")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=30)
        db.row_factory = sqlite3.Row
        return db

    def _update(self, job_id: str, **fields) -> None:
        with self._lock, self._connect() as db:
            fields["updated_at"] = time.time()
            assignments = ",".join(f"{key}=?" for key in fields)
            db.execute(f"UPDATE jobs SET {assignments} WHERE id=?", (*fields.values(), job_id))

    def status(self, job_id: str) -> dict:
        with self._connect() as db:
            row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(job_id)
        return dict(row)

    def start(self, kind: str, root_id: int) -> str:
        if kind not in ("scan", "hash"):
            raise ValueError("Unsupported job type")
        # Avoid concurrent SQLite writers / racing scan and hash results.
        with self._lock:
            if any(thread.is_alive() for thread in self._threads.values()):
                raise RuntimeError("An inventory job is already running")
            with self._connect() as db:
                root = db.execute("SELECT id FROM roots WHERE id=?", (root_id,)).fetchone()
                if root is None:
                    raise ValueError("Unknown root")
                job_id = uuid.uuid4().hex
                db.execute("""INSERT INTO jobs(id,kind,root_id,state,phase,updated_at)
                    VALUES (?,?,?,'queued','waiting',?)""", (job_id, kind, root_id, time.time()))
            event = threading.Event()
            thread = threading.Thread(target=self._run, args=(job_id, kind, root_id, event), daemon=True)
            self._cancel[job_id] = event
            self._threads[job_id] = thread
            thread.start()
            return job_id

    def cancel(self, job_id: str) -> dict:
        with self._lock:
            if job_id in self._cancel and self._threads[job_id].is_alive():
                self._cancel[job_id].set()
                self._update(job_id, state="cancelling")
        return self.status(job_id)

    def join(self, job_id: str, timeout: float | None = None) -> None:
        thread = self._threads.get(job_id)
        if thread is not None:
            thread.join(timeout)

    def _run(self, job_id: str, kind: str, root_id: int, cancel: threading.Event) -> None:
        inventory = None
        try:
            inventory = Inventory(self.database)
            if cancel.is_set():
                self._update(job_id, state="cancelled", phase="stopped")
                return
            self._update(job_id, state="running", phase="scanning" if kind == "scan" else "hashing")
            if kind == "scan":
                # Scan reports count upon completion; progress is indeterminate during traversal.
                result = inventory.scan(root_id, cancelled=cancel.is_set)
                self._update(job_id, completed=result.discovered_files, total=result.discovered_files,
                             state="cancelled" if cancel.is_set() else "partial" if result.truncated or result.errors else "completed",
                             phase="finished", error="; ".join(result.errors) or None)
            else:
                rows = [f for f in inventory.files() if f["root_id"] == root_id and f["sha256"] is None]
                self._update(job_id, total=len(rows))
                failed = []
                done = 0
                for item in rows:
                    if cancel.is_set():
                        break
                    self._update(job_id, current_item=item["relpath"])
                    try:
                        result = inventory.hash_file(item["id"], cancelled=cancel.is_set)
                        if result is None:
                            break
                    except (OSError, ValueError) as exc:
                        failed.append(f"{item['relpath']}: {exc}")
                    done += 1
                    self._update(job_id, completed=done)
                self._update(job_id, state="cancelled" if cancel.is_set() else "partial" if failed else "completed",
                             phase="finished", current_item=None, error="; ".join(failed) or None)
        except Exception as exc:
            self._update(job_id, state="failed", phase="stopped", error=f"ERROR: {exc}")
        finally:
            if inventory is not None:
                inventory.close()
