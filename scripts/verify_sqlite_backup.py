"""Read-only integrity check and row count on a backup artifact."""
import sqlite3
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.verify_sqlite_backup PATH")
    p = Path(sys.argv[1]).resolve(strict=True)
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    try:
        result = con.execute("PRAGMA integrity_check").fetchone()[0]
        count = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if result != "ok":
            raise SystemExit("INVALID BACKUP: " + result)
        print(f"VALID BACKUP: integrity={result}; tasks={count}; file={p}")
    finally:
        con.close()


if __name__ == "__main__":
    main()
