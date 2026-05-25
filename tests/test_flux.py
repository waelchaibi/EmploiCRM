"""Tests ETL flux et forecast."""
import pandas as pd

from src.models.flux_forecast import forecast_monthly
from src.etl.flux import aggregate_global_monthly, clean_flux_events


def test_monthly_aggregate():
    events = pd.DataFrame(
        {
            "date_debut": pd.to_datetime(["2019-01-05", "2019-01-10", "2019-02-01"]),
            "nb_jours": [1.0, 2.0, 1.0],
            "matricule": ["1", "2", "1"],
        }
    )
    events = clean_flux_events(events)
    monthly = aggregate_global_monthly(events)
    assert len(monthly) == 2
    assert monthly["total_jours"].sum() == 4.0


def test_forecast():
    monthly = pd.DataFrame(
        {
            "mois": pd.period_range("2019-01", periods=6, freq="M"),
            "mois_str": [f"2019-0{i}" for i in range(1, 7)],
            "total_jours": [10, 12, 11, 13, 14, 15],
            "nb_evenements": [5] * 6,
            "agents_distincts": [3] * 6,
        }
    )
    hist, fc = forecast_monthly(monthly, "total_jours", horizon_months=3)
    assert len(hist) == 6
    assert len(fc) == 3
    assert fc["is_forecast"].all()
