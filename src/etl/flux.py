"""ETL flux RH — ABSENCE, CONGE, agrégation mensuelle."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import pandas as pd

from src.etl.loader import load_excel, rename_columns
from src.etl.referential import normalize_join_key

logger = logging.getLogger(__name__)


def _rename_flux(df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
    out, _ = rename_columns(df, mapping)
    return out


def _parse_month(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce").dt.to_period("M")


def clean_flux_events(
    df: pd.DataFrame,
    date_col: str = "date_debut",
    days_col: str = "nb_jours",
    matricule_col: str = "matricule",
) -> pd.DataFrame:
    """Nettoie une table d'événements (absence ou congé)."""
    work = df.copy()
    if date_col not in work.columns:
        raise ValueError(f"Colonne date manquante: {date_col}")
    work["mois"] = _parse_month(work[date_col])
    work = work[work["mois"].notna()]
    if days_col in work.columns:
        work["nb_jours"] = pd.to_numeric(work[days_col], errors="coerce").fillna(1.0)
    else:
        work["nb_jours"] = 1.0
    if matricule_col in work.columns:
        work["matricule"] = normalize_join_key(work[matricule_col])
    return work


def aggregate_monthly(
    events: pd.DataFrame,
    group_cols: Optional[list] = None,
) -> pd.DataFrame:
    """Agrège par mois : nb événements, somme jours, agents distincts."""
    gcols = ["mois"] + (group_cols or [])
    agg = (
        events.groupby(gcols, observed=True)
        .agg(
            nb_evenements=("nb_jours", "count"),
            total_jours=("nb_jours", "sum"),
            agents_distincts=("matricule", "nunique"),
        )
        .reset_index()
    )
    agg["mois_str"] = agg["mois"].astype(str)
    return agg.sort_values("mois")


def aggregate_global_monthly(events: pd.DataFrame) -> pd.DataFrame:
    return aggregate_monthly(events, group_cols=None)


def top_agents_by_days(
    events: pd.DataFrame, n: int = 20, months: Optional[int] = None
) -> pd.DataFrame:
    """Classement agents sur la période (ou derniers N mois)."""
    work = events.copy()
    if months and "mois" in work.columns:
        last = work["mois"].max()
        cutoff = last - months
        work = work[work["mois"] > cutoff]
    if work.empty or "matricule" not in work.columns:
        return pd.DataFrame()
    t = (
        work.groupby("matricule", observed=True)
        .agg(nb_evenements=("nb_jours", "count"), total_jours=("nb_jours", "sum"))
        .reset_index()
        .sort_values("total_jours", ascending=False)
        .head(n)
    )
    return t


def merge_nat_abs_libelle(
    monthly: pd.DataFrame, nat_abs_df: Optional[pd.DataFrame]
) -> pd.DataFrame:
    if nat_abs_df is None or nat_abs_df.empty or "nature_code" not in monthly.columns:
        return monthly
    if "code" not in nat_abs_df.columns or "libelle" not in nat_abs_df.columns:
        return monthly
    ref = nat_abs_df[["code", "libelle"]].copy()
    ref["code"] = normalize_join_key(ref["code"])
    out = monthly.copy()
    out["nature_code"] = normalize_join_key(out["nature_code"])
    out = out.merge(ref, left_on="nature_code", right_on="code", how="left")
    return out.drop(columns=["code"], errors="ignore")


def run_flux_etl(
    filepath: str | Path,
    config: Dict[str, Any],
) -> Dict[str, Any]:
    """Charge ABSENCE + CONGE (+ NAT_ABS) et produit agrégats mensuels."""
    sheets = load_excel(str(filepath))
    wb = config.get("workbook", {}).get("sheets", {})
    schema = config.get("schema", {})

    result: Dict[str, Any] = {
        "success": False,
        "errors": [],
        "stats": {},
    }

    abs_sheet = wb.get("absence", "ABSENCE")
    cong_sheet = wb.get("conge", "CONGE")
    nat_sheet = wb.get("nat_abs", "NAT_ABS")

    if abs_sheet not in sheets:
        result["errors"].append(f"Feuille {abs_sheet} absente")
        return result
    if cong_sheet not in sheets:
        result["errors"].append(f"Feuille {cong_sheet} absente")
        return result

    abs_map = schema.get("absence_columns", {})
    cong_map = schema.get("conge_columns", {})
    nat_map = schema.get("nat_abs_columns", {"code": "CODE_ABS", "libelle": "LIBELLE_ABS"})

    abs_raw = _rename_flux(sheets[abs_sheet], abs_map)
    cong_raw = _rename_flux(sheets[cong_sheet], cong_map)

    abs_events = clean_flux_events(abs_raw)
    cong_events = clean_flux_events(cong_raw)

    abs_global = aggregate_global_monthly(abs_events)
    cong_global = aggregate_global_monthly(cong_events)

    abs_by_nat = aggregate_monthly(abs_events, ["nature_code"])
    cong_by_nat = aggregate_monthly(cong_events, ["nature_code"])

    nat_df = None
    if nat_sheet in sheets:
        nat_df, _ = rename_columns(sheets[nat_sheet], nat_map)
        nat_df = nat_df.rename(columns={"code": "code", "libelle": "libelle"})
        abs_by_nat = merge_nat_abs_libelle(abs_by_nat, nat_df)

    result["absence_events"] = abs_events
    result["conge_events"] = cong_events
    result["absence_monthly"] = abs_global
    result["conge_monthly"] = cong_global
    result["absence_monthly_nature"] = abs_by_nat
    result["conge_monthly_nature"] = cong_by_nat
    result["absence_top_agents"] = top_agents_by_days(abs_events, n=30)
    result["conge_top_agents"] = top_agents_by_days(cong_events, n=30)
    result["stats"] = {
        "absence_rows": len(abs_events),
        "conge_rows": len(cong_events),
        "absence_months": len(abs_global),
        "conge_months": len(cong_global),
        "period_absence": (
            f"{abs_global['mois_str'].iloc[0]} - {abs_global['mois_str'].iloc[-1]}"
            if len(abs_global) else "—"
        ),
        "period_conge": (
            f"{cong_global['mois_str'].iloc[0]} - {cong_global['mois_str'].iloc[-1]}"
            if len(cong_global) else "—"
        ),
    }
    result["success"] = True
    return result


def save_flux_parquet(etl_result: Dict[str, Any], processed_dir: Path) -> None:
    processed_dir.mkdir(parents=True, exist_ok=True)
    mapping = {
        "absence_monthly": "flux_absence_monthly.parquet",
        "conge_monthly": "flux_conge_monthly.parquet",
        "absence_monthly_nature": "flux_absence_by_nature.parquet",
        "conge_monthly_nature": "flux_conge_by_nature.parquet",
        "absence_events": "flux_absence_events.parquet",
        "conge_events": "flux_conge_events.parquet",
    }
    for key, fname in mapping.items():
        df = etl_result.get(key)
        if df is not None and len(df):
            path = processed_dir / fname
            df.to_parquet(path, index=False)
            logger.info("Saved %s", path)
