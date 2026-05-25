"""Graphiques évaluation prédiction."""
from __future__ import annotations

from typing import List

import matplotlib.pyplot as plt
import numpy as np


def fig_confusion_matrix(cm: List[List[int]], labels: List[str] | None = None) -> plt.Figure:
    arr = np.array(cm)
    if labels is None:
        labels = ["Non", "Oui"]
    fig, ax = plt.subplots(figsize=(4.5, 4))
    im = ax.imshow(arr, cmap="Blues")
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(labels)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Prédit")
    ax.set_ylabel("Réel")
    ax.set_title("Matrice de confusion", fontsize=12, pad=10)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(arr[i, j]), ha="center", va="center", color="black", fontsize=14)
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    return fig


def fig_feature_importance(
    importance: List[dict], title: str = "Variables influentes (|coef.|)"
) -> plt.Figure:
    if not importance:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.text(0.5, 0.5, "Pas de coefficients", ha="center", va="center")
        fig.tight_layout()
        return fig
    feats = [r["feature"][:40] for r in importance][::-1]
    vals = [r["abs_coef"] for r in importance][::-1]
    colors = ["#c45c5c" if r["coefficient"] < 0 else "#5c7aea" for r in importance][::-1]
    fig, ax = plt.subplots(figsize=(9, max(3.5, len(feats) * 0.32)))
    ax.barh(feats, vals, color=colors)
    ax.set_xlabel("|Coefficient|")
    ax.set_title(title, fontsize=12, pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig
