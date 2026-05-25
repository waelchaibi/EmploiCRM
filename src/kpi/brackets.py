"""Tranches d'âge / ancienneté depuis config."""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

import pandas as pd


def distribution_in_brackets(
    series: pd.Series, brackets: List[List]
) -> Dict[str, int]:
    """brackets: [[min, max, label], ...]"""
    s = pd.to_numeric(series, errors="coerce").dropna()
    if s.empty:
        return {}
    out: Dict[str, int] = {}
    for row in brackets:
        lo, hi, label = row[0], row[1], row[2]
        n = int(((s >= lo) & (s < hi)).sum())
        out[str(label)] = n
    return out
