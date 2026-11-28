"""Developer entry point; guided desktop setup is a later milestone."""

import argparse
import os
from pathlib import Path

from .inventory import Inventory
from .jobs import JobManager
from .server import serve


def default_database() -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_DATA_HOME")
    if not base:
        base = str(Path.home() / ".local" / "share")
    return Path(base) / "TWS-Model-Library" / "inventory.sqlite"


def main() -> None:
    parser = argparse.ArgumentParser(description="TWS Model Library developer interface")
    parser.add_argument("--db", type=Path, default=default_database())
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("serve", help="Start loopback read-only API")
    register = sub.add_parser("register", help="Register an explicit existing library directory")
    register.add_argument("path", type=Path)
    register.add_argument("--label", default="Model Library")
    scan = sub.add_parser("scan", help="Start read-only inventory scan")
    scan.add_argument("root_id", type=int)
    hashing = sub.add_parser("hash", help="Start background hashing")
    hashing.add_argument("root_id", type=int)
    args = parser.parse_args()
    if args.command == "serve":
        serve(args.db)
        return
    inventory = Inventory(args.db)
    try:
        if args.command == "register":
            print("Registered root:", inventory.add_root(args.path, args.label))
        else:
            manager = JobManager(args.db)
            job_id = manager.start(args.command, args.root_id)
            print("Job:", job_id)
            manager.join(job_id)
            print(manager.status(job_id))
    finally:
        inventory.close()


if __name__ == "__main__":
    main()
