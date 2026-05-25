"""CRUD imports versionnés."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from src.db.database import connect, init_db
from src.utils.helpers import get_data_path, get_processed_dir


def save_personnel_version(
    df: pd.DataFrame,
    source_file: str,
    rows_in: int,
    rows_excluded: int,
    user_role: str | None = None,
    notes: str = "",
) -> int:
    """Enregistre un import versionné + définit comme actif."""
    init_db()
    now = datetime.now().isoformat(timespec="seconds")
    rows_out = len(df)
    with connect() as conn:
        conn.execute("UPDATE import_runs SET is_active = 0")
        cur = conn.execute(
            """
            INSERT INTO import_runs (
                created_at, source_file, user_role, rows_in, rows_out,
                rows_excluded, parquet_path, is_active, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (now, source_file, user_role, rows_in, rows_out, rows_excluded, "", notes),
        )
        conn.commit()
        run_id = int(cur.lastrowid)
    path = parquet_path_for_run(run_id)
    df.to_parquet(path, index=False)
    with connect() as conn:
        conn.execute(
            "UPDATE import_runs SET parquet_path = ? WHERE id = ?",
            (str(path.resolve()), run_id),
        )
        conn.commit()
    _sync_default_parquet(path)
    return run_id


def register_import(
    source_file: str,
    rows_in: int,
    rows_out: int,
    rows_excluded: int,
    parquet_path: Path | str,
    user_role: str | None = None,
    notes: str = "",
    set_as_active: bool = True,
) -> int:
    """Enregistre un import si le parquet existe déjà."""
    init_db()
    path = str(Path(parquet_path).resolve())
    now = datetime.now().isoformat(timespec="seconds")
    with connect() as conn:
        if set_as_active:
            conn.execute("UPDATE import_runs SET is_active = 0")
        cur = conn.execute(
            """
            INSERT INTO import_runs (
                created_at, source_file, user_role, rows_in, rows_out,
                rows_excluded, parquet_path, is_active, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now,
                source_file,
                user_role,
                rows_in,
                rows_out,
                rows_excluded,
                path,
                1 if set_as_active else 0,
                notes,
            ),
        )
        conn.commit()
        run_id = int(cur.lastrowid)
    if set_as_active:
        _sync_default_parquet(Path(path))
    return run_id


def set_active_run(run_id: int) -> None:
    with connect() as conn:
        conn.execute("UPDATE import_runs SET is_active = 0")
        conn.execute(
            "UPDATE import_runs SET is_active = 1 WHERE id = ?", (run_id,)
        )
        conn.commit()
    row = get_run(run_id)
    if row:
        _sync_default_parquet(Path(row["parquet_path"]))


def get_active_run() -> Optional[Dict[str, Any]]:
    with connect() as conn:
        cur = conn.execute(
            "SELECT * FROM import_runs WHERE is_active = 1 ORDER BY id DESC LIMIT 1"
        )
        row = cur.fetchone()
    return dict(row) if row else None


def get_run(run_id: int) -> Optional[Dict[str, Any]]:
    with connect() as conn:
        cur = conn.execute("SELECT * FROM import_runs WHERE id = ?", (run_id,))
        row = cur.fetchone()
    return dict(row) if row else None


def list_runs(limit: int = 20) -> List[Dict[str, Any]]:
    with connect() as conn:
        cur = conn.execute(
            "SELECT * FROM import_runs ORDER BY id DESC LIMIT ?", (limit,)
        )
        return [dict(r) for r in cur.fetchall()]


def compare_runs(run_id_a: int, run_id_b: int) -> Dict[str, Any]:
    """Compare deux imports (effectif, âge moyen)."""
    ra, rb = get_run(run_id_a), get_run(run_id_b)
    if not ra or not rb:
        return {}
    pa, pb = Path(ra["parquet_path"]), Path(rb["parquet_path"])
    if not pa.exists() or not pb.exists():
        return {"error": "Fichier parquet manquant"}
    dfa = pd.read_parquet(pa)
    dfb = pd.read_parquet(pb)
    age_a = pd.to_numeric(dfa.get("age"), errors="coerce").mean()
    age_b = pd.to_numeric(dfb.get("age"), errors="coerce").mean()
    return {
        "run_a": run_id_a,
        "run_b": run_id_b,
        "file_a": ra["source_file"],
        "file_b": rb["source_file"],
        "effectif_a": len(dfa),
        "effectif_b": len(dfb),
        "delta_effectif": len(dfb) - len(dfa),
        "age_moyen_a": round(float(age_a), 2) if pd.notna(age_a) else None,
        "age_moyen_b": round(float(age_b), 2) if pd.notna(age_b) else None,
    }


def parquet_path_for_run(run_id: int) -> Path:
    return get_processed_dir() / f"personnel_clean_{run_id}.parquet"


def _sync_default_parquet(source: Path) -> None:
    """Copie vers personnel_clean.parquet (compat pages legacy)."""
    import shutil

    dest = get_data_path("personnel_clean.parquet", is_raw=False)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if source.exists():
        shutil.copy2(source, dest)
