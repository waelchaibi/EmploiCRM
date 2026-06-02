"""Tests authentification."""
from src.auth.passwords import hash_password, verify_password
from src.auth.service import authenticate, register
from src.db.users_repo import ensure_users_table, username_exists


def test_password_hash_roundtrip():
    h = hash_password("secret-test-12")
    assert verify_password("secret-test-12", h)
    assert not verify_password("wrong", h)


def test_register_and_login(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTH_ADMIN_USERNAME", "admin")
    monkeypatch.setenv("AUTH_ADMIN_PASSWORD", "adminpass")
    cfg = {
        "auth": {
            "admin": {"username": "admin", "password": "adminpass"},
            "signup_roles": ["analyste_rh", "direction"],
            "min_password_length": 6,
        }
    }
    ensure_users_table()
    uname = "test_analyst_xyz"
    if username_exists(uname):
        pass
    else:
        ok, _ = register(uname, "pass1234", "pass1234", "analyste_rh", cfg)
        assert ok
    user = authenticate(uname, "pass1234", cfg)
    assert user and user["role"] == "analyste_rh"
    admin = authenticate("admin", "adminpass", cfg)
    assert admin and admin["role"] == "admin_rh"
