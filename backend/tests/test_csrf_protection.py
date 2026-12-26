import pytest

from core.config import settings
from services.csrf_service import create_csrf_token


def test_csrf_bootstrap_returns_signed_token(raw_client):
    response = raw_client.get("/auth/csrf")

    assert response.status_code == 200

    token = response.json()["csrf_token"]
    assert isinstance(token, str)
    assert len(token) > 40

    cookie = response.headers["set-cookie"]
    assert "csrf_token=" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie


def test_unsafe_request_rejects_missing_origin(raw_client):
    response = raw_client.post(
        "/auth/logout",
        json={},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid or missing request origin."


def test_unsafe_request_rejects_missing_csrf_token(raw_client):
    response = raw_client.post(
        "/auth/logout",
        headers={"Origin": settings.FRONTEND_ORIGINS[0]},
        json={},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "CSRF validation failed."


def test_unsafe_request_rejects_invalid_csrf_token(raw_client):
    raw_client.cookies.set("csrf_token", "invalid-token")

    response = raw_client.post(
        "/auth/logout",
        headers={
            "Origin": settings.FRONTEND_ORIGINS[0],
            "X-CSRF-Token": "invalid-token",
        },
        json={},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "CSRF validation failed."


def test_unsafe_request_rejects_mismatched_tokens(raw_client):
    cookie_token = create_csrf_token()
    header_token = create_csrf_token()

    raw_client.cookies.set("csrf_token", cookie_token)

    response = raw_client.post(
        "/auth/logout",
        headers={
            "Origin": settings.FRONTEND_ORIGINS[0],
            "X-CSRF-Token": header_token,
        },
        json={},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "CSRF validation failed."


def test_unsafe_request_rejects_untrusted_origin(raw_client):
    token = create_csrf_token()
    raw_client.cookies.set("csrf_token", token)

    response = raw_client.post(
        "/auth/logout",
        headers={
            "Origin": "https://attacker.example",
            "X-CSRF-Token": token,
        },
        json={},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid or missing request origin."


def test_valid_csrf_passes_middleware(raw_client):
    token = create_csrf_token()
    raw_client.cookies.set("csrf_token", token)

    response = raw_client.post(
        "/auth/logout",
        headers={
            "Origin": settings.FRONTEND_ORIGINS[0],
            "X-CSRF-Token": token,
        },
        json={},
    )

    # CSRF middleware passes; authentication then rejects the request.
    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required."


def test_safe_get_does_not_require_csrf(raw_client):
    response = raw_client.get("/health")

    assert response.status_code == 200
