"""Page démographie — pyramide des âges, ancienneté, vieillissement."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.dashboard import bilan_charts
from src.data.dataset_store import load_active_personnel
from src.kpi.calculator import KPICalculator
from src.ui.filters import filter_for_kpi, render_emploi_filters
from src.ui.page_setup import after_login
from src.utils.helpers import load_config
from src.utils.params import get_retirement_age, init_global_params

st.set_page_config(page_title="Démographie", page_icon="👥", layout="wide")
config = load_config()
after_login("demographie", config)
init_global_params(config)
config = {**config, "defaults": {**config["defaults"], "retirement_age": get_retirement_age(config)}}
st.title("👥 Démographie")

try:
    df = load_active_personnel()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

df_vis, _ = render_emploi_filters(df, config)
df_kpi = filter_for_kpi(df_vis)
kpis = KPICalculator(df_kpi, config).all_kpis()
ag = kpis.get("aging", {})

c1, c2, c3 = st.columns(3)
c1.metric("Âge moyen", f"{kpis['age'].get('mean', '—')}")
c2.metric("> 40 ans", f"{ag.get('pct_40', 0)}%")
c3.metric("> 50 ans", f"{ag.get('pct_50', 0)}%")

col_a, col_b = st.columns(2)
with col_a:
    fig_p = bilan_charts.fig_age_pyramid(df_vis)
    st.pyplot(fig_p, clear_figure=True)
    plt.close(fig_p)
with col_b:
    fig_a = bilan_charts.fig_bracket_bars(
        kpis.get("age_distribution", {}), "Tranches d'âge (config)"
    )
    st.pyplot(fig_a, clear_figure=True)
    plt.close(fig_a)

fig_s = bilan_charts.fig_bracket_bars(
    kpis.get("seniority_distribution", {}), "Tranches d'ancienneté"
)
st.pyplot(fig_s, clear_figure=True)
plt.close(fig_s)
