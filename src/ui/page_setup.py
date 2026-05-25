"""En-tête commun des pages (auth + sidebar params)."""
from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from src.auth.guards import render_auth_sidebar, require_permission
from src.utils.params import render_global_sidebar


def after_login(permission: str, config: Dict[str, Any]) -> None:
    """À appeler après st.set_page_config sur chaque page."""
    require_permission(permission)
    render_auth_sidebar()
    render_global_sidebar(config)
