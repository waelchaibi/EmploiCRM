"""SQLite locale — historique imports."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from src.utils.helpers import PROJECT_ROOT

DB_PATH = PROJECT_ROOT / "data" / "emploi.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS import_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    source_file TEXT NOT NULL,
    user_role TEXT,
    rows_in INTEGER,
    rows_out INTEGER,
    rows_excluded INTEGER,
    parquet_path TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 0,
    notes TEXT
);
CREATE INDEX IF NOT EXISTS idx_import_runs_active ON import_runs(is_active);
"""


def init_db() -> Path:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(_SCHEMA)
    return DB_PATH


def connect() -> sqlite3.Connection:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
