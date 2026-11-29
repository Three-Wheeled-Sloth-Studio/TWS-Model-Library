"""Loopback-only, read-only HTTP interface for the inventory foundation."""

from __future__ import annotations

import json
import re
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .inventory import Inventory
from .jobs import JobManager
from .model_sets import discover_model_sets
from .provenance import Provenance


def handler_for(database: Path | str):
    database = Path(database)

    class Handler(BaseHTTPRequestHandler):
        server_version = "TWSModelLibrary/0.0.1"

        def _json(self, status: int, value: dict | list) -> None:
            body = json.dumps(value, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path == "/api/v1/health":
                return self._json(200, {"status": "ok", "service": "tws-model-library", "read_only": True})
            try:
                with closing(Inventory(database)) as inventory:
                    if path == "/api/v1/roots":
                        return self._json(200, [dict(row) for row in inventory.db.execute(
                            "SELECT id,path,label,available FROM roots ORDER BY id")])
                    if path == "/api/v1/artifacts":
                        return self._json(200, inventory.files())
                    if path == "/api/v1/duplicates":
                        return self._json(200, inventory.duplicates())
                    if path == "/api/v1/model-sets":
                        return self._json(200, discover_model_sets(inventory))
                if path == "/api/v1/source-claims":
                    with closing(Provenance(database)) as provenance:
                        return self._json(200, provenance.claims())
                if path == "/api/v1/revision-observations":
                    with closing(Provenance(database)) as provenance:
                        return self._json(200, provenance.observations())
                match = re.fullmatch(r"/api/v1/jobs/([a-f0-9]{32})", path)
                if match:
                    with sqlite3.connect(database) as db:
                        db.row_factory = sqlite3.Row
                        row = db.execute("SELECT * FROM jobs WHERE id=?", (match.group(1),)).fetchone()
                    return self._json(200, dict(row)) if row else self._json(404, {"error": "Job not found"})
            except (OSError, ValueError) as exc:
                return self._json(500, {"error": str(exc)})
            self._json(404, {"error": "Not found"})

        def do_POST(self) -> None:
            self._json(405, {"error": "Read-only API"})

        def log_message(self, format, *args):
            pass

    return Handler


def serve(database: Path | str, *, port: int = 8767):
    """No remote bind option. No CORS, no write endpoints."""
    JobManager(database)  # Recover persisted in-flight jobs as interrupted.
    server = ThreadingHTTPServer(("127.0.0.1", port), handler_for(database))
    server.serve_forever()
