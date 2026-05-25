"""Graphiques tendances flux absence / congé."""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd


def fig_flux_trend(
    hist: pd.DataFrame,
    forecast: pd.DataFrame,
    title: str,
    ylabel: str = "Total jours",
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(10, 4.2))
    if not hist.empty:
        ax.plot(
            hist["mois_str"],
            hist["valeur"],
            marker="o",
            linewidth=2,
            color="#4a6fa5",
            label="Historique",
        )
    if not forecast.empty:
        ax.plot(
            forecast["mois_str"],
            forecast["valeur"],
            marker="s",
            linewidth=2,
            linestyle="--",
            color="#c45c5c",
            label="Prévision",
        )
        if not hist.empty:
            ax.plot(
                [hist["mois_str"].iloc[-1], forecast["mois_str"].iloc[0]],
                [hist["valeur"].iloc[-1], forecast["valeur"].iloc[-1]],
                linestyle="--",
                color="#999",
                linewidth=1,
            )
    ax.set_title(title, fontsize=12, pad=10)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Mois")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", fontsize=8)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_absence_vs_conge(
    abs_monthly: pd.DataFrame,
    cong_monthly: pd.DataFrame,
    metric: str = "total_jours",
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(10, 4.2))
    if not abs_monthly.empty and metric in abs_monthly.columns:
        ax.plot(
            abs_monthly["mois_str"],
            abs_monthly[metric],
            marker="o",
            label="Absences",
            color="#c45c5c",
        )
    if not cong_monthly.empty and metric in cong_monthly.columns:
        ax.plot(
            cong_monthly["mois_str"],
            cong_monthly[metric],
            marker="o",
            label="Congés",
            color="#6b9080",
        )
    ax.set_title("Absences vs congés (mensuel)", fontsize=12, pad=10)
    ax.set_ylabel(metric.replace("_", " ").title())
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", fontsize=8)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig
