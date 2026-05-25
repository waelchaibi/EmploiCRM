"""Session Streamlit — rôle connecté."""
from __future__ import annotations

import streamlit as st

from src.auth.roles import ROLE_ADMIN, ROLES


def get_role() -> str | None:
    return st.session_state.get("user_role")


def set_role(role: str) -> None:
    st.session_state["user_role"] = role


def clear_session() -> None:
    for key in ("user_role", "user_label", "retirement_model", "ml_metrics", "export_ctx"):
        st.session_state.pop(key, None)


def role_label() -> str:
    role = get_role()
    return ROLES.get(role, "Non connecté") if role else "Non connecté"


def is_logged_in() -> bool:
    return get_role() in ROLES
