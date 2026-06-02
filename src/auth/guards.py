"""Garde d'accès par page Streamlit."""
from __future__ import annotations

import streamlit as st

from src.auth.roles import can
from src.auth.session import clear_session, get_role, get_username, is_logged_in, role_label


def require_login() -> None:
    if not is_logged_in():
        st.warning("Connectez-vous via la page **Connexion**.")
        st.page_link("pages/0_🔐_Connexion.py", label="Aller à la connexion", icon="🔐")
        st.stop()


def require_permission(permission: str) -> None:
    require_login()
    role = get_role()
    if not can(role, permission):
        st.error(f"Accès refusé — **{role_label()}**")
        st.caption(f"Permission requise : `{permission}`")
        st.stop()


def render_auth_sidebar() -> None:
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**{role_label()}**")
    if get_username():
        st.sidebar.caption(f"Identifiant : `{get_username()}`")
    if st.sidebar.button("Déconnexion", key="btn_logout"):
        clear_session()
        st.rerun()
