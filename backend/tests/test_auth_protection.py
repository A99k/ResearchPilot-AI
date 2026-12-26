import pytest

from datetime import datetime, timedelta, timezone

import jwt

from core.config import settings

from types import SimpleNamespace

from db.database import get_db
from main import app
from services.token_service import create_access_token

@pytest.fixture
def test_jwt_settings(monkeypatch):
    monkeypatch.setattr(
        settings,
        "JWT_SECRET_KEY",
        "test-secret-key-for-http-tests",
    )
    monkeypatch.setattr(settings, "JWT_ALGORITHM", "HS256")


def create_expired_test_token():
    expired_time = datetime.now(timezone.utc) - timedelta(minutes=5)

    return jwt.encode(
        {
            "sub": "2",
            "exp": expired_time,
            "iat": expired_time - timedelta(minutes=30),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


@pytest.mark.parametrize(
    "token_type",
    [
        "malformed",
        "invalid_signature",
        "expired",
    ],
)
def test_protected_endpoint_rejects_invalid_tokens(
    client,
    test_jwt_settings,
    token_type,
):
    if token_type == "malformed":
        token = "not-a-valid-jwt"

    elif token_type == "invalid_signature":
        token = jwt.encode(
            {
                "sub": "2",
                "exp": datetime.now(timezone.utc)
                + timedelta(minutes=30),
            },
            "different-test-secret",
            algorithm="HS256",
        )

    else:
        token = create_expired_test_token()

    client.cookies.set("access_token", token)

    response = client.get("/upload/documents")

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required."

@pytest.mark.parametrize(
    "endpoint",
    [
        "/upload/documents",
        "/upload/statistics",
    ],
)
def test_protected_endpoints_reject_unauthenticated_users(
    client,
    endpoint,
):
    response = client.get(endpoint)

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required."


def test_inactive_user_is_rejected(
    client,
    test_jwt_settings,
):
    inactive_user = SimpleNamespace(
        id=2,
        is_active=False,
        token_version=0,
    )

    fake_db = SimpleNamespace(
        scalar=lambda query: inactive_user,
    )

    def override_get_db():
        yield fake_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        token = create_access_token(user_id=2)
        client.cookies.set("access_token", token)

        response = client.get("/upload/documents")

        assert response.status_code == 401
        assert response.json()["detail"] == (
            "Authentication required."
        )
    finally:
        app.dependency_overrides.pop(get_db, None)
        client.cookies.clear()

def test_token_with_old_version_is_rejected(
    client,
    test_jwt_settings,
):
    current_user = SimpleNamespace(
        id=2,
        is_active=True,
        token_version=1,
    )

    fake_db = SimpleNamespace(
        scalar=lambda query: current_user,
    )

    def override_get_db():
        yield fake_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # This token was issued before logout, at version 0.
        token = create_access_token(
            user_id=2,
            token_version=0,
        )
        client.cookies.set("access_token", token)

        response = client.get("/upload/documents")

        assert response.status_code == 401
        assert response.json()["detail"] == (
            "Authentication required."
        )
    finally:
        app.dependency_overrides.pop(get_db, None)
        client.cookies.clear()
