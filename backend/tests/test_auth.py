"""API tests for account registration, login and logout (UC-001..UC-003, F1-F3, F14, NF1)."""

from datetime import UTC, datetime, timedelta

import jwt
from sqlalchemy import select

from app.config import get_settings
from app.models import User
from tests.conftest import DEFAULT_PASSWORD, register_and_login


def test_register_creates_account(client, db_session):
    resp = client.post(
        "/api/auth/register", json={"email": "New@Example.com", "password": DEFAULT_PASSWORD}
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "new@example.com"
    assert "password" not in body and "password_hash" not in body
    assert db_session.scalar(select(User).where(User.email == "new@example.com")) is not None


def test_password_is_hashed_not_plaintext(client, db_session):
    """NF1: passwords are stored using a cryptographic hash."""
    client.post("/api/auth/register", json={"email": "a@example.com", "password": DEFAULT_PASSWORD})
    user = db_session.scalar(select(User).where(User.email == "a@example.com"))
    assert user.password_hash != DEFAULT_PASSWORD
    assert user.password_hash.startswith("$2")  # bcrypt


def test_register_duplicate_email_rejected(client):
    """UC-001 alternative flow."""
    payload = {"email": "dup@example.com", "password": DEFAULT_PASSWORD}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    resp = client.post("/api/auth/register", json={**payload, "email": "DUP@example.com"})
    assert resp.status_code == 409
    assert resp.json()["detail"] == "An account with this email already exists."


def test_register_rejects_weak_password(client):
    resp = client.post("/api/auth/register", json={"email": "w@example.com", "password": "short"})
    assert resp.status_code == 422


def test_register_rejects_password_without_digit(client):
    resp = client.post(
        "/api/auth/register", json={"email": "w@example.com", "password": "onlyletters"}
    )
    assert resp.status_code == 422


def test_register_rejects_invalid_email(client):
    resp = client.post(
        "/api/auth/register", json={"email": "not-an-email", "password": DEFAULT_PASSWORD}
    )
    assert resp.status_code == 422


def test_login_success_returns_token(client):
    client.post("/api/auth/register", json={"email": "l@example.com", "password": DEFAULT_PASSWORD})
    resp = client.post(
        "/api/auth/login", json={"email": "l@example.com", "password": DEFAULT_PASSWORD}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["expires_in"] > 0


def test_login_wrong_password_rejected(client):
    """F3: invalid credentials are rejected with a clear message."""
    client.post("/api/auth/register", json={"email": "l@example.com", "password": DEFAULT_PASSWORD})
    resp = client.post("/api/auth/login", json={"email": "l@example.com", "password": "Wrong1234"})
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Invalid email or password."


def test_login_unknown_user_rejected(client):
    resp = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "x"})
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Invalid email or password."


def test_me_requires_auth(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_returns_current_user(client, auth_headers):
    resp = client.get("/api/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "user@example.com"


def test_logout_revokes_token(client, auth_headers):
    """F14 / UC-003: after logout the same token no longer works."""
    assert client.post("/api/auth/logout", headers=auth_headers).status_code == 204
    resp = client.get("/api/auth/me", headers=auth_headers)
    assert resp.status_code == 401


def test_expired_token_rejected(client):
    """UC-003 alternative flow: idle/expired sessions are logged out."""
    register_and_login(client)
    settings = get_settings()
    past = datetime.now(UTC) - timedelta(hours=2)
    token = jwt.encode(
        {"sub": "1", "jti": "expired", "iat": past, "exp": past + timedelta(minutes=1)},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401


def test_tampered_token_rejected(client, auth_headers):
    bad = {"Authorization": auth_headers["Authorization"] + "x"}
    assert client.get("/api/auth/me", headers=bad).status_code == 401
