"""ETL Cleaner - Clean and transform data"""
import logging
from typing import Dict, List, Optional, Tuple

import pandas as pd

from src.etl.quality import apply_quality_filters
from src.etl.referential import normalize_join_key

logger = logging.getLogger(__name__)


def parse_dates(series: pd.Series, formats: List[str]) -> pd.Series:
    """Parse dates with multiple formats - log failures"""
    parsed = pd.Series(pd.NaT, index=series.index)
    for fmt in formats:
        mask = parsed.isna() & series.notna()
        if mask.sum() == 0:
            break
        try:
            parsed[mask] = pd.to_datetime(series[mask], format=fmt, errors="coerce")
        except Exception as e:
            logger.debug(f"Format '{fmt}' failed: {e}")
    failed = series.notna() & parsed.isna()
    if failed.sum() > 0:
        logger.warning(f"Failed to parse {failed.sum()} dates")
    return parsed


def _parse_date_column(series: pd.Series, formats: List[str]) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(series):
        return pd.to_datetime(series, errors="coerce")
    return parse_dates(series, formats)


def calculate_age(birth_dates: pd.Series) -> pd.Series:
    today = pd.Timestamp.now()
    ages = (today - birth_dates).dt.days // 365.25
    return ages.astype("Int64")


def calculate_seniority(hire_dates: pd.Series) -> pd.Series:
    today = pd.Timestamp.now()
    return ((today - hire_dates).dt.days / 365.25).round(2)


def _merge_libelle(
    df: pd.DataFrame,
    left_key: str,
    ref: pd.DataFrame | None,
    libelle_col: str,
) -> pd.DataFrame:
    if left_key not in df.columns:
        df[libelle_col] = pd.NA
        return df
    if ref is None or ref.empty or "code" not in ref.columns or "libelle" not in ref.columns:
        df[libelle_col] = pd.NA
        return df
    tmp = ref[["code", "libelle"]].copy()
    tmp["code"] = normalize_join_key(tmp["code"])
    tmp = tmp.drop_duplicates(subset=["code"], keep="first")
    out = df.copy()
    out[left_key] = normalize_join_key(out[left_key])
    out = out.merge(tmp, left_on=left_key, right_on="code", how="left")
    out = out.drop(columns=["code"], errors="ignore")
    return out.rename(columns={"libelle": libelle_col})


def clean_personnel(
    df: pd.DataFrame,
    config: Dict,
    direction_df: pd.DataFrame | None = None,
    nature_df: pd.DataFrame | None = None,
    apply_quality: bool = True,
) -> Tuple[pd.DataFrame, Dict, Optional[pd.DataFrame]]:
    df = df.copy()
    errors: Dict = {
        "rows_initial": len(df),
        "rows_excluded": 0,
        "inactive_excluded": 0,
    }
    rejected: Optional[pd.DataFrame] = None
    date_formats = config.get("date_formats", ["%d/%m/%Y", "%Y-%m-%d"])

    if "date_naissance" in df.columns:
        df["date_naissance"] = _parse_date_column(df["date_naissance"], date_formats)
    if "date_recrutement" in df.columns:
        df["date_recrutement"] = _parse_date_column(df["date_recrutement"], date_formats)
    if "date_naissance" in df.columns:
        df["age"] = calculate_age(df["date_naissance"])
    if "date_recrutement" in df.columns:
        df["seniority"] = calculate_seniority(df["date_recrutement"])

    errors["rows_after_parse"] = len(df)
    df_work = df
    if apply_quality:
        df_work, rejected, qstats = apply_quality_filters(df, config)
        errors.update(qstats)

    df_clean = df_work.copy()
    df_clean = _merge_libelle(df_clean, "direction_code", direction_df, "direction_libelle")
    df_clean = _merge_libelle(df_clean, "nature_agent_code", nature_df, "nature_agent_libelle")
    df_clean = df_clean.rename(
        columns={"direction_code": "direction", "nature_agent_code": "nature_agent"}
    )

    etat_map = (config.get("codebooks") or {}).get("etat") or {}
    if "etat" in df_clean.columns and etat_map:
        keys = normalize_join_key(df_clean["etat"])
        df_clean["etat_libelle"] = keys.map(lambda k: etat_map.get(k))

    for col in df_clean.columns:
        if df_clean[col].dtype == "object":
            df_clean[col] = df_clean[col].astype(str)

    errors["rows_final"] = len(df_clean)
    logger.info(f"Cleaned: {len(df_clean)} rows ({errors.get('rows_excluded', 0)} excluded)")
    return df_clean, errors, rejected
