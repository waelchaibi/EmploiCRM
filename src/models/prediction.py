"""Prédiction départ retraite — baseline + régression logistique explicable."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

logger = logging.getLogger(__name__)


def baseline_retirement_label(
    df: pd.DataFrame, retirement_age: int, horizon: int, age_col: str = "age"
) -> pd.Series:
    age = pd.to_numeric(df[age_col], errors="coerce")
    return (age + horizon >= retirement_age).astype(int)


def _align_features(X: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    return X.reindex(columns=columns, fill_value=0)


class RetirementModel:
    """Modèle logistique — labels = règle baseline (défendable PFE)."""

    def __init__(self, config: dict):
        self.config = config
        self.model: Optional[LogisticRegression] = None
        self.metrics: Dict[str, Any] = {}
        self.feature_names: List[str] = []
        self._train_columns: List[str] = []

    def _horizon(self) -> int:
        return int(
            self.config.get("prediction", {}).get("prediction_horizon_years", 5)
        )

    def _retirement_age(self) -> int:
        return int(self.config.get("defaults", {}).get("retirement_age", 62))

    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        work = df.copy()
        if "cat_emp" in work.columns and "categorie" not in work.columns:
            work["categorie"] = work["cat_emp"]
        if "profil_emp" in work.columns and "profil" not in work.columns:
            work["profil"] = work["profil_emp"]
        if "genre_emp" in work.columns and "sexe" not in work.columns:
            work["sexe"] = work["genre_emp"]

        parts = []
        if "age" in work.columns:
            parts.append(
                pd.to_numeric(work["age"], errors="coerce")
                .fillna(work["age"].median())
                .rename("age")
            )
        if "seniority" in work.columns:
            parts.append(
                pd.to_numeric(work["seniority"], errors="coerce")
                .fillna(work["seniority"].median())
                .rename("seniority")
            )

        X = pd.concat(parts, axis=1) if parts else pd.DataFrame(index=work.index)

        for col, prefix in [
            ("categorie", "cat"),
            ("profil", "prof"),
            ("sexe", "sexe"),
            ("direction", "dir"),
            ("qualification", "qual"),
            ("nature_agent", "nat"),
        ]:
            if col in work.columns:
                dummies = pd.get_dummies(
                    work[col].astype(str), prefix=prefix, dtype=float
                )
                X = pd.concat([X, dummies], axis=1)

        self.feature_names = X.columns.tolist()
        return X

    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        pred_cfg = self.config.get("prediction", {})
        test_size = float(pred_cfg.get("test_size", 0.2))
        random_state = int(pred_cfg.get("random_state", 42))
        cw = pred_cfg.get("class_weight", "balanced")

        X = self.prepare_features(df)
        y = baseline_retirement_label(df, self._retirement_age(), self._horizon())

        if y.nunique() < 2:
            raise ValueError(
                "Une seule classe dans les labels — élargir l'horizon ou l'échantillon."
            )

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=test_size,
            random_state=random_state,
            stratify=y,
        )
        self._train_columns = X_train.columns.tolist()

        self.model = LogisticRegression(
            max_iter=2000,
            random_state=random_state,
            class_weight=cw if cw else None,
        )
        self.model.fit(X_train, y_train)

        X_test_a = _align_features(X_test, self._train_columns)
        y_pred = self.model.predict(X_test_a)
        y_proba = self.model.predict_proba(X_test_a)[:, 1]

        cm = confusion_matrix(y_test, y_pred)
        metrics: Dict[str, Any] = {
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "precision": float(precision_score(y_test, y_pred, zero_division=0)),
            "recall": float(recall_score(y_test, y_pred, zero_division=0)),
            "f1": float(f1_score(y_test, y_pred, zero_division=0)),
            "test_size": len(X_test),
            "train_size": len(X_train),
            "confusion_matrix": cm.tolist(),
            "confusion_labels": [0, 1],
            "baseline_positive_rate": float(y.mean()),
        }
        try:
            metrics["roc_auc"] = float(roc_auc_score(y_test, y_proba))
        except ValueError:
            metrics["roc_auc"] = None

        metrics["feature_importance"] = self._feature_importance()
        self.metrics = metrics
        logger.info("Model trained — F1=%.4f AUC=%s", metrics["f1"], metrics.get("roc_auc"))
        return metrics

    def _feature_importance(self, top: int = 15) -> List[Dict[str, Any]]:
        if self.model is None or not self._train_columns:
            return []
        coefs = self.model.coef_[0]
        rows = [
            {"feature": f, "coefficient": float(c), "abs_coef": float(abs(c))}
            for f, c in zip(self._train_columns, coefs)
        ]
        rows.sort(key=lambda r: r["abs_coef"], reverse=True)
        return rows[:top]

    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.model is None:
            raise ValueError("Model not trained")
        X = self.prepare_features(df)
        X = _align_features(X, self._train_columns)
        proba = self.model.predict_proba(X)[:, 1]
        pred = self.model.predict(X)
        return pd.DataFrame(
            {
                "prediction": pred.astype(int),
                "probability": proba,
                "risk_level": pd.cut(
                    proba,
                    bins=[0, 0.33, 0.66, 1.0],
                    labels=["Low", "Medium", "High"],
                    include_lowest=True,
                ),
            },
            index=df.index,
        )


def build_risk_table(
    df: pd.DataFrame,
    predictions: pd.DataFrame,
    top_n: int = 20,
    risk_level: str = "High",
) -> pd.DataFrame:
    """Liste agents à risque pour export / affichage."""
    out = df.copy()
    out = out.join(predictions)
    if risk_level:
        out = out[out["risk_level"].astype(str) == risk_level]
    out = out.sort_values("probability", ascending=False)
    prefer = (
        "matricule",
        "age",
        "seniority",
        "direction_libelle",
        "direction",
        "cat_emp",
        "categorie",
        "profil_emp",
        "profil",
        "qualification",
        "nature_agent_libelle",
        "nature_agent",
        "probability",
        "risk_level",
        "prediction",
    )
    cols = [c for c in prefer if c in out.columns]
    return out[cols].head(top_n)


def compare_baseline_vs_ml(
    df: pd.DataFrame,
    model: RetirementModel,
    retirement_age: int,
    horizon: int,
) -> Dict[str, float]:
    """Accord baseline / modèle sur tout le jeu."""
    y_base = baseline_retirement_label(df, retirement_age, horizon)
    pred = model.predict(df)
    agree = (y_base.values == pred["prediction"].values).mean()
    return {"agreement_rate": float(agree), "n": len(df)}
