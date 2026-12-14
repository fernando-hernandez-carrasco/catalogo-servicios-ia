import hmac
import secrets

from fastapi import Form, Request
from starlette.middleware.base import BaseHTTPMiddleware

COOKIE = "csrf_token"
CAMPO = "csrf_token"


def coincide(cookie: str | None, enviado: str | None) -> bool:
    if not cookie or not enviado or len(cookie) != len(enviado):
        return False
    return hmac.compare_digest(cookie, enviado)


def contexto_csrf(request: Request) -> dict[str, str]:
    return {"csrf_token": getattr(request.state, "csrf_token", "")}


def exigir_csrf(request: Request, csrf_token: str = Form("")) -> None:
    if not coincide(request.cookies.get(COOKIE), csrf_token):
        raise CsrfInvalido()


class CsrfInvalido(Exception):
    pass


class CsrfMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        token = request.cookies.get(COOKIE)
        if not token:
            token = secrets.token_urlsafe(32)
            request.state.emitir_csrf = True
        else:
            request.state.emitir_csrf = False
        request.state.csrf_token = token
        response = await call_next(request)
        if request.state.emitir_csrf:
            response.set_cookie(
                COOKIE,
                token,
                httponly=True,
                samesite="lax",
                path="/",
            )
        return response
