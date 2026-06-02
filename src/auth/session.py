"""Session Streamlit — utilisateur authentifié."""
from __future__ import annotations

import streamlit as st

from src.auth.roles import ROLES


def get_role() -> str | None:
    return st.session_state.get("user_role")


def get_username() -> str | None:
    return st.session_state.get("username")


def get_user_id() -> int | None:
    return st.session_state.get("user_id")


def set_user(user_id: int, username: str, role: str) -> None:
    st.session_state["user_id"] = user_id
    st.session_state["username"] = username
    st.session_state["user_role"] = role


def clear_session() -> None:
    keys = (
        "user_id",
        "username",
        "user_role",
        "user_label",
        "retirement_model",
        "ml_metrics",
        "export_ctx",
        "personnel_clean",
    )
    for key in keys:
        st.session_state.pop(key, None)


def role_label() -> str:
    role = get_role()
    if not role:
        return "Non connecté"
    name = get_username() or ""
    label = ROLES.get(role, role)
    return f"{label} ({name})" if name else label


def is_logged_in() -> bool:
    return get_role() in ROLES and get_username() is not None
