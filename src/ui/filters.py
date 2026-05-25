"""Filtres dashboard — valeurs synchronisées avec l'URL (st.query_params)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import streamlit as st

from src.dashboard.labels import prepare_bilan_frame
from src.kpi.frame import filter_for_kpi

__all__ = ["render_emploi_filters", "filter_for_kpi"]


def _qp_get(key: str) -> str:
    v = st.query_params.get(key)
    if v is None:
        return ""
    if isinstance(v, list):
        return str(v[0]) if v else ""
    return str(v)


def _qp_set(**kwargs: str) -> None:
    for k, v in kwargs.items():
        if v and v != "(Toutes)":
            st.query_params[k] = v
        elif k in st.query_params:
            del st.query_params[k]


def _options(series: pd.Series, label: str) -> List[str]:
    if series is None or series.empty:
        return ["(Toutes)"]
    vals = sorted(series.dropna().astype(str).unique().tolist())
    return ["(Toutes)"] + vals[:200]


def render_emploi_filters(
    df: pd.DataFrame, config: Dict[str, Any]
) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """Barre de filtres ; retourne dataframe filtré + filtres actifs."""
    df_vis = prepare_bilan_frame(df, config)
    applied: Dict[str, str] = {}

    c1, c2, c3, c4 = st.columns(4)

    dir_col = "direction_libelle" if "direction_libelle" in df_vis.columns else "direction"
    with c1:
        opts = _options(df_vis.get(dir_col, pd.Series(dtype=object)), "direction")
        default = _qp_get("direction") or "(Toutes)"
        if default not in opts:
            default = "(Toutes)"
        direction = st.selectbox("Direction", opts, index=opts.index(default), key="flt_direction")
        applied["direction"] = direction

    with c2:
        opts = _options(df_vis.get("cat_emp", pd.Series(dtype=object)), "categorie")
        default = _qp_get("categorie") or "(Toutes)"
        if default not in opts:
            default = "(Toutes)"
        categorie = st.selectbox("Catégorie", opts, index=opts.index(default), key="flt_categorie")
        applied["categorie"] = categorie

    with c3:
        opts = _options(df_vis.get("genre_emp", pd.Series(dtype=object)), "sexe")
        default = _qp_get("sexe") or "(Toutes)"
        if default not in opts:
            default = "(Toutes)"
        sexe = st.selectbox("Genre", opts, index=opts.index(default), key="flt_sexe")
        applied["sexe"] = sexe

    with c4:
        opts = _options(df_vis.get("profil_emp", pd.Series(dtype=object)), "profil")
        default = _qp_get("profil") or "(Toutes)"
        if default not in opts:
            default = "(Toutes)"
        profil = st.selectbox("Profil", opts, index=opts.index(default), key="flt_profil")
        applied["profil"] = profil

    _qp_set(
        direction=applied["direction"],
        categorie=applied["categorie"],
        sexe=applied["sexe"],
        profil=applied["profil"],
    )

    out = df_vis
    if applied["direction"] != "(Toutes)":
        out = out[out[dir_col].astype(str) == applied["direction"]]
    if applied["categorie"] != "(Toutes)":
        out = out[out["cat_emp"].astype(str) == applied["categorie"]]
    if applied["sexe"] != "(Toutes)":
        out = out[out["genre_emp"].astype(str) == applied["sexe"]]
    if applied["profil"] != "(Toutes)":
        out = out[out["profil_emp"].astype(str) == applied["profil"]]

    st.caption(f"Effectif filtré : **{len(out)}** / {len(df_vis)}")
    return out, applied
