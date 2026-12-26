
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from core.config import settings
from services.token_service import (
    create_access_token,
    decode_access_token,
)


@pytest.fixture
def jwt_settings(monkeypatch):
    monkeypatch.setattr(
        settings,
        "JWT_SECRET_KEY",
        "test-secret-key-for-unit-tests",
    )
    monkeypatch.setattr(settings, "JWT_ALGORITHM", "HS256")
    monkeypatch.setattr(settings, "ACCESS_TOKEN_EXPIRE_MINUTES", 30)


def test_valid_token_is_accepted(jwt_settings):
    token = create_access_token(
        user_id=2,
        token_version=0,
    )

    assert decode_access_token(token) == (2, 0)


def test_token_version_is_preserved(jwt_settings):
    token = create_access_token(
        user_id=2,
        token_version=5,
    )

    assert decode_access_token(token) == (2, 5)


def test_expired_token_is_rejected(jwt_settings):
    expired_time = datetime.now(timezone.utc) - timedelta(minutes=5)

    token = jwt.encode(
        {
            "sub": "2",
            "exp": expired_time,
            "iat": expired_time - timedelta(minutes=30),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    assert decode_access_token(token) is None


def test_invalid_signature_is_rejected(jwt_settings):
    token = jwt.encode(
        {
            "sub": "2",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        "different-test-secret",
        algorithm="HS256",
    )

    assert decode_access_token(token) is None


@pytest.mark.parametrize(
    "token",
    [
        "",
        "not-a-jwt",
        "abc.def.ghi",
        "eyJhbGciOiJub25lIn0.eyJzdWIiOiIyIn0.",
    ],
)
def test_malformed_tokens_are_rejected(jwt_settings, token):
    assert decode_access_token(token) is None


def test_token_without_subject_is_rejected(jwt_settings):
    token = jwt.encode(
        {
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    assert decode_access_token(token) is None


def test_token_with_non_integer_subject_is_rejected(jwt_settings):
    token = jwt.encode(
        {
            "sub": "invalid-user-id",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    assert decode_access_token(token) is None

def test_token_without_version_is_rejected(jwt_settings):
    token = jwt.encode(
        {
            "sub": "2",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    assert decode_access_token(token) is None


@pytest.mark.parametrize("version", [-1, True, "0", None])
def test_invalid_token_versions_are_rejected(jwt_settings, version):
    token = jwt.encode(
        {
            "sub": "2",
            "ver": version,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    assert decode_access_token(token) is None
