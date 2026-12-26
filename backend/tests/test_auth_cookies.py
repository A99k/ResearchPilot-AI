
from fastapi import Response

from core.config import settings
from api.auth import set_auth_cookie, logout
from types import SimpleNamespace

from db.database import get_db
from main import app
from services.token_service import create_access_token

def test_auth_cookie_has_expected_security_attributes(monkeypatch):
    monkeypatch.setattr(settings, "AUTH_COOKIE_SECURE", True)
    monkeypatch.setattr(settings, "ACCESS_TOKEN_EXPIRE_MINUTES", 30)

    response = Response()

    set_auth_cookie(response, "test-token")

    cookie = response.headers["set-cookie"]

    assert "access_token=test-token" in cookie
    assert "HttpOnly" in cookie
    assert "Secure" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/" in cookie
    assert "Max-Age=1800" in cookie


def test_auth_cookie_respects_development_secure_setting(monkeypatch):
    monkeypatch.setattr(settings, "AUTH_COOKIE_SECURE", False)
    monkeypatch.setattr(settings, "ACCESS_TOKEN_EXPIRE_MINUTES", 30)

    response = Response()

    set_auth_cookie(response, "test-token")

    cookie = response.headers["set-cookie"]

    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/" in cookie
    assert "Secure" not in cookie


def test_logout_revokes_previous_token(
    client,
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "JWT_SECRET_KEY",
        "test-secret-key-for-logout",
    )
    monkeypatch.setattr(settings, "JWT_ALGORITHM", "HS256")
    monkeypatch.setattr(settings, "AUTH_COOKIE_SECURE", False)

    # Simulated database user.
    user = SimpleNamespace(
        id=2,
        is_active=True,
        token_version=0,
    )

    class FakeDB:
        def scalar(self, query):
            return user

        def commit(self):
            pass

    fake_db = FakeDB()

    def override_get_db():
        yield fake_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # Issue token at version 0.
        old_token = create_access_token(
            user_id=2,
            token_version=0,
        )

        client.cookies.set("access_token", old_token)

        # Logout must increment the database version.
        logout_response = client.post("/auth/logout")

        assert logout_response.status_code == 200
        assert logout_response.json()["success"] is True
        assert user.token_version == 1

        cookie = logout_response.headers["set-cookie"]
        assert "Max-Age=0" in cookie

        # Simulate someone reusing a copied old token.
        client.cookies.set("access_token", old_token)

        response = client.get("/upload/documents")

        assert response.status_code == 401
        assert response.json()["detail"] == (
            "Authentication required."
        )

    finally:
        app.dependency_overrides.pop(get_db, None)
        client.cookies.clear()

def test_logout_does_not_revoke_another_users_token(
    client,
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "JWT_SECRET_KEY",
        "test-secret-key-for-user-isolation",
    )
    monkeypatch.setattr(settings, "JWT_ALGORITHM", "HS256")
    monkeypatch.setattr(settings, "AUTH_COOKIE_SECURE", False)

    user2 = SimpleNamespace(
        id=2,
        is_active=True,
        token_version=0,
    )

    user3 = SimpleNamespace(
        id=3,
        is_active=True,
        token_version=0,
    )

    users = {2: user2, 3: user3}

    class FakeDB:
        def scalar(self, query):
            user_id = query.whereclause.right.value
            return users[user_id]

        def commit(self):
            pass

    fake_db = FakeDB()

    def override_get_db():
        yield fake_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # User 2 logs out.
        user2_token = create_access_token(2, 0)
        client.cookies.set("access_token", user2_token)

        response = client.post("/auth/logout")

        assert response.status_code == 200
        assert user2.token_version == 1
        assert user3.token_version == 0

        # User 3's previously issued token remains valid.
        user3_token = create_access_token(3, 0)
        client.cookies.set("access_token", user3_token)

        response = client.get("/upload/documents")

        assert response.status_code == 200

    finally:
        app.dependency_overrides.pop(get_db, None)
        client.cookies.clear()
