"""Export Excel multi-feuilles — chapitre EMPLOI."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import pandas as pd


def write_emploi_workbook(path: Path | str, ctx: Dict[str, Any]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    meta = pd.DataFrame(
        [
            {"Paramètre": "Date génération", "Valeur": ctx["generated_at"]},
            {"Paramètre": "Effectif", "Valeur": ctx["effectif"]},
            {"Paramètre": "Âge retraite", "Valeur": ctx["retirement_age"]},
            {"Paramètre": "Horizon projection", "Valeur": ctx["projection_horizon"]},
            {"Paramètre": "Horizon prédiction", "Valeur": ctx["prediction_horizon"]},
            {"Paramètre": "Recrutements/an", "Valeur": ctx["recruitment"]},
            {"Paramètre": "Scénario", "Valeur": ctx["scenario_code"]},
        ]
    )

    with pd.ExcelWriter(path, engine="openpyxl") as xl:
        meta.to_excel(xl, sheet_name="Synthese", index=False)
        ctx["table_indicateurs"].to_excel(xl, sheet_name="KPIs_EMPLOI", index=False)

        t_cp = ctx.get("table_cat_profil")
        if t_cp is not None and not t_cp.empty:
            t_cp.to_excel(xl, sheet_name="Cat_x_Profil")

        t_gc = ctx.get("table_genre_cat")
        if t_gc is not None and not t_gc.empty:
            t_gc.to_excel(xl, sheet_name="Genre_x_Cat")

        ctx["table_directions"].to_excel(xl, sheet_name="Directions", index=False)

        if not ctx["table_qualifications"].empty:
            ctx["table_qualifications"].to_excel(xl, sheet_name="Qualifications", index=False)
        if not ctx["table_nature"].empty:
            ctx["table_nature"].to_excel(xl, sheet_name="Nature_agent", index=False)

        ag = ctx["kpis"].get("aging", {})
        pd.DataFrame(
            [
                {"Indicateur": "> 40 ans", "%": ag.get("pct_40")},
                {"Indicateur": "> 50 ans", "%": ag.get("pct_50")},
            ]
        ).to_excel(xl, sheet_name="Vieillissement", index=False)

        if "projection_compare" in ctx:
            ctx["projection_compare"].to_excel(xl, sheet_name="Projection", index=False)

        base = ctx.get("baseline_at_risk")
        if base is not None and len(base):
            cols = [c for c in base.columns if c != "risque_baseline"][:15]
            base[cols].head(200).to_excel(xl, sheet_name="Risque_baseline", index=False)

        ml = ctx.get("ml_at_risk")
        if ml is not None and len(ml):
            ml.to_excel(xl, sheet_name="Risque_ML", index=False)

        fi = ctx.get("ml_feature_importance")
        if fi is not None and len(fi):
            fi.to_excel(xl, sheet_name="ML_Coefficients", index=False)

    return path
