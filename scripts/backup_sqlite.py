"""Consistent online SQLite backup, never raw cp of a busy WAL DB."""
from datetime import datetime, timezone
from pathlib import Path
import os
import sqlite3
import sys
from contextlib import closing

from db import database_url


def main():
    uri = database_url()
    if not uri.startswith("sqlite:////"):
        raise SystemExit("Backup SQLite hanya berlaku pada jalur SQLite lokal.")
    source = Path(uri.removeprefix("sqlite:///"))
    if not source.exists():
        raise SystemExit("Database belum ada; jalankan init terlebih dahulu.")
    dest_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "/var/backups/cc-m03")
    dest_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    dest = dest_dir / ("m05-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".sqlite3")
    with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(dest)) as target:
        src.backup(target, pages=100)
        status = target.execute("PRAGMA integrity_check").fetchone()[0]
    os.chmod(dest, 0o600)
    if status != "ok":
        dest.unlink(missing_ok=True)
        raise SystemExit("Backup corrupt: " + status)
    print(f"Backup OK: {dest}")


if __name__ == "__main__":
    main()
