"""Référentiels DIRECTION / NATURE — clés normalisées pour jointure."""
from __future__ import annotations

import numpy as np
import pandas as pd


def canonical_scalar(v) -> str:
    """Réduit codes RH (int, float, '4.0', ' 2 ') à une chaîne stable ('4', '2')."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return ""
    if isinstance(v, (bool, np.bool_)):
        return str(v)
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        if not np.isfinite(v):
            return ""
        x = float(v)
        if abs(x - round(x)) < 1e-9:
            return str(int(round(x)))
        return str(x).strip()
    s = str(v).strip()
    if s.lower() in ("nan", "none", "<na>", ""):
        return ""
    try:
        x = float(s.replace(",", "."))
        if np.isfinite(x) and abs(x - round(x)) < 1e-9:
            return str(int(round(x)))
    except ValueError:
        pass
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return s


def normalize_join_key(series: pd.Series) -> pd.Series:
    """Aligne codes Excel (float 1.0, espaces) sur une chaîne comparable."""
    return series.map(lambda x: canonical_scalar(x))

