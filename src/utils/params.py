"""Paramètres globaux partagés (sidebar, pages, query params)."""
from __future__ import annotations

from typing import Any, Dict

import streamlit as st


def init_global_params(config: Dict[str, Any]) -> None:
    """Initialise session_state depuis config si absent."""
    defaults = config.get("defaults", {})
    pred = config.get("prediction", {})
    if "retirement_age" not in st.session_state:
        st.session_state["retirement_age"] = defaults.get("retirement_age", 62)
    if "projection_horizon" not in st.session_state:
        st.session_state["projection_horizon"] = defaults.get(
            "projection_horizon_years", 5
        )
    if "prediction_horizon" not in st.session_state:
        st.session_state["prediction_horizon"] = pred.get(
            "prediction_horizon_years", 5
        )


def render_global_sidebar(config: Dict[str, Any]) -> None:
    """Sliders accueil — synchronisés avec toutes les pages."""
    init_global_params(config)
    defaults = config.get("defaults", {})
    pred = config.get("prediction", {})

    st.session_state["retirement_age"] = st.sidebar.slider(
        "Âge retraite",
        55,
        67,
        int(st.session_state.get("retirement_age", defaults.get("retirement_age", 62))),
        1,
        key="sb_retirement_age",
    )
    st.session_state["projection_horizon"] = st.sidebar.slider(
        "Horizon projection (années)",
        1,
        10,
        int(
            st.session_state.get(
                "projection_horizon", defaults.get("projection_horizon_years", 5)
            )
        ),
        1,
        key="sb_projection_horizon",
    )
    st.session_state["prediction_horizon"] = st.sidebar.slider(
        "Horizon prédiction (années)",
        1,
        10,
        int(
            st.session_state.get(
                "prediction_horizon",
                pred.get("prediction_horizon_years", 5),
            )
        ),
        1,
        key="sb_prediction_horizon",
    )


def get_retirement_age(config: Dict[str, Any]) -> int:
    init_global_params(config)
    return int(st.session_state["retirement_age"])


def get_projection_horizon(config: Dict[str, Any]) -> int:
    init_global_params(config)
    return int(st.session_state["projection_horizon"])


def get_prediction_horizon(config: Dict[str, Any]) -> int:
    init_global_params(config)
    return int(st.session_state["prediction_horizon"])
