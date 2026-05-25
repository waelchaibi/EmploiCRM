"""Export PDF — Chapitre I. EMPLOI (matplotlib PdfPages)."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

from src.dashboard import bilan_charts


def _page_cover(pdf: PdfPages, ctx: Dict[str, Any]) -> None:
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.5, 0.72, "CHAPITRE I — EMPLOI", ha="center", fontsize=22, fontweight="bold")
    fig.text(0.5, 0.62, "Bilan social & indicateurs RH", ha="center", fontsize=14)
    fig.text(0.5, 0.52, f"Généré le {ctx['generated_at']}", ha="center", fontsize=11)
    lines = [
        f"Effectif analysé : {ctx['effectif']}",
        f"Âge retraite : {ctx['retirement_age']} ans",
        f"Horizon projection : {ctx['projection_horizon']} ans",
        f"Horizon prédiction : {ctx['prediction_horizon']} ans",
    ]
    for i, line in enumerate(lines):
        fig.text(0.5, 0.42 - i * 0.04, line, ha="center", fontsize=10)
    fig.axis("off")
    pdf.savefig(fig)
    plt.close(fig)


def _page_kpi_text(pdf: PdfPages, ctx: Dict[str, Any]) -> None:
    fig, ax = plt.subplots(figsize=(8.27, 11.69))
    ax.axis("off")
    ax.set_title("Principaux indicateurs", fontsize=14, fontweight="bold", pad=20)
    tbl = ctx["table_indicateurs"]
    if tbl.empty:
        ax.text(0.1, 0.5, "Aucune donnée", fontsize=12)
    else:
        table = ax.table(
            cellText=tbl.values,
            colLabels=tbl.columns,
            loc="center",
            cellLoc="left",
        )
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 1.4)
    kpis = ctx["kpis"]
    risk = kpis.get("risk_5y", {})
    footer = (
        f"À risque retraite (5 ans) : {risk.get('count', 0)} "
        f"({risk.get('percentage', 0)}%)"
    )
    fig.text(0.1, 0.08, footer, fontsize=10)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _page_figure(pdf: PdfPages, fig: plt.Figure) -> None:
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _page_table(pdf: PdfPages, df: pd.DataFrame, title: str, max_rows: int = 18) -> None:
    if df is None or df.empty:
        return
    fig, ax = plt.subplots(figsize=(8.27, 11.69))
    ax.axis("off")
    ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
    show = df.head(max_rows)
    table = ax.table(
        cellText=show.values,
        colLabels=show.columns,
        loc="center",
        cellLoc="left",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.2)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def write_emploi_pdf(path: Path | str, ctx: Dict[str, Any]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df_vis = ctx["df_vis"]

    with PdfPages(path) as pdf:
        _page_cover(pdf, ctx)
        _page_kpi_text(pdf, ctx)

        fig_d = bilan_charts.fig_effectif_par_categorie(df_vis)
        _page_figure(pdf, fig_d)

        fig_p = bilan_charts.fig_age_pyramid(df_vis)
        _page_figure(pdf, fig_p)

        fig_g = bilan_charts.fig_genre_categorie_profil(df_vis)
        _page_figure(pdf, fig_g)

        _page_table(pdf, ctx["table_directions"], "Effectifs par direction (extrait)")

        if "projection_compare" in ctx:
            _page_table(pdf, ctx["projection_compare"], "Projection — scénarios")

        base = ctx.get("baseline_at_risk")
        if base is not None and len(base):
            cols = [
                c
                for c in ("matricule", "age", "cat_emp", "direction_libelle", "direction")
                if c in base.columns
            ]
            if cols:
                _page_table(
                    pdf,
                    base[cols].head(20),
                    f"Agents à risque baseline (top 20 / {len(base)})",
                )

        ml = ctx.get("ml_at_risk")
        if ml is not None and len(ml):
            _page_table(pdf, ml.head(20), "Agents à risque élevé (modèle ML)")

    return path
