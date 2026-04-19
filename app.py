"""
Main Streamlit App - RH EMPLOI Platform
"""

import streamlit as st
import logging
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.helpers import ensure_project_dirs, load_config, setup_logging

# Setup
ensure_project_dirs()
logger = setup_logging(__name__)

# Config
try:
    config = load_config()
except Exception as e:
    st.error(f"Erreur chargement configuration: {e}")
    st.stop()

# Streamlit config
st.set_page_config(
    page_title=config['ui']['page_title'],
    page_icon=config['ui']['page_icon'],
    layout=config['ui']['layout'],
)

# Sidebar
st.sidebar.markdown("# 📊 RH EMPLOI")
st.sidebar.markdown("---")

st.sidebar.markdown("### Configuration")
retirement_age = st.sidebar.slider(
    "Âge retraite",
    min_value=55,
    max_value=67,
    value=config['defaults']['retirement_age'],
    step=1,
)
st.session_state['retirement_age'] = retirement_age

projection_horizon = st.sidebar.slider(
    "Horizon projection (années)",
    min_value=1,
    max_value=10,
    value=config['defaults']['projection_horizon_years'],
    step=1,
)
st.session_state['projection_horizon'] = projection_horizon

# Main page
st.markdown("""
# 🏢 Plateforme RH "EMPLOI"

Analyse & Prédiction des effectifs

---

## ✨ Fonctionnalités

- **📥 Import** : Chargez vos données Excel (RH.xls)
- **📊 Dashboard** : KPIs emploi (effectif, âge, ancienneté, répartitions)
- **📈 Projection** : Scénarios effectifs sur 3-5 ans
- **🤖 Prédiction** : Identification agents à risque (départ retraite)
- **💾 Exports** : Excel, PDF pour vos rapports

---

## 🚀 Démarrer

1. Allez à **Import** pour uploader votre fichier RH.xls
2. Consultez le **Dashboard** pour voir les KPIs
3. Explorez les scénarios en **Projection**
4. Analysez les risques en **Prédiction**
5. Exportez vos rapports

""")

st.info("""
👋 **Bienvenue sur la plateforme RH EMPLOI**

Cette plateforme automatise le calcul de vos indicateurs EMPLOI et prédit l'évolution de vos effectifs.
""")
