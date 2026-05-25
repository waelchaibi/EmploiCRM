"""Chargement du dataset analytique actif (SQLite)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.db.imports_repo import get_active_run
from src.utils.helpers import get_data_path


def _migrate_legacy_if_needed() -> None:
    """Enregistre personnel_clean.parquet existant comme premier import."""
    from src.db.imports_repo import get_active_run, save_personnel_version

    if get_active_run():
        return
    fallback = get_data_path("personnel_clean.parquet", is_raw=False)
    if fallback.exists():
        df = pd.read_parquet(fallback)
        save_personnel_version(
            df,
            "personnel_clean.parquet (existant)",
            len(df),
            0,
            user_role=None,
            notes="Migration automatique",
        )


def get_active_personnel_path() -> Path:
    _migrate_legacy_if_needed()
    run = get_active_run()
    if run:
        p = Path(run["parquet_path"])
        if p.exists():
            return p
    fallback = get_data_path("personnel_clean.parquet", is_raw=False)
    return fallback


def load_active_personnel() -> pd.DataFrame:
    path = get_active_personnel_path()
    if not path.exists():
        raise FileNotFoundError(
            "Aucun dataset actif. Lancez un import (profil Admin ou Analyste)."
        )
    return pd.read_parquet(path)
