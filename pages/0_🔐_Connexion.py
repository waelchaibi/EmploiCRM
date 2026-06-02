"""Page 0 - Connexion & inscription."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.roles import ROLE_ANALYST, ROLE_DIRECTION, ROLES
from src.auth.service import authenticate, register
from src.auth.session import clear_session, is_logged_in, role_label, set_user
from src.db.imports_repo import get_active_run, list_runs
from src.utils.helpers import ensure_project_dirs, load_config

ensure_project_dirs()
config = load_config()
auth_cfg = config.get("auth", {})

st.set_page_config(
    page_title="Connexion",
    page_icon="🔐",
    layout=config["ui"]["layout"],
)

st.title("🔐 Connexion — Plateforme RH EMPLOI")

if is_logged_in():
    st.success(f"Connecté : **{role_label()}**")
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

tab_login, tab_signup = st.tabs(["Connexion", "Inscription"])

with tab_login:
    st.markdown("#### Compte administrateur (fixe)")
    st.caption(
        "Identifiant et mot de passe définis dans `config/config.yml` "
        "(ou variables `AUTH_ADMIN_USERNAME` / `AUTH_ADMIN_PASSWORD`)."
    )
    with st.form("login_form"):
        login_user = st.text_input("Identifiant", autocomplete="username")
        login_pass = st.text_input("Mot de passe", type="password", autocomplete="current-password")
        submitted = st.form_submit_button("Se connecter", type="primary", use_container_width=True)
    if submitted:
        user = authenticate(login_user, login_pass, config)
        if user:
            set_user(user["user_id"], user["username"], user["role"])
            st.success("Connexion réussie.")
            st.rerun()
        else:
            st.error("Identifiant ou mot de passe incorrect.")

with tab_signup:
    st.markdown("#### Créer un compte")
    st.caption("Inscription ouverte pour **Analyste RH** et **Direction** uniquement.")
    signup_roles = auth_cfg.get("signup_roles", [ROLE_ANALYST, ROLE_DIRECTION])
    role_labels = {ROLE_ANALYST: ROLES[ROLE_ANALYST], ROLE_DIRECTION: ROLES[ROLE_DIRECTION]}
    options = [r for r in signup_roles if r in role_labels]
    with st.form("signup_form"):
        su_user = st.text_input("Identifiant souhaité", autocomplete="username")
        su_role = st.selectbox(
            "Profil",
            options,
            format_func=lambda r: role_labels.get(r, r),
        )
        su_pass = st.text_input("Mot de passe", type="password", autocomplete="new-password")
        su_pass2 = st.text_input(
            "Confirmer le mot de passe", type="password", autocomplete="new-password"
        )
        su_submit = st.form_submit_button("Créer le compte", use_container_width=True)
    if su_submit:
        ok, msg = register(su_user, su_pass, su_pass2, su_role, config)
        if ok:
            st.success(msg)
        else:
            st.error(msg)

st.divider()
st.markdown("### Derniers imports")
runs = list_runs(5)
if runs:
    st.dataframe(
        pd.DataFrame(runs)[
            ["id", "created_at", "source_file", "rows_out", "is_active", "user_role"]
        ],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.caption("Aucun traitement ETL enregistré — lancez l’ETL sur `data/raw/RH.xls`.")
