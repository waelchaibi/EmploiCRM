"""
Main Streamlit App - RH EMPLOI Platform
"""

import logging
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

from src.auth.guards import render_auth_sidebar
from src.auth.session import is_logged_in, role_label
from src.db.imports_repo import get_active_run
from src.utils.helpers import ensure_project_dirs, load_config, setup_logging

ensure_project_dirs()
logger = setup_logging(__name__)

try:
    config = load_config()
except Exception as e:
    st.error(f"Erreur chargement configuration: {e}")
    st.stop()

st.set_page_config(
    page_title=config["ui"]["page_title"],
    page_icon=config["ui"]["page_icon"],
    layout=config["ui"]["layout"],
)

st.sidebar.markdown("# 📊 RH EMPLOI")
st.sidebar.markdown("---")

if is_logged_in():
    render_auth_sidebar()
    active = get_active_run()
    if active:
        st.sidebar.caption(
            f"Dataset actif : import #{active['id']} ({active['rows_out']} lignes)"
        )
else:
    st.sidebar.warning("Non connecté")
    st.sidebar.page_link("pages/0_🔐_Connexion.py", label="Se connecter", icon="🔐")

st.markdown(
    f"""
# 🏢 Plateforme RH "EMPLOI"

Profil : **{role_label()}**

| Module | Description |
|--------|-------------|
| **Connexion** | Admin / Analyste / Direction |
| **Données RH** | ETL sur `data/raw/RH.xls` uniquement |
| **Dashboard** | Bilan EMPLOI |
| **Projection / Prédiction** | Scénarios & risque retraite |
| **Flux** | Absences & congés + forecast |
| **Exports** | PDF + Excel |

**Auth** : admin fixe + inscription Analyste / Direction — ✅
"""
)

if not is_logged_in():
    st.info("Commencez par la page **Connexion** dans le menu latéral.")
else:
    st.success(f"Session active — {role_label()}")
