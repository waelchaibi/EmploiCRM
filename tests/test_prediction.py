"""Tests prédiction retraite."""
import pandas as pd

from src.models.prediction import (
    RetirementModel,
    baseline_retirement_label,
    build_risk_table,
)


def _sample_df(n=80):
    return pd.DataFrame(
        {
            "age": [55 + (i % 12) for i in range(n)],
            "seniority": [5.0 + i * 0.1 for i in range(n)],
            "categorie": ["1", "2", "4"] * (n // 3 + 1),
            "profil": ["1", "2"] * (n // 2 + 1),
            "sexe": ["M", "F"] * (n // 2 + 1),
            "direction": ["RH", "DG"] * (n // 2 + 1),
            "matricule": list(range(n)),
        }
    )[:n]


def test_baseline_label():
    df = pd.DataFrame({"age": [58, 40]})
    y = baseline_retirement_label(df, 60, 5)
    assert y.iloc[0] == 1
    assert y.iloc[1] == 0


def test_train_predict():
    df = _sample_df(100)
    cfg = {
        "defaults": {"retirement_age": 60},
        "prediction": {"prediction_horizon_years": 5, "test_size": 0.2},
    }
    m = RetirementModel(cfg)
    metrics = m.train(df)
    assert "confusion_matrix" in metrics
    assert len(metrics["feature_importance"]) > 0
    pred = m.predict(df)
    assert len(pred) == len(df)
    assert "probability" in pred.columns


def test_build_risk_table():
    df = _sample_df(30)
    pred = pd.DataFrame(
        {
            "prediction": [1] * 30,
            "probability": [0.9 - i * 0.01 for i in range(30)],
            "risk_level": ["High"] * 30,
        }
    )
    t = build_risk_table(df, pred, top_n=5)
    assert len(t) <= 5
