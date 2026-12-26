import pytest

from core.rate_limiter import limiter


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    limiter.reset()
    yield
    limiter.reset()


def test_login_allows_five_attempts(client):
    for _ in range(5):
        response = client.post(
            "/auth/login",
            json={
                "email": "rate-limit-test@example.com",
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password."


def test_login_rejects_sixth_attempt(client):
    for _ in range(5):
        client.post(
            "/auth/login",
            json={
                "email": "rate-limit-test@example.com",
                "password": "WrongPassword123!",
            },
        )

    response = client.post(
        "/auth/login",
        json={
            "email": "rate-limit-test@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 429
    assert "Rate limit exceeded" in response.json()["error"]


def test_registration_is_not_rate_limited_by_login_limit(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "rate-limit-test@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code != 429
