"""Forecast mensuel simple — tendance linéaire sur séries flux."""
from __future__ import annotations

from typing import Literal, Tuple

import numpy as np
import pandas as pd

Metric = Literal["total_jours", "nb_evenements", "agents_distincts"]


def _series_from_monthly(monthly: pd.DataFrame, metric: Metric) -> pd.DataFrame:
    if monthly.empty or metric not in monthly.columns:
        return pd.DataFrame(columns=["mois", "mois_str", metric, "is_forecast"])
    s = monthly.sort_values("mois").copy()
    out = s[["mois", "mois_str", metric]].rename(columns={metric: "valeur"})
    out["is_forecast"] = False
    return out


def forecast_monthly(
    monthly: pd.DataFrame,
    metric: Metric = "total_jours",
    horizon_months: int = 6,
    min_history: int = 3,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Retourne (historique, forecast) avec colonnes mois_str, valeur, is_forecast.
    Régression linéaire sur l'indice temporel ; valeurs ≥ 0.
    """
    hist = _series_from_monthly(monthly, metric)
    if len(hist) < min_history:
        return hist, pd.DataFrame(columns=hist.columns)

    y = hist["valeur"].astype(float).values
    x = np.arange(len(y), dtype=float).reshape(-1, 1)
    coef = np.polyfit(x.ravel(), y, deg=1)
    future_x = np.arange(len(y), len(y) + horizon_months, dtype=float)
    future_y = np.maximum(0, coef[0] * future_x + coef[1])

    last_period = hist["mois"].iloc[-1]
    future_periods = [last_period + i + 1 for i in range(horizon_months)]
    fc = pd.DataFrame(
        {
            "mois": future_periods,
            "mois_str": [str(p) for p in future_periods],
            "valeur": future_y,
            "is_forecast": True,
        }
    )
    return hist, fc


def combined_timeline(hist: pd.DataFrame, forecast: pd.DataFrame) -> pd.DataFrame:
    """Historique + prévision pour graphique."""
    if forecast.empty:
        return hist
    return pd.concat([hist, forecast], ignore_index=True)
