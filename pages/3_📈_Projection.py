"""Page 3 - Projection"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.projection import project_headcount
from src.utils.helpers import get_data_path

st.set_page_config(page_title="Projection", page_icon="📈", layout="wide")
st.title("📈 Projection Scénarios")

try:
    df = pd.read_parquet(get_data_path('personnel_clean.parquet', is_raw=False))
except:
    st.error("❌ Importez d'abord un fichier")
    st.stop()

# Parameters
col1, col2, col3 = st.columns(3)
with col1:
    retirement_age = st.number_input("Âge retraite", value=60, min_value=55, max_value=67)
with col2:
    horizon = st.number_input("Horizon (ans)", value=5, min_value=1, max_value=10)
with col3:
    recruitment = st.number_input("Recrutements/an", value=0, min_value=0, max_value=50)

# Calculate
current = len(df)
at_risk = (df['age'] >= retirement_age - 5).sum()
rate = (at_risk / current) / horizon if current > 0 else 0.01

proj = project_headcount(current, rate, recruitment, horizon, 'constant')

# Chart
proj_df = pd.DataFrame({'Année': proj['year'], 'Effectif': proj['headcount']})
st.line_chart(proj_df.set_index('Année'))

# Table
st.dataframe(pd.DataFrame({
    'Année': proj['year'],
    'Effectif': proj['headcount'],
    'Départs': proj['departures'],
    'Recrutements': proj['recruitments'],
}))
