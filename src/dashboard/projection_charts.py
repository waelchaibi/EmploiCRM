"""Graphiques projection effectifs."""
from __future__ import annotations

from typing import Dict, List

import matplotlib.pyplot as plt
import pandas as pd


def fig_projection_lines(
    series: Dict[str, Dict],
    title: str = "Effectif projeté",
) -> plt.Figure:
    """Plusieurs courbes (scénarios ou segments)."""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for label, proj in series.items():
        ax.plot(proj["year"], proj["headcount"], marker="o", linewidth=2, label=str(label)[:40])
    ax.set_xlabel("Année")
    ax.set_ylabel("Effectif")
    ax.set_title(title, fontsize=12, pad=10)
    ax.legend(frameon=False, fontsize=8, loc="best")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_departures_bars(departures: List[int], years: int) -> plt.Figure:
    labels = [f"An {y}" for y in range(1, years + 1)]
    fig, ax = plt.subplots(figsize=(9, 3.5))
    ax.bar(labels, departures[:years], color="#c45c5c")
    ax.set_ylabel("Départs estimés")
    ax.set_title("Départs à la retraite par année (règle âge)", fontsize=12, pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig


def fig_segment_final(by_group: Dict[str, Dict], title: str) -> plt.Figure:
    labels = list(by_group.keys())
    initial = [g.get("current", g["headcount"][0]) for g in by_group.values()]
    final = [g["headcount"][-1] for g in by_group.values()]
    x = range(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(max(8, len(labels) * 0.5), 4.5))
    ax.bar([i - w / 2 for i in x], initial, width=w, label="Actuel", color="#5c7aea")
    ax.bar([i + w / 2 for i in x], final, width=w, label="Projeté (fin)", color="#98c1d9", edgecolor="#333")
    ax.set_xticks(list(x))
    ax.set_xticklabels([str(l)[:25] for l in labels], rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("Effectif")
    ax.set_title(title, fontsize=12, pad=10)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig
