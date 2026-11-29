"""Optional read-only MCP interface. Install with: pip install .[mcp]

The MCP host launches this module over stdio. Never print to stdout.
"""

from __future__ import annotations

import os
from contextlib import closing
from pathlib import Path

from .inventory import Inventory
from .model_sets import discover_model_sets
from .provenance import Provenance


def database_path() -> Path:
    return Path(os.environ.get("TWS_MODEL_LIBRARY_DB", str(Path.home() / ".tws-model-library" / "inventory.sqlite")))


class ReadOnlyTools:
    def __init__(self, database: Path | str):
        self.database = Path(database)

    def status(self) -> dict:
        return {"service": "tws-model-library", "read_only": True}

    def roots(self) -> list[dict]:
        with closing(Inventory(self.database)) as inv:
            return [dict(row) for row in inv.db.execute("SELECT id,path,label,available FROM roots ORDER BY id")]

    def artifacts(self) -> list[dict]:
        with closing(Inventory(self.database)) as inv:
            return inv.files()

    def duplicate_files(self) -> list[list[dict]]:
        with closing(Inventory(self.database)) as inv:
            return inv.duplicates()

    def model_sets(self) -> list[dict]:
        with closing(Inventory(self.database)) as inv:
            return discover_model_sets(inv)

    def source_claims(self) -> list[dict]:
        with closing(Provenance(self.database)) as ledger:
            return ledger.claims()

    def revision_observations(self) -> list[dict]:
        with closing(Provenance(self.database)) as ledger:
            return ledger.observations()


def create_server(database: Path | str):
    from mcp.server.fastmcp import FastMCP  # Optional SDK dependency.

    backend = ReadOnlyTools(database)
    server = FastMCP("TWS Model Library")
    server.tool()(backend.status)
    server.tool()(backend.roots)
    server.tool()(backend.artifacts)
    server.tool()(backend.duplicate_files)
    server.tool()(backend.model_sets)
    server.tool()(backend.source_claims)
    server.tool()(backend.revision_observations)
    return server


if __name__ == "__main__":
    create_server(database_path()).run(transport="stdio")
