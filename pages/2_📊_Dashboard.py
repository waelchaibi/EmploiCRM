"""Page 2 - Dashboard"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.kpi.calculator import KPICalculator
from src.utils.helpers import load_config, get_data_path

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
st.title("📊 Dashboard EMPLOI")

config = load_config()

try:
    df = pd.read_parquet(get_data_path('personnel_clean.parquet', is_raw=False))
except:
    st.error("❌ Importez d'abord un fichier")
    st.stop()

calc = KPICalculator(df, config)
kpis = calc.all_kpis()

# KPI Cards
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Effectif", kpis['effectif'])
with col2:
    st.metric("Âge Moyen", f"{kpis['age']['mean']} ans")
with col3:
    st.metric("Ancienneté Moy", f"{kpis['seniority']['mean']} ans")
with col4:
    st.metric("À risque (5y)", f"{kpis['risk_5y']['percentage']}%")

# Charts
st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Par Catégorie")
    cat_data = pd.DataFrame({
        'Catégorie': list(kpis['category']['counts'].keys()),
        'Effectif': list(kpis['category']['counts'].values()),
    })
    st.bar_chart(cat_data.set_index('Catégorie'))

with col2:
    st.subheader("Par Direction")
    dir_data = pd.DataFrame({
        'Direction': list(kpis['direction'].keys())[:5],
        'Effectif': list(kpis['direction'].values())[:5],
    })
    st.bar_chart(dir_data.set_index('Direction'))
