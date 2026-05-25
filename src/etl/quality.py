"""Règles qualité données RH — filtrage actifs, dates, âge, cohérence."""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

import pandas as pd


def _norm_etat(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower()


def mark_inactive(df: pd.DataFrame, active_values: List[str]) -> pd.Series:
    """True = ligne à exclure (PERS_CET_9 != 0 actif dans RH.xls)."""
    if "etat" not in df.columns:
        return pd.Series(False, index=df.index)
    from src.etl.referential import normalize_join_key

    allowed = {normalize_join_key(pd.Series([v])).iloc[0] for v in active_values}
    etat = normalize_join_key(df["etat"])
    return ~etat.isin(allowed) | etat.isin(["", "nan", "none"])


def mark_invalid_dates(df: pd.DataFrame) -> pd.Series:
    """Naissance ou recrutement non parsables."""
    m = pd.Series(False, index=df.index)
    if "date_naissance" in df.columns:
        m |= df["date_naissance"].isna()
    if "date_recrutement" in df.columns:
        m |= df["date_recrutement"].isna()
    return m


def mark_invalid_age(df: pd.DataFrame, age_min: int, age_max: int) -> pd.Series:
    if "age" not in df.columns:
        return pd.Series(False, index=df.index)
    age = pd.to_numeric(df["age"], errors="coerce")
    return age.isna() | (age < age_min) | (age > age_max)


def mark_incoherent_dates(df: pd.DataFrame) -> pd.Series:
    """Recrutement antérieur ou égal à naissance."""
    if "date_naissance" not in df.columns or "date_recrutement" not in df.columns:
        return pd.Series(False, index=df.index)
    both = df["date_naissance"].notna() & df["date_recrutement"].notna()
    bad = df["date_recrutement"] <= df["date_naissance"]
    out = pd.Series(False, index=df.index)
    out.loc[both] = bad.loc[both]
    return out


def count_unknown_referential(df: pd.DataFrame, lib_col: str, code_col: str) -> int:
    if lib_col not in df.columns or code_col not in df.columns:
        return 0
    code_ok = df[code_col].astype(str).str.lower().isin(["nan", "none", ""])
    lib_missing = df[lib_col].isna() | df[lib_col].astype(str).str.lower().isin(["nan", "none"])
    return int((~code_ok & lib_missing).sum())


def apply_quality_filters(
    df: pd.DataFrame, config: Dict[str, Any]
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Applique les règles dans l'ordre ; retourne (dataset valide, lignes rejetées, stats).
    """
    rules = config.get("cleaning", {})
    active_vals = rules.get(
        "active_status_values", ["actif", "active", "en activité", "employed"]
    )
    age_min = int(rules.get("age_min", 16))
    age_max = int(rules.get("age_max", 75))

    work = df.copy()
    work["_reject_reason"] = ""

    def _tag(mask: pd.Series, reason: str) -> None:
        untagged = work["_reject_reason"] == ""
        apply = mask & untagged
        work.loc[apply, "_reject_reason"] = reason

    rows_initial = len(work)
    _tag(mark_inactive(work, active_vals), "non_actif")
    _tag(mark_invalid_dates(work), "dates_invalides")
    _tag(mark_invalid_age(work, age_min, age_max), "age_hors_plage")
    _tag(mark_incoherent_dates(work), "dates_incoherentes")

    rejected = work[work["_reject_reason"] != ""].copy()
    valid = work[work["_reject_reason"] == ""].drop(columns=["_reject_reason"])

    stats: Dict[str, Any] = {
        "rows_initial": rows_initial,
        "rows_final": len(valid),
        "rows_excluded": len(rejected),
        "inactive_excluded": int((rejected["_reject_reason"] == "non_actif").sum()),
        "invalid_dates": int((rejected["_reject_reason"] == "dates_invalides").sum()),
        "invalid_age": int((rejected["_reject_reason"] == "age_hors_plage").sum()),
        "incoherent_records": int((rejected["_reject_reason"] == "dates_incoherentes").sum()),
        "by_reason": rejected["_reject_reason"].value_counts().to_dict() if len(rejected) else {},
    }
    if len(rejected):
        rejected = rejected.rename(columns={"_reject_reason": "motif_rejet"})
    return valid, rejected, stats
