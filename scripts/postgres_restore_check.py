"""Verify PostgreSQL backup, intentional record deletion, and restore (1 -> 0 -> 1)."""

import os
from pathlib import Path
import subprocess
import sys
import uuid

from dotenv import dotenv_values
from sqlalchemy import create_engine, text


def main():
    url = os.environ.get("DATABASE_URL") or dotenv_values(".env").get("DATABASE_URL")
    if not url or not url.startswith("postgresql"):
        raise SystemExit("Set PostgreSQL DATABASE_URL before running postgres_restore_check.py")
    marker = "BKP-" + uuid.uuid4().hex[:8]
    backup_file = Path("artifacts/pg-restore-check.dump")
    backup_file.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(url, pool_pre_ping=True)
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO groups (code, faculty, admission_year) VALUES (:code, 'FIT', 2024)"),
            {"code": marker},
        )
        before = conn.execute(text("SELECT count(*) FROM groups WHERE code=:code"), {"code": marker}).scalar()
    print(f"Before backup count={before} (code={marker})", flush=True)
    subprocess.run([sys.executable, "scripts/database.py", "backup", str(backup_file)], check=True)
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM groups WHERE code=:code"), {"code": marker})
        after_del = conn.execute(
            text("SELECT count(*) FROM groups WHERE code=:code"), {"code": marker}
        ).scalar()
    print(f"After intentional delete count={after_del}", flush=True)
    engine.dispose()
    subprocess.run([sys.executable, "scripts/database.py", "restore", str(backup_file)], check=True)
    engine = create_engine(url, pool_pre_ping=True)
    with engine.begin() as conn:
        after_restore = conn.execute(
            text("SELECT count(*) FROM groups WHERE code=:code"), {"code": marker}
        ).scalar()
    print(f"After restore count={after_restore}", flush=True)
    if (before, after_del, after_restore) != (1, 0, 1):
        raise SystemExit(f"Unexpected restore sequence: {(before, after_del, after_restore)}")
    print("PASS: PostgreSQL backup/delete/restore verified (1 -> 0 -> 1)", flush=True)


if __name__ == "__main__":
    main()
