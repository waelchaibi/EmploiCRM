"""Page 2 - Dashboard (style bilan social / I. EMPLOI)."""
import math
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.dashboard import bilan_charts, bilan_tables
from src.dashboard.labels import prepare_bilan_frame
from src.kpi.calculator import KPICalculator
from src.utils.helpers import get_data_path, load_config

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
st.title("📊 Bilan social — EMPLOI")

config = load_config()

try:
    df = pd.read_parquet(get_data_path("personnel_clean.parquet", is_raw=False))
except Exception:
    st.error("❌ Importez d'abord un fichier")
    st.stop()

df_vis = prepare_bilan_frame(df, config)
df_kpi = df_vis.copy()
df_kpi["categorie"] = df_kpi["cat_emp"]
df_kpi["profil"] = df_kpi["profil_emp"]
df_kpi["sexe"] = df_kpi["genre_emp"]

calc = KPICalculator(df_kpi, config)
kpis = calc.all_kpis()

def _fmt_age_mean(m: float) -> str:
    if m is None or (isinstance(m, float) and math.isnan(m)):
        return "—"
    y, mo = int(m), int(round((m % 1) * 12))
    return f"{y} ans et {mo} mois"

def _fmt_sen_mean(m: float) -> str:
    if m is None or (isinstance(m, float) and math.isnan(m)):
        return "—"
    return f"{m:.2f} ans"

# --- Synthèse KPI (cartes) ---
st.markdown("### Synthèse")
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Effectif total", kpis["effectif"])
with c2:
    st.metric("Âge moyen", _fmt_age_mean(kpis["age"]["mean"]))
with c3:
    st.metric("Ancienneté moyenne", _fmt_sen_mean(kpis["seniority"]["mean"]))
with c4:
    st.metric("À risque retraite (5 ans)", f"{kpis['risk_5y']['percentage']}%")

st.divider()
st.markdown("## I. EMPLOI")
st.markdown("### 1. Effectifs")

col_a, col_b = st.columns(2)
with col_a:
    fig_d = bilan_charts.fig_effectif_par_categorie(df_vis)
    st.pyplot(fig_d, clear_figure=True)
    plt.close(fig_d)
with col_b:
    fig_e = bilan_charts.fig_evolution_effectif_par_categorie(df_vis)
    st.pyplot(fig_e, clear_figure=True)
    plt.close(fig_e)

st.caption(
    "L’évolution multi-années du papier (2013–2015) suppose des **snapshots** ou imports "
    "par année ; ici une seule période = **données actuelles**."
)

st.markdown("### Principaux indicateurs (données actuelles)")
st.dataframe(
    bilan_tables.table_principaux_indicateurs(df_vis),
    use_container_width=True,
    hide_index=True,
)

st.divider()
st.markdown("### 2. Répartitions du personnel")

st.markdown("#### 2.1 Croisé profil × catégorie")
t_cp = bilan_tables.table_categorie_x_profil(df_vis)
if t_cp.empty:
    st.warning("Données insuffisantes.")
else:
    st.dataframe(t_cp, use_container_width=True)

st.markdown("#### 2.2 Croisé genre × catégorie")
t_gc = bilan_tables.table_genre_x_categorie(df_vis)
if t_gc.empty:
    st.warning("Données insuffisantes.")
else:
    st.dataframe(t_gc, use_container_width=True)

st.markdown("#### 2.3 Répartition par genre × catégorie × profil")
fig_g = bilan_charts.fig_genre_categorie_profil(df_vis)
st.pyplot(fig_g, clear_figure=True)
plt.close(fig_g)

st.markdown("#### 2.4 Effectifs par direction")
t_dir = bilan_tables.table_direction_top(df_vis, n=25)
if t_dir.empty:
    st.info("Colonne direction absente ou vide.")
else:
    st.dataframe(t_dir, use_container_width=True, hide_index=True)

st.markdown("#### 2.5 Répartition par qualification")
fig_q = bilan_charts.fig_qualification_top(df_vis, top=15)
st.pyplot(fig_q, clear_figure=True)
plt.close(fig_q)
t_qual = bilan_tables.table_qualification(df_vis, top=25)
if t_qual.empty:
    st.caption(
        "Aucune donnée qualification. Vérifiez PERS_QUALIF en import ou relancez l’ETL."
    )
else:
    st.dataframe(t_qual, use_container_width=True, hide_index=True)

st.markdown("#### 2.6 Effectifs par nature d'agent")
t_nat = bilan_tables.table_nature_agent(df_vis, n=25)
if t_nat.empty:
    st.info("Colonne nature d'agent absente ou vide.")
else:
    st.dataframe(t_nat, use_container_width=True, hide_index=True)
