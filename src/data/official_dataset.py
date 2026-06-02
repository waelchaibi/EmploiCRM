"""Jeu de données RH officiel unique (data/raw/RH.xls)."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from src.utils.helpers import PROJECT_ROOT


def get_official_filename(config: Dict[str, Any] | None = None) -> str:
    if config:
        return str(
            config.get("dataset", {}).get("official_filename")
            or config.get("workbook", {}).get("official_file")
            or "RH.xls"
        )
    return "RH.xls"


def get_official_dataset_path(config: Dict[str, Any] | None = None) -> Path:
    """Chemin vers le seul fichier source autorisé."""
    name = get_official_filename(config)
    return (PROJECT_ROOT / "data" / "raw" / name).resolve()


def official_dataset_exists(config: Dict[str, Any] | None = None) -> bool:
    return get_official_dataset_path(config).is_file()


def find_rh_file(config: Dict[str, Any] | None = None) -> Path | None:
    """Alias — retourne le jeu officiel ou None."""
    p = get_official_dataset_path(config)
    return p if p.is_file() else None
