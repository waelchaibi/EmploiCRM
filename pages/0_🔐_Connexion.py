"""Page 0 - Connexion / sélection du rôle."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.roles import ROLE_ADMIN, ROLE_ANALYST, ROLE_DIRECTION, ROLES
from src.auth.session import clear_session, get_role, is_logged_in, role_label, set_role
from src.db.imports_repo import get_active_run, list_runs
from src.utils.helpers import ensure_project_dirs, load_config

ensure_project_dirs()
config = load_config()
st.set_page_config(
    page_title="Connexion",
    page_icon="🔐",
    layout=config["ui"]["layout"],
)

st.title("🔐 Connexion — Plateforme RH EMPLOI")
st.markdown("Sélectionnez votre profil (démo PFE — sans mot de passe).")

if is_logged_in():
    st.success(f"Connecté en tant que **{role_label()}**")
    active = get_active_run()
    if active:
        st.caption(
            f"Import actif #{active['id']} — {active['source_file']} "
            f"({active['rows_out']} lignes)"
        )
    if st.button("Se déconnecter"):
        clear_session()
        st.rerun()
    st.stop()

c1, c2, c3 = st.columns(3)
with c1:
    if st.button("Admin RH", use_container_width=True, type="primary"):
        set_role(ROLE_ADMIN)
        st.rerun()
    st.caption("Import, configuration, tous les modules")
with c2:
    if st.button("Analyste RH", use_container_width=True):
        set_role(ROLE_ANALYST)
        st.rerun()
    st.caption("Analyse, projections, exports — pas de config YAML")
with c3:
    if st.button("Direction", use_container_width=True):
        set_role(ROLE_DIRECTION)
        st.rerun()
    st.caption("Lecture seule — dashboards & rapports")

st.divider()
st.markdown("### Derniers imports enregistrés")
runs = list_runs(5)
if runs:
    import pandas as pd

    st.dataframe(
        pd.DataFrame(runs)[
            ["id", "created_at", "source_file", "rows_out", "is_active", "user_role"]
        ],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.caption("Aucun import en base — connectez-vous en Admin pour importer RH.xls.")
