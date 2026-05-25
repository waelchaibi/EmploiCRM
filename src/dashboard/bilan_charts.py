"""Matplotlib figures for bilan EMPLOI style (donut, grouped bars)."""
from __future__ import annotations

from typing import Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CAT_ORDER = ["Cadre", "Maîtrise", "Exécution", "Autre"]
COLORS = ["#4a4a4a", "#9a9a9a", "#c8c8c8", "#e0e0e0"]


def _ordered_counts(series: pd.Series) -> Tuple[list[str], list[int]]:
    vc = series.value_counts()
    labels = [c for c in CAT_ORDER if c in vc.index]
    counts = [int(vc[l]) for l in labels]
    return labels, counts


def fig_effectif_par_categorie(df: pd.DataFrame, col: str = "cat_emp") -> plt.Figure:
    """Donut chart — style proche bilan social."""
    labels, counts = _ordered_counts(df[col])
    if sum(counts) == 0:
        labels, counts = ["Aucune donnée"], [1]
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    wedges, texts, autotexts = ax.pie(
        counts,
        labels=labels,
        autopct=lambda p: f"{p:.1f}%" if sum(counts) else "",
        startangle=90,
        colors=COLORS[: len(labels)],
        wedgeprops=dict(width=0.45, edgecolor="white"),
        pctdistance=0.75,
    )
    for aut in autotexts:
        aut.set_fontsize(10)
    for t in texts:
        t.set_fontsize(10)
    ax.set_title("Répartition de l'effectif par catégorie", fontsize=12, pad=12)
    fig.tight_layout()
    return fig


def fig_evolution_effectif_par_categorie(
    df: pd.DataFrame,
    col: str = "cat_emp",
    year_label: str | None = None,
) -> plt.Figure:
    """
    Barres horizontales groupées (une période = données actuelles).
    Ordre des séries : Exécution, Maîtrise, Cadre (comme l'exemple papier).
    """
    if year_label is None:
        year_label = str(pd.Timestamp.now().year)
    order_series = ["Exécution", "Maîtrise", "Cadre"]
    vc = df[col].value_counts()
    vals = [int(vc.get(k, 0)) for k in order_series]
    xmax = max(max(vals), 1) * 1.2
    fig, ax = plt.subplots(figsize=(7, 3.2))
    y_row = 0.0
    offsets = [0.28, 0.0, -0.28]
    palette = ["#2d2d2d", "#f5f5f5", "#7a7a7a"]
    edges = ["white", "#333333", "white"]
    for i, (name, v, c, ec, off) in enumerate(zip(order_series, vals, palette, edges, offsets)):
        y = y_row + off
        ax.barh([y], [v], height=0.22, label=name, color=c, edgecolor=ec, linewidth=0.8)
        ax.text(v + xmax * 0.015, y, str(v), va="center", fontsize=9)
    ax.set_yticks([y_row])
    ax.set_yticklabels([year_label])
    ax.set_xlim(0, xmax)
    ax.set_xlabel("Effectif")
    ax.set_title("Évolution de l'effectif (jeu de données actuel)", fontsize=12, pad=8)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.14), ncol=3, frameon=False, fontsize=9)
    ax.set_ylim(-0.55, 0.55)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig


def fig_genre_categorie_profil(df: pd.DataFrame) -> plt.Figure:
    """Barres groupées : pour chaque (catégorie × genre), Technique vs Gestion."""
    need = {"cat_emp", "genre_emp", "profil_emp"}
    if not need.issubset(df.columns):
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.text(0.5, 0.5, "Colonnes insuffisantes", ha="center", va="center")
        return fig
    cats = ["Cadre", "Maîtrise", "Exécution"]
    genres = ["H", "F"]
    x = np.arange(len(cats) * len(genres))
    tech, gest = [], []
    labels = []
    for c in cats:
        for g in genres:
            sub = df[(df["cat_emp"] == c) & (df["genre_emp"] == g)]
            tech.append(int((sub["profil_emp"] == "Personnel technique").sum()))
            gest.append(int((sub["profil_emp"] == "Personnel de gestion").sum()))
            labels.append(f"{c[:3]}\n{g}")
    w = 0.35
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(x - w / 2, tech, width=w, label="Personnel technique", color="#3d5a80")
    ax.bar(x + w / 2, gest, width=w, label="Personnel de gestion", color="#98c1d9", edgecolor="#333")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Effectif")
    ax.set_title("Répartition par genre × catégorie × profil", fontsize=12, pad=10)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig


def fig_age_pyramid(df: pd.DataFrame, col: str = "age") -> plt.Figure:
    """Pyramide des âges (tranches 5 ans)."""
    if col not in df.columns or df[col].dropna().empty:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.text(0.5, 0.5, "Pas de données âge", ha="center", va="center")
        fig.tight_layout()
        return fig
    ages = pd.to_numeric(df[col], errors="coerce").dropna()
    bins = list(range(20, 71, 5)) + [100]
    labels = [f"{bins[i]}-{bins[i+1]-1}" for i in range(len(bins) - 1)]
    counts, _ = np.histogram(ages, bins=bins)
    y_pos = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8, max(4, len(labels) * 0.35)))
    ax.barh(y_pos, counts, color="#5c7aea", height=0.7)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel("Effectif")
    ax.set_title("Pyramide des âges", fontsize=12, pad=10)
    ax.invert_yaxis()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig


def fig_bracket_bars(distribution: dict, title: str) -> plt.Figure:
    """Barres verticales pour tranches config (âge ou ancienneté)."""
    if not distribution:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.text(0.5, 0.5, "Pas de données", ha="center", va="center")
        fig.tight_layout()
        return fig
    labels = list(distribution.keys())
    vals = list(distribution.values())
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(labels, vals, color="#6b9080")
    ax.set_ylabel("Effectif")
    ax.set_title(title, fontsize=12, pad=10)
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig


def fig_qualification_top(df: pd.DataFrame, col: str = "qualification", top: int = 12) -> plt.Figure:
    """Barres horizontales — principales qualifications (PERS_QUALIF)."""
    if col not in df.columns:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.text(0.5, 0.5, "Colonne qualification absente", ha="center", va="center")
        fig.tight_layout()
        return fig
    q = df[col].replace("nan", pd.NA).dropna()
    if q.empty:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.text(0.5, 0.5, "Pas de données qualification", ha="center", va="center")
        fig.tight_layout()
        return fig
    vc = q.astype(str).value_counts().head(top).sort_values()
    fig, ax = plt.subplots(figsize=(9, max(4.0, len(vc) * 0.35)))
    labels = [
        str(ix)[:55] + ("…" if len(str(ix)) > 55 else "") for ix in vc.index
    ]
    ax.barh(labels, vc.values, color="#4a6fa5")
    ax.set_xlabel("Effectif")
    ax.set_title("Répartition par qualification (extrait)", fontsize=12, pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig
