"""Agrégation des données pour rapports EMPLOI (PDF / Excel)."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

import pandas as pd

from src.dashboard.labels import prepare_bilan_frame
from src.dashboard import bilan_tables
from src.kpi.calculator import KPICalculator
from src.models.projection import compare_scenarios, project_from_dataframe
from src.kpi.frame import filter_for_kpi

def build_report_context(
    df: pd.DataFrame,
    config: Dict[str, Any],
    retirement_age: int,
    projection_horizon: int,
    prediction_horizon: int,
    recruitment: int = 10,
    scenario_code: str = "constant",
    model: Optional[Any] = None,
) -> Dict[str, Any]:
    """Prépare KPIs, tableaux et projections pour export."""
    from src.models.prediction import baseline_retirement_label, build_risk_table

    df_vis = prepare_bilan_frame(df, config)
    df_kpi = filter_for_kpi(df_vis)
    cfg = {**config, "defaults": {**config.get("defaults", {}), "retirement_age": retirement_age}}
    kpis = KPICalculator(df_kpi, cfg).all_kpis()

    baseline = baseline_retirement_label(df_vis, retirement_age, prediction_horizon)
    at_risk_base = df_vis.loc[baseline == 1].copy()

    ctx: Dict[str, Any] = {
        "generated_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "retirement_age": retirement_age,
        "projection_horizon": projection_horizon,
        "prediction_horizon": prediction_horizon,
        "recruitment": recruitment,
        "scenario_code": scenario_code,
        "effectif": len(df_vis),
        "kpis": kpis,
        "table_indicateurs": bilan_tables.table_principaux_indicateurs(df_vis),
        "table_cat_profil": bilan_tables.table_categorie_x_profil(df_vis),
        "table_genre_cat": bilan_tables.table_genre_x_categorie(df_vis),
        "table_directions": bilan_tables.table_direction_top(df_vis, n=25),
        "table_qualifications": bilan_tables.table_qualification(df_vis, top=20),
        "table_nature": bilan_tables.table_nature_agent(df_vis, n=20),
        "baseline_at_risk": at_risk_base,
        "df_vis": df_vis,
    }

    scenarios = [s["code"] for s in config.get("projection", {}).get("scenarios", [])]
    if scenarios:
        ctx["projection_compare"] = compare_scenarios(
            df_vis, retirement_age, recruitment, projection_horizon, scenarios
        )
        ctx["projection_main"] = project_from_dataframe(
            df_vis, retirement_age, recruitment, projection_horizon, scenario_code
        )

    if model is not None:
        preds = model.predict(df_vis)
        ctx["ml_predictions"] = preds
        ctx["ml_metrics"] = getattr(model, "metrics", {})
        ctx["ml_at_risk"] = build_risk_table(df_vis, preds, top_n=100, risk_level="High")
        ctx["ml_feature_importance"] = pd.DataFrame(
            model.metrics.get("feature_importance", [])
        )

    return ctx
