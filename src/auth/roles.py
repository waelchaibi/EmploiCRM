"""Rôles et permissions — phase 7."""
from __future__ import annotations

from typing import FrozenSet

ROLE_ADMIN = "admin_rh"
ROLE_ANALYST = "analyste_rh"
ROLE_DIRECTION = "direction"

ROLES = {
    ROLE_ADMIN: "Admin RH",
    ROLE_ANALYST: "Analyste RH",
    ROLE_DIRECTION: "Direction (lecture seule)",
}

PERMISSIONS: dict[str, FrozenSet[str]] = {
    ROLE_ADMIN: frozenset(
        {
            "import",
            "settings",
            "dashboard",
            "demographie",
            "projection",
            "prediction",
            "flux",
            "export",
            "history",
        }
    ),
    ROLE_ANALYST: frozenset(
        {
            "import",
            "dashboard",
            "demographie",
            "projection",
            "prediction",
            "flux",
            "export",
            "history",
        }
    ),
    ROLE_DIRECTION: frozenset(
        {
            "dashboard",
            "demographie",
            "projection",
            "prediction",
            "flux",
            "export",
        }
    ),
}


def can(role: str | None, permission: str) -> bool:
    if not role:
        return False
    return permission in PERMISSIONS.get(role, frozenset())
