from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from main import app
from api.deps.auth import get_current_user
from core.config import settings
from services.csrf_service import create_csrf_token


class CSRFSafeTestClient(TestClient):
    def request(self, method, url, **kwargs):
        if method.upper() in {"POST", "PUT", "PATCH", "DELETE"}:
            token = create_csrf_token()

            self.cookies.set("csrf_token", token)

            headers = dict(kwargs.pop("headers", {}) or {})
            headers.setdefault("Origin", settings.FRONTEND_ORIGINS[0])
            headers.setdefault("X-CSRF-Token", token)

            kwargs["headers"] = headers

        return super().request(method, url, **kwargs)


@pytest.fixture
def client():
    with CSRFSafeTestClient(app) as test_client:
        yield test_client


@pytest.fixture
def raw_client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def authenticate_user():
    def override(user_id: int):
        app.dependency_overrides[get_current_user] = (
            lambda: SimpleNamespace(
                id=user_id,
                is_active=True,
                token_version=0,
            )
        )

    yield override

    app.dependency_overrides.clear()
