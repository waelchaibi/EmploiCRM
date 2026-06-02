"""Authentification — admin fixe + comptes SQLite."""
from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple

from src.auth.roles import ROLE_ADMIN, ROLE_ANALYST, ROLE_DIRECTION
from src.db.users_repo import authenticate_db_user, create_user

_SIGNUP_ROLES = {ROLE_ANALYST, ROLE_DIRECTION}


def _admin_creds(config: Dict[str, Any]) -> Tuple[str, str]:
    auth = config.get("auth", {})
    admin = auth.get("admin", {})
    username = os.environ.get("AUTH_ADMIN_USERNAME") or admin.get("username", "admin")
    password = os.environ.get("AUTH_ADMIN_PASSWORD") or admin.get("password", "admin123")
    return str(username), str(password)


def authenticate(username: str, password: str, config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Retourne {user_id, username, role} ou None."""
    uname = username.strip()
    admin_user, admin_pass = _admin_creds(config)
    if uname.lower() == admin_user.lower() and password == admin_pass:
        return {
            "user_id": 0,
            "username": admin_user,
            "role": ROLE_ADMIN,
        }
    return authenticate_db_user(uname, password)


def register(
    username: str,
    password: str,
    password_confirm: str,
    role: str,
    config: Dict[str, Any],
) -> Tuple[bool, str]:
    min_len = int(config.get("auth", {}).get("min_password_length", 8))
    if password != password_confirm:
        return False, "Les mots de passe ne correspondent pas."
    if len(password) < min_len:
        return False, f"Mot de passe : {min_len} caractères minimum."
    allowed = set(config.get("auth", {}).get("signup_roles", list(_SIGNUP_ROLES)))
    if role not in allowed:
        return False, "Inscription réservée aux profils Analyste et Direction."
    return create_user(username, password, role)
