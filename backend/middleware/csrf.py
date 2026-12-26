from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from core.config import settings
from services.csrf_service import verify_csrf_token


CSRF_COOKIE_NAME = "csrf_token"
CSRF_HEADER_NAME = "x-csrf-token"

UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


class CSRFMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method.upper() not in UNSAFE_METHODS:
            return await call_next(request)

        origin = request.headers.get("origin")

        if not origin or origin not in settings.FRONTEND_ORIGINS:
            return JSONResponse(
                status_code=403,
                content={"detail": "Invalid or missing request origin."},
            )

        cookie_token = request.cookies.get(CSRF_COOKIE_NAME)
        header_token = request.headers.get(CSRF_HEADER_NAME)

        if (
            not cookie_token
            or not header_token
            or cookie_token != header_token
            or not verify_csrf_token(cookie_token)
        ):
            return JSONResponse(
                status_code=403,
                content={"detail": "CSRF validation failed."},
            )

        return await call_next(request)
