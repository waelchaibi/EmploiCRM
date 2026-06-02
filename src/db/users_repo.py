"""Utilisateurs enregistrés (analyste / direction)."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional, Tuple

from src.auth.passwords import hash_password, verify_password
from src.auth.roles import ROLE_ADMIN, ROLE_ANALYST, ROLE_DIRECTION
from src.db.database import connect, init_db

_SIGNUP_ROLES = {ROLE_ANALYST, ROLE_DIRECTION}

_USERS_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
"""


def ensure_users_table() -> None:
    init_db()
    with connect() as conn:
        conn.executescript(_USERS_SCHEMA)
        conn.commit()


def username_exists(username: str) -> bool:
    ensure_users_table()
    with connect() as conn:
        row = conn.execute(
            "SELECT 1 FROM users WHERE username = ? COLLATE NOCASE",
            (username.strip(),),
        ).fetchone()
    return row is not None


def create_user(username: str, password: str, role: str) -> Tuple[bool, str]:
    username = username.strip()
    if not username:
        return False, "Identifiant requis."
    if len(username) < 3:
        return False, "Identifiant : 3 caractères minimum."
    if role not in _SIGNUP_ROLES:
        return False, "Rôle invalide pour l'inscription."
    if username_exists(username):
        return False, "Cet identifiant est déjà utilisé."
    ensure_users_table()
    now = datetime.now().isoformat(timespec="seconds")
    pwd_hash = hash_password(password)
    try:
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO users (username, password_hash, role, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (username, pwd_hash, role, now),
            )
            conn.commit()
        return True, "Compte créé. Vous pouvez vous connecter."
    except Exception as e:
        return False, f"Erreur : {e}"


def authenticate_db_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    ensure_users_table()
    with connect() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ? COLLATE NOCASE",
            (username.strip(),),
        ).fetchone()
    if not row:
        return None
    if not verify_password(password, row["password_hash"]):
        return None
    return {
        "user_id": int(row["id"]),
        "username": row["username"],
        "role": row["role"],
    }
