"""Database access: one SQLite file per environment (COMMERCE_HQ_DB), separate from any other project.

SQLite is the development and single-worker store. The schema avoids SQLite-only features
except RETURNING (also in Postgres), so it can move to managed Postgres in Phase 7.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path

SCHEMA_VERSION = 3
SCHEMA_FILE = Path(__file__).with_name("schema.sql")
_local = threading.local()


def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def default_path() -> str:
    return os.environ.get("COMMERCE_HQ_DB", str(Path.cwd() / "data" / "commerce_hq.db"))


def connect(path: str | None = None) -> sqlite3.Connection:
    path = path or default_path()
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30, isolation_level=None, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    if path != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL")
    return conn


@contextmanager
def tx(conn: sqlite3.Connection):
    """Explicit IMMEDIATE transaction so concurrent workers never claim the same task."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")


def init(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    row = conn.execute("SELECT version FROM schema_version").fetchone()
    if row is None:
        conn.execute("INSERT INTO schema_version(version) VALUES (?)", (SCHEMA_VERSION,))
    elif row[0] < SCHEMA_VERSION:   # new tables come from CREATE IF NOT EXISTS above; new columns are added below
        conn.execute("UPDATE schema_version SET version=?", (SCHEMA_VERSION,))
    _add_columns(conn)
    from . import seed  # local import: seed depends on registry modules

    seed.seed(conn)


# Columns added after a table first shipped (CREATE TABLE IF NOT EXISTS does not add them to an existing DB).
_LATER_COLUMNS = [
    ("store_orders", "test", "INTEGER NOT NULL DEFAULT 0"),      # v3: Shopify test order (excluded from business figures)
    ("store_orders", "source_name", "TEXT"),                     # v3: sales channel the order came from (web, shop, ...)
]


def _add_columns(conn) -> None:
    for table, col, decl in _LATER_COLUMNS:
        have = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
        if col not in have:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")


def rows(conn, sql, params=()) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def one(conn, sql, params=()) -> dict | None:
    r = conn.execute(sql, params).fetchone()
    return dict(r) if r else None


def jdump(v) -> str:
    return json.dumps(v, sort_keys=True, default=str)


def jload(s, default=None):
    if s is None:
        return default
    try:
        return json.loads(s)
    except (TypeError, ValueError):
        return default


# ---- settings -------------------------------------------------------------------------------

def get_setting(conn, key, default=None):
    r = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return jload(r["value"], default) if r else default


def set_setting(conn, key, value, by: str) -> None:
    conn.execute(
        "INSERT INTO settings(key,value,updated_at,updated_by) VALUES (?,?,?,?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at, updated_by=excluded.updated_by",
        (key, jdump(value), utcnow(), by),
    )


def log_activity(conn, agent_id, action, detail="", task_id=None, level="info", simulated=False) -> None:
    conn.execute(
        "INSERT INTO activity(ts,agent_id,action,detail,task_id,level,simulated) VALUES (?,?,?,?,?,?,?)",
        (utcnow(), agent_id, action, detail[:2000] if detail else "", task_id, level, int(simulated)),
    )
