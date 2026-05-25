"""Préparation dataframe pour calcul KPI (sans dépendance Streamlit)."""
import pandas as pd


def filter_for_kpi(df_vis: pd.DataFrame) -> pd.DataFrame:
    d = df_vis.copy()
    if "cat_emp" in d.columns:
        d["categorie"] = d["cat_emp"]
    if "profil_emp" in d.columns:
        d["profil"] = d["profil_emp"]
    if "genre_emp" in d.columns:
        d["sexe"] = d["genre_emp"]
    return d
