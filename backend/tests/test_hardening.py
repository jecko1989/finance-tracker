"""Hardening: config sicura fuori da development, limite ai login falliti, password minima.

Nuovo file: test_auth.py copre il login base, non questi controlli.
"""
import pytest

from app.api.routes import auth as auth_routes
from app.core.config import Settings, validate_security_settings
from app.core.ratelimit import FailureLimiter
from app.core.security import hash_password
from app.models.user import User

GOOD = {"jwt_secret": "x" * 40, "admin_password": "una-password-vera"}


def _s(**kw) -> Settings:
    return Settings(_env_file=None, **{**GOOD, **kw})


def test_development_tolerates_defaults():
    validate_security_settings(Settings(_env_file=None, environment="development"))


def test_production_accepts_real_secrets():
    validate_security_settings(_s(environment="production"))


@pytest.mark.parametrize(
    "kw",
    [
        {"jwt_secret": "change-me-in-production"},
        {"jwt_secret": "genera-una-stringa-lunga-e-casuale"},
        {"jwt_secret": "corto"},
        {"admin_password": "admin"},
        {"admin_password": "cambiami"},
        {"admin_password": "corta"},
    ],
)
def test_production_rejects_weak_settings(kw):
    with pytest.raises(RuntimeError):
        validate_security_settings(_s(environment="production", **kw))


def test_failure_limiter_blocks_then_resets():
    lim = FailureLimiter(limit=2, window_seconds=60)
    assert not lim.blocked("ip")
    lim.fail("ip")
    lim.fail("ip")
    assert lim.blocked("ip") and not lim.blocked("altro")
    lim.reset("ip")
    assert not lim.blocked("ip")


def test_login_blocked_after_repeated_failures_but_success_resets(client, db_session, monkeypatch):
    monkeypatch.setattr(auth_routes, "_login_failures", FailureLimiter(limit=2, window_seconds=60))
    db_session.add(User(username="bob", password_hash=hash_password("hunter22")))
    db_session.commit()
    bad = {"username": "bob", "password": "no"}
    good = {"username": "bob", "password": "hunter22"}

    assert client.post("/auth/login", json=bad).status_code == 401
    assert client.post("/auth/login", json=good).status_code == 200  # il successo azzera i fallimenti
    assert [client.post("/auth/login", json=bad).status_code for _ in range(3)] == [401, 401, 429]
    assert client.post("/auth/login", json=good).status_code == 429  # bloccato anche con la password giusta


def test_cors_closed_by_default(client):
    foreign = {"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"}
    r = client.options("/auth/login", headers=foreign)
    assert "access-control-allow-origin" not in r.headers


def test_unknown_user_still_runs_bcrypt(db_session, monkeypatch):
    from app.services import auth_service

    calls = []
    monkeypatch.setattr(auth_service, "verify_password", lambda p, h: calls.append(h) or False)
    assert auth_service.authenticate_user(db_session, "nessuno", "x") is None
    assert calls == [auth_service._DUMMY_HASH]


def test_new_password_needs_8_chars(client, auth_headers):
    r = client.post("/auth/change-password", json={"old_password": "testpass", "new_password": "corta"}, headers=auth_headers)
    assert r.status_code == 422
